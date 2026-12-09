// What differs between the Mac and Linux in Bog Couture's own code (MixerLab.cpp, RenderLoop.cpp in the patch).
//
// GL: the GL 3 calls Bog Couture makes itself (MixerLab.cpp's thumbnails, RenderLoop.cpp's smaller render size and
// blit). On the Mac: OpenGL/gl3.h, as before. On Linux: the system's GL headers with the prototypes on; Mesa's libGL
// exports every core function, so these link straight against it (the frontend's own GLEW is only for libprojectM).
// Include this before anything else pulls in GL/gl.h, or glext.h's prototypes are skipped.
//
// BOG_ST_MTIM: struct stat's modification time (a timespec) is st_mtimespec on the Mac, st_mtim on Linux.
#pragma once

#include <sys/stat.h>

#ifdef __APPLE__
#define BOG_ST_MTIM st_mtimespec
#else
#define BOG_ST_MTIM st_mtim
#endif

#ifdef __APPLE__
#define GL_SILENCE_DEPRECATION
#include <OpenGL/gl3.h>
#else
#ifndef GL_GLEXT_PROTOTYPES
#define GL_GLEXT_PROTOTYPES 1
#endif
#include <GL/gl.h>
#include <GL/glext.h>
#endif
