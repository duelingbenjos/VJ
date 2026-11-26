"""Minimal headless OpenGL 3.3 core context via EGL (Mesa) using ctypes only."""
import ctypes as C
import ctypes.util

egl = C.CDLL("libEGL.so.1")
_gl = C.CDLL("libGL.so.1")

EGLDisplay = C.c_void_p
EGLConfig = C.c_void_p
EGLContext = C.c_void_p
EGLSurface = C.c_void_p

EGL_PLATFORM_SURFACELESS_MESA = 0x31DD
EGL_SURFACE_TYPE = 0x3033
EGL_PBUFFER_BIT = 0x0001
EGL_RENDERABLE_TYPE = 0x3040
EGL_OPENGL_BIT = 0x0008
EGL_NONE = 0x3038
EGL_OPENGL_API = 0x30A2
EGL_CONTEXT_MAJOR_VERSION = 0x3098
EGL_CONTEXT_MINOR_VERSION = 0x30FB
EGL_CONTEXT_OPENGL_PROFILE_MASK = 0x30FD
EGL_CONTEXT_OPENGL_CORE_PROFILE_BIT = 0x1
EGL_RED_SIZE = 0x3024
EGL_GREEN_SIZE = 0x3023
EGL_BLUE_SIZE = 0x3022

egl.eglGetProcAddress.restype = C.c_void_p
egl.eglGetProcAddress.argtypes = [C.c_char_p]
egl.eglGetPlatformDisplay.restype = EGLDisplay
egl.eglGetPlatformDisplay.argtypes = [C.c_uint, C.c_void_p, C.c_void_p]
egl.eglGetDisplay.restype = EGLDisplay
egl.eglInitialize.argtypes = [EGLDisplay, C.POINTER(C.c_int), C.POINTER(C.c_int)]
egl.eglChooseConfig.argtypes = [EGLDisplay, C.POINTER(C.c_int), C.POINTER(EGLConfig), C.c_int, C.POINTER(C.c_int)]
egl.eglBindAPI.argtypes = [C.c_uint]
egl.eglCreateContext.restype = EGLContext
egl.eglCreateContext.argtypes = [EGLDisplay, EGLConfig, EGLContext, C.POINTER(C.c_int)]
egl.eglMakeCurrent.argtypes = [EGLDisplay, EGLSurface, EGLSurface, EGLContext]
egl.eglGetError.restype = C.c_int


def init():
    dpy = egl.eglGetPlatformDisplay(EGL_PLATFORM_SURFACELESS_MESA, None, None)
    if not dpy:
        raise RuntimeError("no EGL display")
    maj, minr = C.c_int(), C.c_int()
    if not egl.eglInitialize(dpy, C.byref(maj), C.byref(minr)):
        raise RuntimeError("eglInitialize failed %x" % egl.eglGetError())
    attrs = (C.c_int * 9)(EGL_SURFACE_TYPE, EGL_PBUFFER_BIT, EGL_RENDERABLE_TYPE, EGL_OPENGL_BIT,
                          EGL_RED_SIZE, 8, EGL_NONE, 0, 0)
    cfg = EGLConfig()
    n = C.c_int()
    egl.eglChooseConfig(dpy, attrs, C.byref(cfg), 1, C.byref(n))
    if not egl.eglBindAPI(EGL_OPENGL_API):
        raise RuntimeError("bind api")
    cattrs = (C.c_int * 7)(EGL_CONTEXT_MAJOR_VERSION, 3, EGL_CONTEXT_MINOR_VERSION, 3,
                           EGL_CONTEXT_OPENGL_PROFILE_MASK, EGL_CONTEXT_OPENGL_CORE_PROFILE_BIT, EGL_NONE)
    ctx = egl.eglCreateContext(dpy, cfg if n.value else None, None, cattrs)
    if not ctx:
        raise RuntimeError("eglCreateContext failed %x" % egl.eglGetError())
    if not egl.eglMakeCurrent(dpy, None, None, ctx):
        raise RuntimeError("eglMakeCurrent failed %x" % egl.eglGetError())
    return dpy, ctx


_cache = {}


def fn(name, restype, *argtypes):
    key = name
    if key in _cache:
        return _cache[key]
    addr = egl.eglGetProcAddress(name.encode())
    if not addr:
        raise RuntimeError("no GL proc " + name)
    f = C.CFUNCTYPE(restype, *argtypes)(addr)
    _cache[key] = f
    return f


u = C.c_uint
i = C.c_int
fl = C.c_float
vp = C.c_void_p


class GL:
    def __init__(self):
        self.GetString = fn("glGetString", C.c_char_p, u)
        self.GetError = fn("glGetError", u)
        self.CreateShader = fn("glCreateShader", u, u)
        self.ShaderSource = fn("glShaderSource", None, u, i, C.POINTER(C.c_char_p), C.POINTER(i))
        self.CompileShader = fn("glCompileShader", None, u)
        self.GetShaderiv = fn("glGetShaderiv", None, u, u, C.POINTER(i))
        self.GetShaderInfoLog = fn("glGetShaderInfoLog", None, u, i, C.POINTER(i), C.c_char_p)
        self.CreateProgram = fn("glCreateProgram", u)
        self.AttachShader = fn("glAttachShader", None, u, u)
        self.LinkProgram = fn("glLinkProgram", None, u)
        self.GetProgramiv = fn("glGetProgramiv", None, u, u, C.POINTER(i))
        self.GetProgramInfoLog = fn("glGetProgramInfoLog", None, u, i, C.POINTER(i), C.c_char_p)
        self.UseProgram = fn("glUseProgram", None, u)
        self.GetUniformLocation = fn("glGetUniformLocation", i, u, C.c_char_p)
        self.Uniform1f = fn("glUniform1f", None, i, fl)
        self.Uniform1i = fn("glUniform1i", None, i, i)
        self.Uniform4f = fn("glUniform4f", None, i, fl, fl, fl, fl)
        self.GenTextures = fn("glGenTextures", None, i, C.POINTER(u))
        self.BindTexture = fn("glBindTexture", None, u, u)
        self.TexImage2D = fn("glTexImage2D", None, u, i, i, i, i, i, u, u, vp)
        self.TexParameteri = fn("glTexParameteri", None, u, u, i)
        self.ActiveTexture = fn("glActiveTexture", None, u)
        self.GenFramebuffers = fn("glGenFramebuffers", None, i, C.POINTER(u))
        self.BindFramebuffer = fn("glBindFramebuffer", None, u, u)
        self.FramebufferTexture2D = fn("glFramebufferTexture2D", None, u, u, u, u, i)
        self.CheckFramebufferStatus = fn("glCheckFramebufferStatus", u, u)
        self.Viewport = fn("glViewport", None, i, i, i, i)
        self.GenVertexArrays = fn("glGenVertexArrays", None, i, C.POINTER(u))
        self.BindVertexArray = fn("glBindVertexArray", None, u)
        self.DrawArrays = fn("glDrawArrays", None, u, i, i)
        self.ReadPixels = fn("glReadPixels", None, i, i, i, i, u, u, vp)
        self.Finish = fn("glFinish", None)
        self.GenerateMipmap = fn("glGenerateMipmap", None, u)
