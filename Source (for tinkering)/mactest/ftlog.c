// Frame-time log for the perf tools (perf.sh): wraps SDL_GL_SwapWindow and appends one line per frame to the file
// named by BOG_FTLOG: "<wall clock s> <ms since the last swap>". Run uncapped (--fps=0 --vsync=0) so the time is the
// cost of the frame, not a wait. Wall clock, so a script can cut the log at the times it switched presets.
// It waits for the GPU to finish each frame (glFinish) unless BOG_FTFINISH=0: without that the driver queues a few
// frames and then blocks, so single frame times come out as 1.5 ms, 1.5 ms, 28 ms... and only their mean means much.
#include <stdio.h>
#include <stdlib.h>
#include <sys/time.h>
#include <time.h>
#include <OpenGL/gl.h>
typedef struct SDL_Window SDL_Window;
extern void SDL_GL_SwapWindow(SDL_Window *);
static void logged_swap(SDL_Window *w)
{
    static FILE *f;
    static int tried;
    static double last, lastFlush;
    static int finish = 1;
    SDL_GL_SwapWindow(w);
    if (!tried)
    {
        tried = 1;
        const char *p = getenv("BOG_FTLOG"), *fin = getenv("BOG_FTFINISH");
        if (p) f = fopen(p, "w");
        if (fin && fin[0] == '0') finish = 0;
    }
    if (finish) glFinish();
    if (!f) return;
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    double t = ts.tv_sec + ts.tv_nsec * 1e-9;
    struct timeval tv;
    gettimeofday(&tv, NULL);
    double wall = tv.tv_sec + tv.tv_usec * 1e-6;
    if (last > 0) fprintf(f, "%.4f %.3f\n", wall, (t - last) * 1000.0);
    last = t;
    if (t - lastFlush > 0.5) { fflush(f); lastFlush = t; }
}
__attribute__((used)) static struct { const void *repl; const void *orig; } interpose_swap
    __attribute__((section("__DATA,__interpose"))) = { (const void *)logged_swap, (const void *)SDL_GL_SwapWindow };
