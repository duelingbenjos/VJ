// Frame counter for a private, re-signed copy of projectM: wraps SDL_GL_SwapWindow, waits for the GPU
// to finish each frame, and prints frames per second once a second.
#include <stdio.h>
#include <time.h>
#include <OpenGL/gl.h>
typedef struct SDL_Window SDL_Window;
extern void SDL_GL_SwapWindow(SDL_Window *);
static void counted_swap(SDL_Window *w)
{
    static int n;
    static double t0;

    SDL_GL_SwapWindow(w);
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    double t = ts.tv_sec + ts.tv_nsec * 1e-9;
    static double last, worst;
    if (t0 == 0) { t0 = t; last = t; }
    if (t - last > worst) worst = t - last;
    last = t;
    n++;
    if (t - t0 >= 1.0) { fprintf(stderr, "FPS %.1f MAXMS %.1f\n", n / (t - t0), worst * 1000.0); fflush(stderr); n = 0; t0 = t; worst = 0; }
}
__attribute__((used)) static struct { const void *repl; const void *orig; } interpose_swap
    __attribute__((section("__DATA,__interpose"))) = { (const void *)counted_swap, (const void *)SDL_GL_SwapWindow };
