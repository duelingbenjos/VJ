// Shader checker for the private projectM copy. projectM swallows shader errors and silently falls back
// to a default shader, so this watches the GL calls instead:
//   SRC  <id> <w|c|-> <bytes>   every shader source handed to the driver; w/c = contains the preset's
//                               warp/comp marker (bcmark_w / bcmark_c), so a missing w or c line means
//                               the HLSL never translated and a default shader was used
//   COMPILEFAIL <id> <mark> <driver log>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <OpenGL/gl3.h>
static char marks[65536];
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
#define INTERPOSE(r, o) __attribute__((used)) static struct { const void *a; const void *b; } ip_##o \
    __attribute__((section("__DATA,__interpose"))) = { (const void *)r, (const void *)o };
INTERPOSE(my_glShaderSource, glShaderSource)
INTERPOSE(my_glGetShaderiv, glGetShaderiv)
