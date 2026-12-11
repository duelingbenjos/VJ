// dropcheck: the drop detector (FRAME in build_presets.py) on real audio, with no screen and faster than real time.
// It reads 44.1 kHz stereo float samples on stdin, hands them to libprojectM 576 at a time (as the app's SDL capture
// does), renders a frame every 1/fps s of audio on a virtual clock, and prints each step of q24 (the drop count) as
// "<preset index> drop <n> at <seconds into the audio>". Several presets (FRAME variants) can run side by side on the
// same audio: each gets its own projectM. dropcheck.py writes the presets and runs it; read it first.
//
//   dropcheck [--fps 60] [--lead 30] [--reload T] [--trace file] preset.milk ... < audio.f32
//
// --lead: seconds of silence before the audio, the preset already loaded (the app's warm-up before a take).
// --reload: load the presets again at T s into the audio (a new preset starts its per-frame state afresh: a take on
//           the test rig loads its lab preset just before the track starts, at about -0.1 s).
// --trace: q1-q32 of the first preset after every frame, as float32 rows (time, q1 .. q32), for a preset whose
//          per-frame code copies what it wants to see into the q variables.
// The clock: libprojectM 4.1.8 reads the wall clock (std::chrono, CLOCK_REALTIME) for its time and the time between
// frames, and has no setter. clock_gettime below answers libstdc++'s calls with the virtual clock (start + frames/fps)
// and passes every other caller through, so Mesa and SDL keep the real time.
#define _GNU_SOURCE
#include <GL/glew.h>
#include <SDL.h>
#include <dlfcn.h>
#include <projectM-4/projectM.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

double projectm_bc_get_q(projectm_handle instance, int n); // the app's patched libprojectM: q1-q32 of the preset on screen

static double g_vt = -1.0;          // virtual seconds since the start; < 0 = off
static struct timespec g_base;      // the real time at the start
static void* g_stdcxx = NULL;       // libstdc++'s load address: only its calls get the virtual clock

int clock_gettime(clockid_t id, struct timespec* ts)
{
    static int (*real)(clockid_t, struct timespec*) = NULL;
    if (!real) real = (int (*)(clockid_t, struct timespec*))dlsym(RTLD_NEXT, "clock_gettime");
    if (g_vt >= 0.0 && id == CLOCK_REALTIME && g_stdcxx)
    {
        Dl_info di;
        if (dladdr(__builtin_return_address(0), &di) && di.dli_fbase == g_stdcxx)
        {
            long long ns = (long long)g_base.tv_nsec + (long long)(g_vt * 1e9 + 0.5);
            ts->tv_sec = g_base.tv_sec + (time_t)(ns / 1000000000LL);
            ts->tv_nsec = (long)(ns % 1000000000LL);
            return 0;
        }
    }
    return real(id, ts);
}

#define RATE 44100
#define CHUNK 576
#define MAXP 16

int main(int argc, char** argv)
{
    int fps = 60;
    double lead = 30.0;
    const char* tracePath = NULL;
    double reloadAt = -1e9;
    int reloaded = 0;
    const char* presets[MAXP];
    int np = 0;
    for (int i = 1; i < argc; i++)
    {
        if (!strcmp(argv[i], "--fps") && i + 1 < argc) fps = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--lead") && i + 1 < argc) lead = atof(argv[++i]);
        else if (!strcmp(argv[i], "--trace") && i + 1 < argc) tracePath = argv[++i];
        else if (!strcmp(argv[i], "--reload") && i + 1 < argc) reloadAt = atof(argv[++i]);
        else if (np < MAXP) presets[np++] = argv[i];
    }
    if (np == 0 || fps < 10)
    {
        fprintf(stderr, "usage: dropcheck [--fps 60] [--lead 30] [--reload T] [--trace file] preset.milk ... < audio.f32\n");
        return 2;
    }
    Dl_info di;
    void* now = dlsym(RTLD_DEFAULT, "_ZNSt6chrono3_V212system_clock3nowEv");
    if (!now || !dladdr(now, &di))
    {
        fprintf(stderr, "dropcheck: libstdc++'s system_clock::now not found\n");
        return 1;
    }
    g_stdcxx = di.dli_fbase;
    clock_gettime(CLOCK_REALTIME, &g_base);
    g_vt = 0.0;

    if (SDL_Init(SDL_INIT_VIDEO) != 0) { fprintf(stderr, "sdl: %s\n", SDL_GetError()); return 1; }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_Window* w = SDL_CreateWindow("dropcheck", 0, 0, 64, 36, SDL_WINDOW_OPENGL);
    SDL_GLContext c = w ? SDL_GL_CreateContext(w) : NULL;
    if (!c) { fprintf(stderr, "gl: %s\n", SDL_GetError()); return 1; }
    glewExperimental = GL_TRUE; glewInit();
    fprintf(stderr, "dropcheck: GL renderer %s\n", (const char*)glGetString(GL_RENDERER));

    projectm_handle pm[MAXP];
    double lastQ24[MAXP];
    int drops[MAXP];
    for (int p = 0; p < np; p++)
    {
        pm[p] = projectm_create();
        if (!pm[p]) { fprintf(stderr, "projectm_create failed\n"); return 1; }
        projectm_set_window_size(pm[p], 64, 36);
        projectm_set_mesh_size(pm[p], 8, 8);
        projectm_set_fps(pm[p], fps);
        projectm_set_preset_locked(pm[p], true);
        projectm_load_preset_file(pm[p], presets[p], false);
        lastQ24[p] = 0.0;
        drops[p] = 0;
    }
    FILE* trace = tracePath ? fopen(tracePath, "wb") : NULL;
    if (tracePath && !trace) { fprintf(stderr, "dropcheck: cannot write %s\n", tracePath); return 1; }

    // the audio: all of stdin (a 6-minute track is about 120 MB as float stereo; bmax has room for a few)
    size_t cap = (size_t)RATE * 2 * 60, n = 0;
    float* audio = malloc(cap * sizeof(float));
    for (;;)
    {
        if (n == cap) { cap *= 2; audio = realloc(audio, cap * sizeof(float)); }
        size_t got = fread(audio + n, sizeof(float), cap - n, stdin);
        if (got == 0) break;
        n += got;
    }
    long frames = (long)(n / 2);                // stereo frames of audio
    long leadS = (long)(lead * RATE + 0.5);      // silent samples before it
    long total = leadS + frames;
    static float silence[CHUNK * 2];
    long fed = 0;                                // samples handed to projectM so far (lead included)
    for (long k = 0;; k++)
    {
        double vt = (double)k / fps;
        long upto = (long)(vt * RATE);
        if (upto > total) break;
        // whole chunks only, as the capture callback delivers them
        while (fed + CHUNK <= upto)
        {
            const float* src = fed >= leadS ? audio + 2 * (fed - leadS) : silence;
            float buf[CHUNK * 2];
            if (fed < leadS && fed + CHUNK > leadS)
            {
                // the chunk where the audio starts: silence, then the first samples
                long s = leadS - fed;
                memset(buf, 0, sizeof(buf));
                memcpy(buf + 2 * s, audio, (size_t)(CHUNK - s) * 2 * sizeof(float));
                src = buf;
            }
            for (int p = 0; p < np; p++) projectm_pcm_add_float(pm[p], src, CHUNK, PROJECTM_STEREO);
            fed += CHUNK;
        }
        g_vt = vt;
        if (!reloaded && reloadAt > -1e8 && vt - lead >= reloadAt)
        {
            reloaded = 1;
            for (int p = 0; p < np; p++) projectm_load_preset_file(pm[p], presets[p], false);
        }
        for (int p = 0; p < np; p++)
        {
            projectm_opengl_render_frame(pm[p]);
            double q = projectm_bc_get_q(pm[p], 24);
            if (q - lastQ24[p] > 0.5)
            {
                drops[p]++;
                printf("%d drop %d at %.3f\n", p, drops[p], vt - lead);
            }
            lastQ24[p] = q;
            if (p == 0 && trace)
            {
                float row[33];
                row[0] = (float)(vt - lead);
                for (int i = 1; i <= 32; i++) row[i] = (float)projectm_bc_get_q(pm[p], i);
                fwrite(row, sizeof(float), 33, trace);
            }
        }
        if ((k & 255) == 0) SDL_GL_SwapWindow(w);
    }
    if (trace) fclose(trace);
    for (int p = 0; p < np; p++) printf("%d total %d\n", p, drops[p]);
    fflush(stdout);
    return 0;
}
