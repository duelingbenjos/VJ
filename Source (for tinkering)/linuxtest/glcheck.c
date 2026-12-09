// glcheck: precompile.c with a GL debug context, so GLSL compile and link errors are reported (precompile.c is
// silent on them: it only shows the HLSL translator's messages). glcheck.sh builds and runs it.
#include <GL/glew.h>
#include <SDL.h>
#include <projectM-4/projectM.h>
#include <stdio.h>
static int g_err = 0;
static void GLAPIENTRY dbg(GLenum src, GLenum type, GLuint id, GLenum sev, GLsizei len, const GLchar* msg, const void* u) {
  if (type == GL_DEBUG_TYPE_ERROR) { g_err++; printf("GLERROR src=0x%x id=%u: %.600s\n", src, id, msg); fflush(stdout); }
}
int main(int argc, char** argv) {
  if (argc < 3) { fprintf(stderr, "usage: precompile <texture dir> <preset>...\n"); return 2; }
  if (SDL_Init(SDL_INIT_VIDEO) != 0) { fprintf(stderr, "sdl: %s\n", SDL_GetError()); return 1; }
  SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3); SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
  SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
  SDL_GL_SetAttribute(SDL_GL_CONTEXT_FLAGS, SDL_GL_CONTEXT_DEBUG_FLAG);
  SDL_Window* w = SDL_CreateWindow("pc", 0, 0, 640, 360, SDL_WINDOW_OPENGL);
  SDL_GLContext c = w ? SDL_GL_CreateContext(w) : NULL;
  if (!c) { fprintf(stderr, "gl: %s\n", SDL_GetError()); return 1; }
  glewExperimental = GL_TRUE; glewInit();
  glEnable(GL_DEBUG_OUTPUT); glEnable(GL_DEBUG_OUTPUT_SYNCHRONOUS); glDebugMessageCallback(dbg, NULL);
  glDebugMessageControl(GL_DONT_CARE, GL_DONT_CARE, GL_DONT_CARE, 0, NULL, GL_TRUE);
  projectm_handle pm = projectm_create();
  if (!pm) { fprintf(stderr, "projectm_create failed\n"); return 1; }
  projectm_set_window_size(pm, 640, 360);
  const char* tex[] = {argv[1]};
  projectm_set_texture_search_paths(pm, tex, 1);
  for (int i = 2; i < argc; i++) {
    Uint64 t = SDL_GetTicks64();
    projectm_load_preset_file(pm, argv[i], false);
    for (int f = 0; f < 3; f++) { projectm_opengl_render_frame(pm); SDL_GL_SwapWindow(w); }
    printf("%6llu ms  %d GL errors  %s\n", (unsigned long long)(SDL_GetTicks64() - t), g_err, argv[i]); fflush(stdout); g_err = 0;
  }
  return 0;
}
