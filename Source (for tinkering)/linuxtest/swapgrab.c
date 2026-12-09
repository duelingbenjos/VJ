// swapgrab: the Linux test rig's frame grabber (the Mac rig injects its own libraries the same way). Loaded into
// Bog Couture with LD_PRELOAD, it wraps SDL_GL_SwapWindow and records on a fixed clock: time is cut into slots of
// 1/BOG_GRAB_FPS s from the first frame, and every slot gets exactly one frame, the first one the app drew in it.
// A slot in which the app drew nothing (a stall) repeats the frame before, so the video's clock is the wall clock and
// a freeze looks like a freeze, never like a jump. ffmpeg on the other end reads it as constant-rate raw video.
//
// The read-back never makes the app wait: the frame is read into a pixel buffer object, taken out on the next swap,
// and a writer thread feeds the pipe (raw RGBA, bottom row first). Only if ffmpeg falls more than BOG_GRAB_QUEUE frames
// behind (default 150) does the app wait for it.
// (8 Dec 2026: the first version wrote to the pipe from the drawing thread and caught up after a stall by grabbing
// frames back to back, with ffmpeg stamping them as it read them: the recording jumped and stalled.)
//
//   BOG_GRAB_OUT=<file or fifo>   where the frames go (without it nothing is read back)
//   BOG_GRAB_W / BOG_GRAB_H       the frame size ffmpeg expects (1280x720); frames of another size count as none drawn
//   BOG_GRAB_FPS=<n>              slots a second (default 60; BOG_GRAB_MAXFPS is the old name)
//   BOG_GRAB_LOG=<file>           a line per frame written: <first slot> <that slot's start time> <drawn at> <slots>
//                                 (times are CLOCK_REALTIME seconds; the first line's second field is the video's 0).
//                                 Without BOG_GRAB_OUT: a line per swap, "<n> <time>" (an FPS log, no read-back)
//   BOG_GRAB_SWAPLOG=<file>       the time of every swap (every frame the app drew): its FPS
//   BOG_GRAB_FINISH=1             wait for the GPU before each swap (glFinish), as the Mac rig's ftlog does. Uncapped with
//                                 no vertical sync, Mesa lets the app queue frames in a burst (under 1 ms apart) and
//                                 then blocks it for up to ~90 ms: the picture stutters. With this, frames come out
//                                 evenly at what the GPU can really do
//
// build: cc -O2 -shared -fPIC -o swapgrab.so swapgrab.c -ldl -lGL -lpthread -lm
#define _GNU_SOURCE
#define GL_GLEXT_PROTOTYPES 1
#include <GL/gl.h>
#include <GL/glext.h>
#include <dlfcn.h>
#include <fcntl.h>
#include <math.h>
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

typedef struct SDL_Window SDL_Window;
typedef void (*SwapFn)(SDL_Window*);
typedef void (*SizeFn)(SDL_Window*, int*, int*);

static SwapFn real_swap;
static SizeFn drawable_size;
static int out_fd = -2, want_w, want_h;
static size_t frame_bytes;
static double fps = 60.0, start;
static long last_slot = -1;
static FILE *log_f, *swap_f;
static long swaps;
static int finish_each = -1;

// read-back: two pixel buffer objects, one being filled while the other is taken out
static GLuint pbo[2];
static int cur;
static int pending = -1; // the pbo holding a frame not yet taken out (-1: none)
static long pending_slot;
static double pending_time;

// the frame taken out last, waiting to learn how many slots it holds (until the next one arrives)
static unsigned char* held;
static long held_slot;
static double held_time;

// the writer thread's queue
typedef struct Item
{
    unsigned char* px;
    long count;
    struct Item* next;
} Item;
static Item *q_head, *q_tail;
static int q_len, q_max = 150, q_done;
static pthread_mutex_t q_m = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t q_more = PTHREAD_COND_INITIALIZER, q_less = PTHREAD_COND_INITIALIZER;
static pthread_t writer;
static int writer_on;

static double now_s(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_REALTIME, &ts);
    return ts.tv_sec + ts.tv_nsec / 1e9;
}

static int write_all(const unsigned char* p, size_t n)
{
    while (n > 0)
    {
        ssize_t k = write(out_fd, p, n);
        if (k <= 0) return -1;
        p += k;
        n -= (size_t)k;
    }
    return 0;
}

static void* writer_main(void* arg)
{
    (void)arg;
    int broken = 0;
    for (;;)
    {
        pthread_mutex_lock(&q_m);
        while (!q_head && !q_done) pthread_cond_wait(&q_more, &q_m);
        Item* it = q_head;
        if (it)
        {
            q_head = it->next;
            if (!q_head) q_tail = NULL;
            q_len--;
            pthread_cond_signal(&q_less);
        }
        pthread_mutex_unlock(&q_m);
        if (!it) break; // done and empty
        for (long i = 0; i < it->count && !broken; i++)
        {
            if (write_all(it->px, frame_bytes) != 0)
            {
                broken = 1;
                fprintf(stderr, "swapgrab: the pipe closed\n");
            }
        }
        free(it->px);
        free(it);
    }
    return NULL;
}

static void enqueue(unsigned char* px, long count)
{
    Item* it = malloc(sizeof(Item));
    it->px = px;
    it->count = count;
    it->next = NULL;
    pthread_mutex_lock(&q_m);
    while (q_len >= q_max) pthread_cond_wait(&q_less, &q_m); // ffmpeg far behind: wait for it (rare)
    if (q_tail) q_tail->next = it;
    else q_head = it;
    q_tail = it;
    q_len++;
    pthread_cond_signal(&q_more);
    pthread_mutex_unlock(&q_m);
}

// a frame has been taken out (drawn at `t`, in `slot`): the one held before it now knows how many slots it fills
static void arrived(unsigned char* px, long slot, double t)
{
    if (held)
    {
        long count = slot - held_slot;
        if (count < 1) count = 1;
        if (log_f) fprintf(log_f, "%ld %.6f %.6f %ld\n", held_slot, start + held_slot / fps, held_time, count);
        enqueue(held, count);
    }
    held = px;
    held_slot = slot;
    held_time = t;
}

static void setup(void)
{
    const char* out = getenv("BOG_GRAB_OUT");
    out_fd = out && *out ? open(out, O_WRONLY | O_CREAT | O_TRUNC, 0644) : -1;
    want_w = getenv("BOG_GRAB_W") ? atoi(getenv("BOG_GRAB_W")) : 1280;
    want_h = getenv("BOG_GRAB_H") ? atoi(getenv("BOG_GRAB_H")) : 720;
    frame_bytes = (size_t)want_w * want_h * 4;
    const char* f = getenv("BOG_GRAB_FPS");
    if (!f || !*f) f = getenv("BOG_GRAB_MAXFPS");
    if (f && atof(f) > 0) fps = atof(f);
    if (getenv("BOG_GRAB_QUEUE")) q_max = atoi(getenv("BOG_GRAB_QUEUE"));
    const char* lg = getenv("BOG_GRAB_LOG");
    if (lg && *lg) log_f = fopen(lg, "w");
    const char* sl = getenv("BOG_GRAB_SWAPLOG");
    if (sl && *sl) swap_f = fopen(sl, "w");
    drawable_size = (SizeFn)dlsym(RTLD_DEFAULT, "SDL_GL_GetDrawableSize");
    if (out_fd >= 0)
    {
        glGenBuffers(2, pbo);
        for (int i = 0; i < 2; i++)
        {
            glBindBuffer(GL_PIXEL_PACK_BUFFER, pbo[i]);
            glBufferData(GL_PIXEL_PACK_BUFFER, (GLsizeiptr)frame_bytes, NULL, GL_STREAM_READ);
        }
        glBindBuffer(GL_PIXEL_PACK_BUFFER, 0);
        writer_on = pthread_create(&writer, NULL, writer_main, NULL) == 0;
        fprintf(stderr, "swapgrab: %dx%d at %.0f fps to %s\n", want_w, want_h, fps, out);
    }
}

__attribute__((destructor)) static void finish(void)
{
    if (out_fd < 0 || !writer_on) return;
    if (held)
    {
        if (log_f) fprintf(log_f, "%ld %.6f %.6f 1\n", held_slot, start + held_slot / fps, held_time);
        enqueue(held, 1);
        held = NULL;
    }
    pthread_mutex_lock(&q_m);
    q_done = 1;
    pthread_cond_signal(&q_more);
    pthread_mutex_unlock(&q_m);
    pthread_join(writer, NULL);
    close(out_fd);
    if (log_f) fflush(log_f);
}

void SDL_GL_SwapWindow(SDL_Window* window)
{
    if (!real_swap) real_swap = (SwapFn)dlsym(RTLD_NEXT, "SDL_GL_SwapWindow");
    if (out_fd == -2) setup();
    if (finish_each < 0) finish_each = getenv("BOG_GRAB_FINISH") && atoi(getenv("BOG_GRAB_FINISH")) > 0;
    if (finish_each) glFinish();
    double now = now_s();
    if (swap_f) fprintf(swap_f, "%.6f\n", now);
    if (out_fd < 0 && log_f) fprintf(log_f, "%ld %.6f\n", ++swaps, now);
    if (out_fd >= 0)
    {
        GLint read_fb = 0, pack_buf = 0, align = 0;
        glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &read_fb);
        glGetIntegerv(GL_PIXEL_PACK_BUFFER_BINDING, &pack_buf);
        glGetIntegerv(GL_PACK_ALIGNMENT, &align);

        // 1. the frame read at an earlier swap: take it out
        if (pending >= 0)
        {
            glBindBuffer(GL_PIXEL_PACK_BUFFER, pbo[pending]);
            const unsigned char* px = glMapBuffer(GL_PIXEL_PACK_BUFFER, GL_READ_ONLY);
            if (px)
            {
                unsigned char* copy = malloc(frame_bytes);
                memcpy(copy, px, frame_bytes);
                glUnmapBuffer(GL_PIXEL_PACK_BUFFER);
                arrived(copy, pending_slot, pending_time);
            }
            pending = -1;
        }

        // 2. this frame: read it if it is the first one drawn in a new slot
        if (start == 0) start = now;
        long slot = (long)floor((now - start) * fps);
        int w = 0, h = 0;
        if (drawable_size) drawable_size(window, &w, &h);
        if (slot > last_slot && w == want_w && h == want_h)
        {
            glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
            glReadBuffer(GL_BACK);
            glPixelStorei(GL_PACK_ALIGNMENT, 1);
            glBindBuffer(GL_PIXEL_PACK_BUFFER, pbo[cur]);
            glReadPixels(0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE, 0);
            pending = cur;
            pending_slot = slot;
            pending_time = now;
            cur ^= 1;
            last_slot = slot;
        }

        glBindBuffer(GL_PIXEL_PACK_BUFFER, (GLuint)pack_buf);
        glBindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)read_fb);
        glPixelStorei(GL_PACK_ALIGNMENT, align);
    }
    real_swap(window);
}
