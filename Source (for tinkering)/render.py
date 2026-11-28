"""Offline MilkDrop-2 style preset renderer (approximation of projectM's pipeline).

Pipeline per frame: per-frame equations -> warp shader (reads previous frame as sampler_main)
-> blur1/2/3 from warp output -> comp shader -> output.  Shaders are the preset's HLSL with a
small macro layer mapping HLSL names to GLSL, so anything that compiles here is at least close
to what projectM's HLSL translator accepts.  Synthetic audio: gabber -> breakdown -> jungle.
"""
import ctypes as C
import math
import os
import random
import re
import subprocess
import sys

import numpy as np
from PIL import Image

import glctx

GL_FRAGMENT_SHADER = 0x8B30
GL_VERTEX_SHADER = 0x8B31
GL_COMPILE_STATUS = 0x8B81
GL_LINK_STATUS = 0x8B82
GL_TEXTURE_2D = 0x0DE1
GL_RGBA = 0x1908
GL_RGBA8 = 0x8058
GL_RGBA16F = 0x881A
GL_UNSIGNED_BYTE = 0x1401
GL_FLOAT = 0x1406
GL_TEXTURE_MIN_FILTER = 0x2801
GL_TEXTURE_MAG_FILTER = 0x2800
GL_TEXTURE_WRAP_S = 0x2802
GL_TEXTURE_WRAP_T = 0x2803
GL_LINEAR = 0x2601
GL_LINEAR_MIPMAP_LINEAR = 0x2703
GL_REPEAT = 0x2901
GL_CLAMP_TO_EDGE = 0x812F
GL_FRAMEBUFFER = 0x8D40
GL_COLOR_ATTACHMENT0 = 0x8CE0
GL_TRIANGLES = 0x0004
GL_TEXTURE0 = 0x84C0
GL_RGB = 0x1907

HERE = os.path.dirname(os.path.abspath(__file__))

VS = b"""#version 330
out vec2 v_uv;
void main(){
  vec2 P[3] = vec2[3](vec2(-1.0,-1.0), vec2(3.0,-1.0), vec2(-1.0,3.0));
  vec2 p = P[gl_VertexID];
  v_uv = p*0.5+0.5;
  gl_Position = vec4(p,0.0,1.0);
}"""

QDECL = "\n".join("uniform float q%d;" % i for i in range(1, 33))
# Bog Couture.app's beat clock (our libprojectM patch defines these in every preset shader; 0 here, as with no tempo)
BT_NAMES = "bt_bpm bt_phase bt_beat bt_bar bt_barpos bt_phrasepos bt_beats bt_bars bt_lock bt_beatpulse bt_barpulse bt_phrasepulse".split()
QDECL += "\n" + "\n".join("uniform float %s;" % n for n in BT_NAMES)

PRELUDE = """#version 330
#define float2 vec2
#define float3 vec3
#define float4 vec4
#define lerp mix
#define frac fract
#define saturate(x) clamp((x),0.0,1.0)
#define tex2D texture
#define atan2(y,x) atan((y),(x))
#define M_PI 3.14159265359
#define M_PI_2 6.28318530718
#define M_INV_PI_2 0.159154943
#define sampler uniform sampler2D
in vec2 v_uv;
out vec4 fragColor;
uniform sampler2D sampler_main;
uniform sampler2D sampler_blur1;
uniform sampler2D sampler_blur2;
uniform sampler2D sampler_blur3;
uniform sampler2D sampler_noise_lq;
uniform sampler2D sampler_noise_mq;
uniform sampler2D sampler_noise_hq;
uniform float time, fps, frame, progress, bass, mid, treb, vol, bass_att, mid_att, treb_att, vol_att;
uniform vec4 aspect, texsize, rand_preset, rand_frame;
""" + QDECL + """
#define GetPixel(u) (texture(sampler_main,(u)).xyz)
#define GetMain(u) (texture(sampler_main,(u)).xyz)
#define GetBlur1(u) (texture(sampler_blur1,(u)).xyz)
#define GetBlur2(u) (texture(sampler_blur2,(u)).xyz)
#define GetBlur3(u) (texture(sampler_blur3,(u)).xyz)
float lum(vec3 c){ return dot(c, vec3(0.32,0.49,0.29)); }
"""

BLUR_FS = b"""#version 330
in vec2 v_uv; out vec4 fragColor;
uniform sampler2D src; uniform vec2 px;
void main(){
  vec3 c = vec3(0.0); float w = 0.0;
  for (int y=-2; y<=2; y++) for (int x=-2; x<=2; x++) {
    float k = exp(-float(x*x+y*y)/4.0);
    c += texture(src, v_uv + vec2(float(x),float(y))*px).xyz*k; w += k;
  }
  fragColor = vec4(c/w,1.0);
}"""

BANNED = [r"\bmix\s*\(", r"\bfract\s*\(", r"\bmod\s*\(", r"\btexture\s*\(", r"\bvec[234]\b",
          r"\bmat[234]\b", r"\bconst\b", r"\buniform\b", r"\binversesqrt\b", r"\bstatic\b",
          r"\bfloat[234]\s*\(\s*[A-Za-z0-9_.+\-*/ ]+\s*\)"]


def lint_hlsl(name, src):
    probs = []
    for pat in BANNED:
        for m in re.finditer(pat, src):
            probs.append("%s: suspicious '%s'" % (name, m.group(0)))
    # atan with two args (GLSL style)
    for m in re.finditer(r"\batan\s*\(([^()]|\([^()]*\))*,", src):
        probs.append("%s: two-arg atan (use atan2)" % name)
    if src.count("{") != src.count("}"):
        probs.append("%s: unbalanced braces" % name)
    # projectM strips any "XY_" from the front of a texture name, not only the real prefixes
    for m in re.finditer(r"\bsampler_(\w+)", src):
        nm = m.group(1)
        if len(nm) > 3 and nm[2] == "_" and nm[:2].lower() not in TEX_PREFIXES:
            probs.append("%s: sampler_%s will load '%s', not '%s' (two-letter prefix is stripped; add fw_)"
                         % (name, nm, nm[3:], nm))
    # projectM #defines these, so "float ang = ..." becomes "float _rad_ang.y = ..." and the whole shader
    # fails to compile; projectM then silently swaps in a blank default shader.
    for m in re.finditer(r"\b(?:float[234]?|int|bool)\s+(\w+)", src):
        if m.group(1) in PROJECTM_NAMES:
            probs.append("%s: '%s' is a projectM built-in name and cannot be declared" % (name, m.group(1)))
    # GLSL reserves every name starting gl_ and every name holding a double underscore, and a list of words HLSL code
    # may use as plain names. The translator passes names through unchanged, so the driver rejects the whole shader
    # (one fold named gl_... blanked the Mixer Lab's comp shader) and projectM silently shows a blank default instead.
    code = re.sub(r"//[^\n]*", "", re.sub(r"/\*.*?\*/", "", src, flags=re.S))
    for nm in sorted(set(re.findall(r"\b[A-Za-z_]\w*", code))):
        if nm.startswith("gl_"):
            probs.append("%s: '%s' starts with gl_, which GLSL reserves" % (name, nm))
        if "__" in nm:
            probs.append("%s: '%s' holds a double underscore, which GLSL reserves" % (name, nm))
    for m in re.finditer(r"\b(?:float[234]?|int|bool|void)\s+(\w+)", code):
        if m.group(1) in GLSL_RESERVED:
            probs.append("%s: '%s' is a GLSL keyword (or one it reserves) and cannot be a name" % (name, m.group(1)))
    return probs


# Words GLSL keeps for itself (keywords, and words reserved for later) that HLSL does not, so HLSL code can use them as
# names; and the GLSL functions the translation maps HLSL onto (a variable of that name hides the function: lerp
# becomes mix, frac fract, fmod mod, tex2D texture).
GLSL_RESERVED = set("""attribute varying uniform buffer shared coherent volatile restrict readonly writeonly layout
centroid flat smooth noperspective patch sample subroutine in out inout invariant precise discard lowp mediump highp
precision common partition active asm class union enum typedef template this resource goto inline noinline public
static extern external interface long short double half fixed unsigned superp input output filter sizeof cast
namespace using switch case default struct const true false uint atomic_uint hvec2 hvec3 hvec4 fvec2 fvec3 fvec4
vec2 vec3 vec4 dvec2 dvec3 dvec4 ivec2 ivec3 ivec4 uvec2 uvec3 uvec4 bvec2 bvec3 bvec4 mat2 mat3 mat4 dmat2 dmat3
dmat4 sampler1D sampler2D sampler3D samplerCube sampler2DShadow isampler2D usampler2D image1D image2D image3D
texture mix fract mod inversesqrt dFdx dFdy fwidth atan""".split())


PROJECTM_NAMES = set("""rad ang uv uv_orig hue_shader ret time fps frame progress bass mid treb vol
bass_att mid_att treb_att vol_att aspect texsize roam_cos roam_sin slow_roam_cos slow_roam_sin
mip_x mip_y mip_xy mip_avg blur1_min blur1_max blur2_min blur2_max blur3_min blur3_max
rand_frame rand_preset lum tex2d tex3d GetMain GetPixel GetBlur1 GetBlur2 GetBlur3
M_PI M_PI_2 M_INV_PI_2""".split()) | {"q%d" % i for i in range(1, 33)} | set("""bt_bpm bt_phase bt_beat bt_bar bt_barpos
bt_phrasepos bt_beats bt_bars bt_lock bt_beatpulse bt_barpulse bt_phrasepulse""".split())  # Bog Couture.app's beat clock
TEX_PREFIXES = ("fw", "wf", "fc", "cf", "pw", "wp", "pc", "cp")


def texture_file_name(sampler):
    """File base name projectM loads for sampler_<sampler> (TextureManager::ExtractTextureSettings)."""
    return sampler[3:] if len(sampler) > 3 and sampler[2] == "_" else sampler


class GLW:
    def __init__(self):
        glctx.init()
        self.g = glctx.GL()
        vao = C.c_uint()
        self.g.GenVertexArrays(1, C.byref(vao))
        self.g.BindVertexArray(vao.value)

    def shader(self, kind, src):
        g = self.g
        s = g.CreateShader(kind)
        arr = (C.c_char_p * 1)(src)
        g.ShaderSource(s, 1, arr, None)
        g.CompileShader(s)
        ok = C.c_int()
        g.GetShaderiv(s, GL_COMPILE_STATUS, C.byref(ok))
        if not ok.value:
            buf = C.create_string_buffer(8192)
            g.GetShaderInfoLog(s, 8192, None, buf)
            raise RuntimeError("compile error:\n" + buf.value.decode())
        return s

    def program(self, fs_src):
        g = self.g
        p = g.CreateProgram()
        g.AttachShader(p, self.shader(GL_VERTEX_SHADER, VS))
        g.AttachShader(p, self.shader(GL_FRAGMENT_SHADER, fs_src))
        g.LinkProgram(p)
        ok = C.c_int()
        g.GetProgramiv(p, GL_LINK_STATUS, C.byref(ok))
        if not ok.value:
            buf = C.create_string_buffer(8192)
            g.GetProgramInfoLog(p, 8192, None, buf)
            raise RuntimeError("link error:\n" + buf.value.decode())
        return p

    def tex(self, w, h, data=None, wrap=GL_REPEAT, mip=False, fmt=GL_RGBA8):
        g = self.g
        t = C.c_uint()
        g.GenTextures(1, C.byref(t))
        g.BindTexture(GL_TEXTURE_2D, t.value)
        ptr = None if data is None else data.ctypes.data_as(C.c_void_p)
        g.TexImage2D(GL_TEXTURE_2D, 0, fmt, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, ptr)
        g.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR if mip else GL_LINEAR)
        g.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        g.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, wrap)
        g.TexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, wrap)
        if mip:
            g.GenerateMipmap(GL_TEXTURE_2D)
        return t.value

    def fbo(self, tex):
        g = self.g
        f = C.c_uint()
        g.GenFramebuffers(1, C.byref(f))
        g.BindFramebuffer(GL_FRAMEBUFFER, f.value)
        g.FramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0)
        return f.value


# ---------------------------------------------------------------- preset parsing

def parse_milk(path):
    kv = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\r\n")
            if "=" not in line or line.startswith("["):
                continue
            k, v = line.split("=", 1)
            kv[k.strip()] = v

    def gather(prefix):
        items = []
        for k, v in kv.items():
            m = re.fullmatch(re.escape(prefix) + r"(\d+)", k)
            if m:
                items.append((int(m.group(1)), v))
        items.sort()
        return [v for _, v in items]

    def shader(prefix):
        lines = gather(prefix)
        out = []
        for l in lines:
            out.append(l[1:] if l.startswith("`") else l)
        return "\n".join(out)

    return {
        "kv": kv,
        "init": " ".join(gather("per_frame_init_")),
        "frame": " ".join(gather("per_frame_")),
        "warp": shader("warp_"),
        "comp": shader("comp_"),
    }


def eel_to_py(code):
    stmts = [s.strip() for s in code.split(";") if s.strip()]
    out = []
    for s in stmts:
        s = re.sub(r"\bif\s*\(", "_if(", s)
        out.append(s)
    return compile("\n".join(out) or "pass", "<eel>", "exec")


def _int(x):
    return float(math.trunc(x))


FUNCS = {
    "_if": lambda c, a, b: a if c != 0 else b,
    "above": lambda a, b: 1.0 if a > b else 0.0,
    "below": lambda a, b: 1.0 if a < b else 0.0,
    "equal": lambda a, b: 1.0 if a == b else 0.0,
    "sqr": lambda x: x * x,
    "sqrt": lambda x: math.sqrt(abs(x)),
    "sin": math.sin, "cos": math.cos, "tan": math.tan, "atan": math.atan,
    "atan2": math.atan2, "asin": lambda x: math.asin(max(-1, min(1, x))),
    "abs": abs, "min": min, "max": max,
    "pow": lambda a, b: math.pow(a, b) if a >= 0 or float(b).is_integer() else 0.0,
    "exp": math.exp, "log": lambda x: math.log(x) if x > 0 else 0.0,
    "int": _int, "floor": lambda x: float(math.floor(x)),
    "rand": lambda n: float(random.randrange(max(1, int(n)))),
    "sign": lambda x: float((x > 0) - (x < 0)),
    "band": lambda a, b: 1.0 if (a != 0 and b != 0) else 0.0,
    "bor": lambda a, b: 1.0 if (a != 0 or b != 0) else 0.0,
    "bnot": lambda a: 1.0 if a == 0 else 0.0,
}


class Vars(dict):
    def __missing__(self, k):
        if k in FUNCS:
            return FUNCS[k]
        return 0.0


# ---------------------------------------------------------------- synthetic audio

class Audio:
    """gabber (180bpm 4/4 distorted kicks) -> breakdown -> jungle (170bpm breaks + sub)."""

    def __init__(self, length):
        self.length = length
        self.events = []  # (time, kind, amp)
        t = 0.0
        spb = 60.0 / 180.0
        while t < 5.0:
            self.events.append((t, "k", 1.0))
            self.events.append((t + spb / 2, "h", 0.7))
            t += spb
        # breakdown 5..7: nothing but pad
        step = 60.0 / 170.0 / 4.0
        pattern = "K.K.S..S.SKKS..S"  # amen-ish
        t = 7.0
        while t < length:
            for i, ch in enumerate(pattern):
                tt = t + i * step
                if tt >= length:
                    break
                if ch == "K":
                    self.events.append((tt, "k", 0.85))
                elif ch == "S":
                    self.events.append((tt, "s", 1.0))
                self.events.append((tt, "h", 0.35))
            t += 16 * step
        self.events.sort()
        self.att = {"bass": 1.0, "mid": 1.0, "treb": 1.0, "vol": 1.0}
        self.rng = np.random.default_rng(3)

    def at(self, t, dt):
        k = s = h = 0.0
        for (et, kind, amp) in self.events:
            if et > t:
                break
            d = t - et
            if d > 0.5:
                continue
            if kind == "k":
                k += amp * math.exp(-d * 14.0)
            elif kind == "s":
                s += amp * math.exp(-d * 16.0)
            else:
                h += amp * math.exp(-d * 30.0)
        sub = 0.0
        if t >= 7.0:
            sub = 0.5 + 0.3 * math.sin(t * 2.1)
        pad = 0.35 if 5.0 <= t < 7.0 else 0.0
        n = self.rng.normal(0, 0.05, 3)
        bass = 0.45 + 2.3 * k + 0.6 * sub + pad * 0.5 + n[0]
        mid = 0.6 + 1.6 * s + 0.4 * k + pad + n[1]
        treb = 0.6 + 1.5 * h + 0.5 * s + n[2]
        vol = (bass + mid + treb) / 3.0
        cur = {"bass": bass, "mid": mid, "treb": treb, "vol": vol}
        a = 1.0 - math.exp(-dt / 0.35)
        for key in cur:
            self.att[key] += (cur[key] - self.att[key]) * a
        return cur, dict(self.att)


# ---------------------------------------------------------------- renderer

def load_texture_png(w, name, texdirs):
    for d in texdirs:
        for ext in (".png", ".jpg"):
            p = os.path.join(d, name + ext)
            if os.path.exists(p):
                im = Image.open(p).convert("RGBA")
                arr = np.ascontiguousarray(np.asarray(im, dtype=np.uint8))
                return w.tex(im.width, im.height, arr, wrap=GL_REPEAT, mip=True)
    print("  !! texture not found:", name)
    return None


def build_fs(src, which):
    if "shader_body" not in src:
        raise RuntimeError(which + ": no shader_body")
    head, body = src.split("shader_body", 1)
    fs = PRELUDE + head + "\nvoid main(){\n  vec2 uv = v_uv;\n  vec2 uv_orig = v_uv;\n  vec3 ret = vec3(0.0);\n" + body + "\n  fragColor = vec4(ret,1.0);\n}\n"
    return fs


def render(preset_path, out_prefix, W=640, H=360, FPS=30, length=12.0, texdirs=None,
           stills=(1.0, 2.6, 4.2, 6.0, 8.0, 10.5), video=True, label=None):
    if not texdirs:
        # dev tree: ../pack; release zip: "../Bog Couture"
        packs = [os.path.join(HERE, "..", d) for d in ("pack", "Bog Couture")]
        texdirs = [os.path.join(next((d for d in packs if os.path.isdir(d)), packs[0]), "textures")]
    P = parse_milk(preset_path)
    name = os.path.basename(preset_path)
    probs = lint_hlsl(name + "[warp]", P["warp"]) + lint_hlsl(name + "[comp]", P["comp"])
    for p in probs:
        print("  LINT", p)
    w = GLW()
    g = w.g
    progs = {}
    for which in ("warp", "comp"):
        fs = build_fs(P[which], which)
        try:
            progs[which] = w.program(fs.encode())
        except RuntimeError as e:
            # print with line numbers for debugging
            print("  SHADER ERROR in", which, "\n", e)
            for i, l in enumerate(fs.split("\n"), 1):
                if i > PRELUDE.count("\n") - 2:
                    print("%4d %s" % (i, l))
            raise
    blurp = w.program(BLUR_FS)

    texA = w.tex(W, H)
    texB = w.tex(W, H)
    fA, fB = w.fbo(texA), w.fbo(texB)
    blur_sizes = [(W // 2, H // 2), (W // 4, H // 4), (W // 8, H // 8)]
    blurs = [w.tex(bw, bh, wrap=GL_CLAMP_TO_EDGE) for bw, bh in blur_sizes]
    bfbos = [w.fbo(t) for t in blurs]
    outT = w.tex(W, H)
    outF = w.fbo(outT)

    rng = np.random.default_rng(7)

    def noise_tex(size, sigma):
        a = rng.random((size, size, 4))
        if sigma > 0:
            from numpy.fft import fft2, ifft2, fftfreq
            fx = fftfreq(size)[:, None]
            fy = fftfreq(size)[None, :]
            filt = np.exp(-(fx ** 2 + fy ** 2) * (size / sigma) ** 2 / 2)
            for c in range(4):
                b = np.real(ifft2(fft2(a[:, :, c]) * filt))
                b = (b - b.min()) / (b.max() - b.min() + 1e-9)
                a[:, :, c] = b
        return w.tex(size, size, np.ascontiguousarray((a * 255).astype(np.uint8)), wrap=GL_REPEAT)

    noise = [noise_tex(256, 0), noise_tex(256, 64), noise_tex(256, 24)]

    # custom textures
    custom = {}
    for which in ("warp", "comp"):
        for m in re.finditer(r"\bsampler\s+sampler_(\w+)\s*;", P[which]):
            nm = m.group(1)
            if nm in custom:
                continue
            custom[nm] = load_texture_png(w, texture_file_name(nm), texdirs)

    audio = Audio(length)
    V = Vars()
    init_code = eel_to_py(P["init"])
    frame_code = eel_to_py(P["frame"])
    V.update({"time": 0.0, "fps": float(FPS), "frame": 0.0})
    exec(init_code, {}, V)
    q_init = {("q%d" % i): V["q%d" % i] for i in range(1, 33)}

    proc = None
    if video:
        proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                 "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                                 "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "veryfast", out_prefix + ".mp4"],
                                stdin=subprocess.PIPE)
    nframes = int(length * FPS)
    still_frames = {int(s * FPS): s for s in stills}
    asp = (1.0, H / W, 1.0, W / H) if W >= H else (W / H, 1.0, H / W, 1.0)
    rp = [random.random() for _ in range(4)]
    saved = []
    buf = (C.c_ubyte * (W * H * 4))()

    def set_uniforms(prog, cur, att, t, f):
        g.UseProgram(prog)

        def u1(n, v):
            loc = g.GetUniformLocation(prog, n.encode())
            if loc >= 0:
                g.Uniform1f(loc, float(v))
        for n, v in (("time", t), ("fps", FPS), ("frame", f), ("progress", 0.5),
                     ("bass", cur["bass"]), ("mid", cur["mid"]), ("treb", cur["treb"]), ("vol", cur["vol"]),
                     ("bass_att", att["bass"]), ("mid_att", att["mid"]), ("treb_att", att["treb"]), ("vol_att", att["vol"])):
            u1(n, v)
        for i in range(1, 33):
            u1("q%d" % i, V["q%d" % i])
        for n, v in (("aspect", asp), ("texsize", (W, H, 1.0 / W, 1.0 / H)), ("rand_preset", rp),
                     ("rand_frame", [random.random() for _ in range(4)])):
            loc = g.GetUniformLocation(prog, n.encode())
            if loc >= 0:
                g.Uniform4f(loc, *[float(x) for x in v])
        unit = 0

        def bind(n, tex):
            nonlocal unit
            loc = g.GetUniformLocation(prog, n.encode())
            if loc >= 0 and tex is not None:
                g.ActiveTexture(GL_TEXTURE0 + unit)
                g.BindTexture(GL_TEXTURE_2D, tex)
                g.Uniform1i(loc, unit)
                unit += 1
        return bind

    for f in range(nframes):
        t = f / FPS
        cur, att = audio.at(t, 1.0 / FPS)
        for k, v in q_init.items():
            V[k] = v
        V.update({"time": t, "fps": float(FPS), "frame": float(f), "progress": 0.5,
                  "bass": cur["bass"], "mid": cur["mid"], "treb": cur["treb"], "vol": cur["vol"],
                  "bass_att": att["bass"], "mid_att": att["mid"], "treb_att": att["treb"], "vol_att": att["vol"],
                  "aspectx": asp[0], "aspecty": asp[1], "pixelsx": float(W), "pixelsy": float(H)})
        exec(frame_code, {}, V)

        # warp: A -> B
        g.BindFramebuffer(GL_FRAMEBUFFER, fB)
        g.Viewport(0, 0, W, H)
        bind = set_uniforms(progs["warp"], cur, att, t, f)
        bind("sampler_main", texA)
        for i, n in enumerate(("sampler_noise_lq", "sampler_noise_mq", "sampler_noise_hq")):
            bind(n, noise[i])
        for nm, tx in custom.items():
            bind("sampler_" + nm, tx)
        g.DrawArrays(GL_TRIANGLES, 0, 3)

        # blurs from B
        src = texB
        for (bw, bh), bt, bf in zip(blur_sizes, blurs, bfbos):
            g.BindFramebuffer(GL_FRAMEBUFFER, bf)
            g.Viewport(0, 0, bw, bh)
            g.UseProgram(blurp)
            g.ActiveTexture(GL_TEXTURE0)
            g.BindTexture(GL_TEXTURE_2D, src)
            g.Uniform1i(g.GetUniformLocation(blurp, b"src"), 0)
            loc = g.GetUniformLocation(blurp, b"px")
            fn = glctx.fn("glUniform2f", None, C.c_int, C.c_float, C.c_float)
            fn(loc, 1.0 / bw, 1.0 / bh)
            g.DrawArrays(GL_TRIANGLES, 0, 3)
            src = bt

        # comp: B -> out
        g.BindFramebuffer(GL_FRAMEBUFFER, outF)
        g.Viewport(0, 0, W, H)
        bind = set_uniforms(progs["comp"], cur, att, t, f)
        bind("sampler_main", texB)
        for i, n in enumerate(("sampler_blur1", "sampler_blur2", "sampler_blur3")):
            bind(n, blurs[i])
        for i, n in enumerate(("sampler_noise_lq", "sampler_noise_mq", "sampler_noise_hq")):
            bind(n, noise[i])
        for nm, tx in custom.items():
            bind("sampler_" + nm, tx)
        g.DrawArrays(GL_TRIANGLES, 0, 3)
        g.ReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, buf)
        img = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 4)[:, :, :3]
        # GL row 0 = uv.y 0 = MilkDrop top-of-screen convention -> keep row order as-is
        if proc:
            if label and t < 2.5:
                from PIL import ImageDraw, ImageFont
                im2 = Image.fromarray(img.copy())
                dr = ImageDraw.Draw(im2)
                fnt = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Medium.otf", max(12, H // 22))
                dr.rectangle([0, H - H // 11, W, H], fill=(0, 0, 0))
                dr.text((W // 40, H - H // 12), label, font=fnt, fill=(255, 255, 255))
                proc.stdin.write(np.asarray(im2).tobytes())
            else:
                proc.stdin.write(img.tobytes())
        if f in still_frames:
            saved.append((still_frames[f], img.copy()))
        texA, texB = texB, texA
        fA, fB = fB, fA

    if proc:
        proc.stdin.close()
        proc.wait()
    # contact sheet
    if saved:
        cols = 3
        rows = math.ceil(len(saved) / cols)
        sheet = Image.new("RGB", (cols * W, rows * H))
        for i, (s, im) in enumerate(saved):
            sheet.paste(Image.fromarray(im), ((i % cols) * W, (i // cols) * H))
        sheet.save(out_prefix + "_sheet.jpg", quality=88)
    return out_prefix


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("presets", nargs="+")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "renders"))
    ap.add_argument("--w", type=int, default=480)
    ap.add_argument("--h", type=int, default=270)
    ap.add_argument("--len", type=float, default=12.0)
    ap.add_argument("--novideo", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for p in a.presets:
        base = os.path.splitext(os.path.basename(p))[0]
        safe = re.sub(r"[^A-Za-z0-9]+", "_", base).strip("_")
        print("rendering", base)
        render(p, os.path.join(a.out, safe), W=a.w, H=a.h, length=a.len, video=not a.novideo,
               label=base.replace("Bog Couture - ", ""))
