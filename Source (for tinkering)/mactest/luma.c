// Flash meter for the private projectM copy: before every buffer swap, read the finished frame back and
// print its mean relative luminance with a timestamp: every 4th pixel, sRGB decoded to linear light,
// 0.2126 R + 0.7152 G + 0.0722 B, as a percentage of full white. That is the quantity the WCAG flash
// definition is written in. flashcount.py turns the series into full-screen flashes per second.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include <OpenGL/gl3.h>
typedef struct SDL_Window SDL_Window;
extern void SDL_GL_SwapWindow(SDL_Window *);
extern void SDL_GL_GetDrawableSize(SDL_Window *, int *, int *);
static void metered_swap(SDL_Window *win)
{
    static unsigned char *buf; static int bw, bh; static double t0;
    int w = 0, h = 0;
    SDL_GL_GetDrawableSize(win, &w, &h);
    if (w > 0 && h > 0) {
        if (w != bw || h != bh) { free(buf); buf = malloc((size_t)w * h * 3); bw = w; bh = h; }
        GLint prev = 0;
        glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &prev);
        glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
        glReadBuffer(GL_BACK);
        glPixelStorei(GL_PACK_ALIGNMENT, 1);
        glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE, buf);
        glBindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)prev);
        static double lin[256];
        if (lin[255] == 0)
            for (int i = 0; i < 256; i++) { double c = i / 255.0; lin[i] = c <= 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4); }
        double sum = 0; long n = 0;
        for (int y = 0; y < h; y += 4) {
            const unsigned char *p = buf + (size_t)y * w * 3;
            for (int x = 0; x < w; x += 4, n++) sum += 0.2126 * lin[p[x * 3]] + 0.7152 * lin[p[x * 3 + 1]] + 0.0722 * lin[p[x * 3 + 2]];
        }
        struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts);
        double t = ts.tv_sec + ts.tv_nsec * 1e-9;
        if (t0 == 0) t0 = t;
        fprintf(stderr, "LUMA %.4f %.3f\n", t - t0, n ? 100.0 * sum / n : 0.0);
    }
    SDL_GL_SwapWindow(win);
}
__attribute__((used)) static struct { const void *repl; const void *orig; } interpose_swap
    __attribute__((section("__DATA,__interpose"))) = { (const void *)metered_swap, (const void *)SDL_GL_SwapWindow };
