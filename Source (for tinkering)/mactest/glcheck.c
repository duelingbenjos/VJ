// Shader checker and first-frame marker for the rig's projectM copy (luma.c is this with the flash meter on).
// projectM swallows shader errors and silently falls back to a default shader, so this watches the GL calls instead:
//   SRC  <id> <w|c|-> <bytes>   every shader source handed to the driver; w/c = contains the preset's
//                               warp/comp marker (bcmark_w / bcmark_c), so a missing w or c line means
//                               the HLSL never translated and a default shader was used
//   COMPILEFAIL <id> <mark> <driver log>
//   FRAME1 <s>                  the preset's first frame is on screen: the first buffer swap after one of its marked
//                               shaders went to the driver. <s> = seconds since the app started. Our app takes 3-5 s to
//                               get there (texture preload, then the shaders), the Steam one under 1 s, so the tools
//                               time their screenshots and flash windows from this line (common.sh, start).
// Screenshots (common.sh, shot): when the file named by BOG_SHOT_REQ holds a path, the next finished frame is read back
// and written there as a PPM, and the request is removed. Exact to the frame, and no window server involved (screencapture
// of a test window took 1-10 s, sometimes failing, with the window in the background).
// Load one of glcheck.dylib and luma.dylib, never both: each replaces the same functions.
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include <unistd.h>
#include <OpenGL/gl3.h>
typedef struct SDL_Window SDL_Window;
extern void SDL_GL_SwapWindow(SDL_Window *);
extern void SDL_GL_GetDrawableSize(SDL_Window *, int *, int *);

static double t_start;
static double now(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec * 1e-9; }
__attribute__((constructor)) static void started(void) { t_start = now(); }

static char marks[65536];
static int marked, frame1;     // one of the preset's shaders has gone to the driver / FRAME1 written
static void my_glShaderSource(GLuint sh, GLsizei count, const GLchar *const *str, const GLint *len)
{
    size_t total = 0; char mark = '-';
    for (GLsizei i = 0; i < count; i++) {
        size_t n = (len && len[i] >= 0) ? (size_t)len[i] : strlen(str[i]);
        total += n;
        if (memmem(str[i], n, "bcmark_w", 8)) mark = 'w';
        if (memmem(str[i], n, "bcmark_c", 8)) mark = 'c';
    }
    if (sh < sizeof(marks)) marks[sh] = mark;
    if (mark != '-') marked = 1;
    fprintf(stderr, "SRC %u %c %zu\n", sh, mark, total); fflush(stderr);
    glShaderSource(sh, count, str, len);
}
static void my_glGetShaderiv(GLuint sh, GLenum pname, GLint *params)
{
    glGetShaderiv(sh, pname, params);
    if (pname == GL_COMPILE_STATUS && params && *params == GL_FALSE) {
        char log[2048] = ""; GLsizei n = 0;
        glGetShaderInfoLog(sh, sizeof(log) - 1, &n, log);
        for (char *p = log; *p; p++) if (*p == '\n') *p = '|';
        fprintf(stderr, "COMPILEFAIL %u %c %s\n", sh, sh < sizeof(marks) && marks[sh] ? marks[sh] : '?', log); fflush(stderr);
    }
}

static const char *shot_req;
__attribute__((constructor)) static void shots(void) { shot_req = getenv("BOG_SHOT_REQ"); }
static void shot(SDL_Window *win)
{
    char path[1024] = "", tmp[1100];
    FILE *f = fopen(shot_req, "r");
    if (!f) return;
    if (!fgets(path, sizeof(path), f)) path[0] = 0;
    fclose(f);
    path[strcspn(path, "\r\n")] = 0;
    if (!path[0]) return;                        // being written: next frame
    unlink(shot_req);
    int w = 0, h = 0;
    SDL_GL_GetDrawableSize(win, &w, &h);
    if (w <= 0 || h <= 0) return;
    unsigned char *buf = malloc((size_t)w * h * 3);
    GLint prev = 0;
    glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &prev);
    glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
    glReadBuffer(GL_BACK);
    glPixelStorei(GL_PACK_ALIGNMENT, 1);
    glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE, buf);
    glBindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)prev);
    snprintf(tmp, sizeof(tmp), "%s.tmp", path);
    FILE *o = fopen(tmp, "wb");
    if (o) {
        fprintf(o, "P6\n%d %d\n255\n", w, h);
        for (int y = h - 1; y >= 0; y--) fwrite(buf + (size_t)y * w * 3, 1, (size_t)w * 3, o);   // GL rows run bottom up
        fclose(o);
        rename(tmp, path);
    }
    free(buf);
}

#ifdef BC_LUMA
// the flash meter (luma.c): mean relative luminance of every frame, read back just before it is shown
static void meter(SDL_Window *win)
{
    static unsigned char *buf; static int bw, bh; static double lin[256];
    int w = 0, h = 0;
    SDL_GL_GetDrawableSize(win, &w, &h);
    if (w <= 0 || h <= 0) return;
    if (w != bw || h != bh) { free(buf); buf = malloc((size_t)w * h * 3); bw = w; bh = h; }
    GLint prev = 0;
    glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &prev);
    glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
    glReadBuffer(GL_BACK);
    glPixelStorei(GL_PACK_ALIGNMENT, 1);
    glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE, buf);
    glBindFramebuffer(GL_READ_FRAMEBUFFER, (GLuint)prev);
    if (lin[255] == 0)
        for (int i = 0; i < 256; i++) { double c = i / 255.0; lin[i] = c <= 0.04045 ? c / 12.92 : pow((c + 0.055) / 1.055, 2.4); }
    double sum = 0; long n = 0;
    for (int y = 0; y < h; y += 4) {
        const unsigned char *p = buf + (size_t)y * w * 3;
        for (int x = 0; x < w; x += 4, n++) sum += 0.2126 * lin[p[x * 3]] + 0.7152 * lin[p[x * 3 + 1]] + 0.0722 * lin[p[x * 3 + 2]];
    }
    fprintf(stderr, "LUMA %.4f %.3f\n", now() - t_start, n ? 100.0 * sum / n : 0.0);
}
#endif

static void my_swap(SDL_Window *win)
{
    if (shot_req) shot(win);
#ifdef BC_LUMA
    meter(win);
#endif
    SDL_GL_SwapWindow(win);
    if (marked && !frame1) { frame1 = 1; fprintf(stderr, "FRAME1 %.4f\n", now() - t_start); fflush(stderr); }
}

#define INTERPOSE(r, o) __attribute__((used)) static struct { const void *a; const void *b; } ip_##o \
    __attribute__((section("__DATA,__interpose"))) = { (const void *)r, (const void *)o };
INTERPOSE(my_glShaderSource, glShaderSource)
INTERPOSE(my_glGetShaderiv, glGetShaderiv)
INTERPOSE(my_swap, SDL_GL_SwapWindow)
