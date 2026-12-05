// Bog Couture: our own projectM player (libprojectM 4.1.8 built from source, see ../build_app.sh), with the
// Mixer Lab: pick a source, motion, geoms, look and posts from mixer.py with hotkeys, and a HUD showing where you are.
//
// Settings: ~/Library/Application Support/Bog Couture Xmas/settings.txt   (written with defaults on first run)
// Keys:     ~/Library/Application Support/Bog Couture Xmas/keys.txt       (written with defaults on first run)
// Log:      ~/Library/Logs/Bog Couture Xmas.log
// Any setting can also be given on the command line as --name=value (the test rig does this).
#include <SDL.h>
#include <OpenGL/gl3.h>
#include <ApplicationServices/ApplicationServices.h>
#include <projectM-4/projectM.h>
#include <projectM-4/playlist.h>

#include <algorithm>
#include <cctype>
#include <chrono>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <mutex>
#include <random>
#include <sstream>
#include <string>
#include <sys/stat.h>
#include <vector>

extern "C" void projectm_bc_set_external(int index, double value);   // our libprojectM patch (bcx1..bcx8)
extern "C" void projectm_bc_preload_textures(projectm_handle instance); // our patch: load every texture now

#ifndef BC_PACK_ROOT
#define BC_PACK_ROOT "."
#endif

static std::string g_home = getenv("HOME") ? getenv("HOME") : ".";
static std::string g_supportDir = g_home + "/Library/Application Support/Bog Couture Xmas";
static FILE* g_log = nullptr;

static void logf(const char* fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fputc('\n', stderr);
    if (g_log)
    {
        va_start(ap, fmt);
        vfprintf(g_log, fmt, ap);
        va_end(ap);
        fputc('\n', g_log);
        fflush(g_log);
    }
}

static std::string trim(const std::string& s)
{
    size_t a = s.find_first_not_of(" \t\r\n"), b = s.find_last_not_of(" \t\r\n");
    return a == std::string::npos ? "" : s.substr(a, b - a + 1);
}

static std::string lower(std::string s)
{
    for (auto& c : s) c = (char) tolower((unsigned char) c);
    return s;
}

// ------------------------------------------------------------------ settings
struct Settings
{
    std::map<std::string, std::string> v;
    std::string get(const std::string& k) const { auto i = v.find(k); return i == v.end() ? "" : i->second; }
    double num(const std::string& k) const { return atof(get(k).c_str()); }
    bool flag(const std::string& k) const { auto s = lower(get(k)); return s == "1" || s == "true" || s == "yes" || s == "on"; }
};

static const char* DEFAULT_SETTINGS = R"(# Bog Couture player settings. One "name = value" per line; lines starting with # are ignored.
# Delete this file to get the defaults back. Any setting can also be given as --name=value on the command line.

# Where things are (the pack this app was built from, by default)
presetPath = PACK/Bog Couture/presets
texturePath = PACK/Bog Couture/textures
mixer = PACK/Source (for tinkering)/mixer.py
python = /usr/bin/python3

# Audio input: part of the device's name (e.g. X1800, BlackHole). Empty = the Mac's default input.
audioDevice = X1800

# Playlist (same meanings as projectM's settings)
presetDuration = 30
transitionDuration = 2
hardCutsEnabled = 1
hardCutDuration = 15
hardCutSensitivity = 2
beatSensitivity = 1
shuffleEnabled = 1

# Picture
fps = 60
# Load every texture at start (a few seconds of black), so changing preset never stops to read a picture file
preloadTextures = 1
fullscreen = 1
monitor = 0
width = 1280
height = 720
meshX = 48
meshY = 32

# The HUD: where (0..1 across and down from the top left), how big, how see-through, and which lines it shows.
# Lines: preset source motion geoms look posts auto lock audio fps keys
hudX = 0.02
hudY = 0.03
hudScale = 1.0
hudOpacity = 0.80
hudLines = preset source motion geoms look posts auto lock audio
hudOnStart = 0

# The Mixer Lab: start in it, and how often auto-cycle picks a new combination (seconds)
labOnStart = 0
autoSeconds = 8
)";

static const char* DEFAULT_KEYS = R"(# Bog Couture player keys. One "action = key" per line, key names as SDL writes them
# (A-Z, 0-9, Space, Return, Tab, Left, Right, Up, Down, F1-F12, Backspace, ...). Lines starting with # are ignored.
# Delete this file to get the defaults back. Cmd+Q always quits.

hud = H
lab = Tab
fullscreen = F
lock = L
next_preset = Right
prev_preset = Left
audio_next = D

# Mixer Lab (only while the lab is on)
source_prev = Q
source_next = W
motion_prev = A
motion_next = S
look_prev = Z
look_next = X
# geom_1..geom_6 toggle the folds/tears in the order mixer.py --list gives them (kaleido, mirror, tape, ...)
geom_1 = 1
geom_2 = 2
geom_3 = 3
geom_4 = 4
geom_5 = 5
geom_6 = 6
# post_1..post_3 toggle the posts (tape, night, ...)
post_1 = 7
post_2 = 8
post_3 = 9
random = R
auto = C
save = Return
drop = Space
)";

static void ensureFile(const std::string& path, const char* text)
{
    struct stat st;
    if (stat(path.c_str(), &st) != 0)
    {
        std::ofstream f(path);
        f << text;
    }
}

static void readKV(std::istream& in, std::map<std::string, std::string>& out)
{
    std::string line;
    while (std::getline(in, line))
    {
        line = trim(line);
        if (line.empty() || line[0] == '#') continue;
        auto eq = line.find('=');
        if (eq == std::string::npos) continue;
        out[trim(line.substr(0, eq))] = trim(line.substr(eq + 1));
    }
}

static std::string expandPack(std::string s)
{
    if (s.rfind("PACK/", 0) == 0) s = std::string(BC_PACK_ROOT) + s.substr(4);
    if (s.rfind("~/", 0) == 0) s = g_home + s.substr(1);
    return s;
}

// ------------------------------------------------------------------ audio capture
static std::mutex g_audioMutex;
static std::vector<float> g_audioBuf;

static void audioCallback(void*, Uint8* stream, int len)
{
    std::lock_guard<std::mutex> lock(g_audioMutex);
    const float* f = reinterpret_cast<const float*>(stream);
    size_t n = len / sizeof(float);
    if (g_audioBuf.size() < 44100 * 2) g_audioBuf.insert(g_audioBuf.end(), f, f + n);
}

struct Audio
{
    SDL_AudioDeviceID dev = 0;
    std::string name = "(none)";
    std::vector<std::string> devices;

    void list()
    {
        devices.clear();
        int n = SDL_GetNumAudioDevices(1);
        for (int i = 0; i < n; i++) devices.push_back(SDL_GetAudioDeviceName(i, 1) ? SDL_GetAudioDeviceName(i, 1) : "");
    }
    bool open(const std::string& want)
    {
        if (dev) SDL_CloseAudioDevice(dev);
        dev = 0;
        list();
        const char* pick = nullptr;
        for (auto& d : devices)
            if (!want.empty() && lower(d).find(lower(want)) != std::string::npos) { pick = d.c_str(); break; }
        SDL_AudioSpec spec{}, got{};
        spec.freq = 44100;
        spec.format = AUDIO_F32SYS;
        spec.channels = 2;
        spec.samples = 512;
        spec.callback = audioCallback;
        dev = SDL_OpenAudioDevice(pick, 1, &spec, &got, 0);
        if (!dev)
        {
            logf("audio: could not open '%s': %s", pick ? pick : "(default)", SDL_GetError());
            name = "(none)";
            return false;
        }
        name = pick ? pick : "(default input)";
        logf("audio: listening to %s", name.c_str());
        SDL_PauseAudioDevice(dev, 0);
        return true;
    }
    void openNext()
    {
        list();
        if (devices.empty()) return;
        size_t i = 0;
        for (; i < devices.size(); i++) if (devices[i] == name) break;
        open(devices[(i + 1) % devices.size()]);
    }
};

// ------------------------------------------------------------------ HUD: text drawn with CoreText into a texture
struct Hud
{
    GLuint tex = 0, prog = 0, vao = 0, vbo = 0;
    int tw = 0, th = 0;
    std::string lastText;

    static GLuint compile(GLenum type, const char* src)
    {
        GLuint s = glCreateShader(type);
        glShaderSource(s, 1, &src, nullptr);
        glCompileShader(s);
        return s;
    }
    void init()
    {
        const char* vs = "#version 330 core\nlayout(location=0) in vec2 p; layout(location=1) in vec2 t; out vec2 vt;"
                         "void main(){ vt=t; gl_Position=vec4(p,0.0,1.0); }";
        const char* fs = "#version 330 core\nin vec2 vt; uniform sampler2D tx; uniform float op; out vec4 o;"
                         "void main(){ vec4 c=texture(tx,vt); o=vec4(c.rgb, c.a*op); }";
        prog = glCreateProgram();
        glAttachShader(prog, compile(GL_VERTEX_SHADER, vs));
        glAttachShader(prog, compile(GL_FRAGMENT_SHADER, fs));
        glLinkProgram(prog);
        glGenVertexArrays(1, &vao);
        glGenBuffers(1, &vbo);
        glGenTextures(1, &tex);
    }
    // lines: each line is drawn as is; a line starting with '>' is highlighted
    void render(const std::vector<std::string>& lines, float scale)
    {
        std::string all;
        for (auto& l : lines) all += l + "\n";
        all += std::to_string(scale);
        if (all == lastText) return;
        lastText = all;
        float fs = 22.0f * scale, lh = fs * 1.35f, pad = fs * 0.7f;
        CTFontRef font = CTFontCreateWithName(CFSTR("Menlo-Bold"), fs, nullptr);
        // measure
        double maxw = 0;
        std::vector<CTLineRef> ctl;
        for (auto& raw : lines)
        {
            bool hi = !raw.empty() && raw[0] == '>';
            std::string l = hi ? raw.substr(1) : raw;
            CFStringRef str = CFStringCreateWithCString(nullptr, l.c_str(), kCFStringEncodingUTF8);
            if (!str) str = CFStringCreateWithCString(nullptr, "?", kCFStringEncodingUTF8);
            CGFloat rgb[4] = {hi ? 1.0 : 0.92, hi ? 0.85 : 0.95, hi ? 0.25 : 0.92, 1.0};
            CGColorSpaceRef csp = CGColorSpaceCreateDeviceRGB();
            CGColorRef colr = CGColorCreate(csp, rgb);
            CFStringRef keys[] = {kCTFontAttributeName, kCTForegroundColorAttributeName};
            CFTypeRef vals[] = {font, colr};
            CFDictionaryRef attr = CFDictionaryCreate(nullptr, (const void**) keys, (const void**) vals, 2,
                                                      &kCFTypeDictionaryKeyCallBacks, &kCFTypeDictionaryValueCallBacks);
            CFAttributedStringRef as = CFAttributedStringCreate(nullptr, str, attr);
            CTLineRef line = CTLineCreateWithAttributedString(as);
            maxw = std::max(maxw, CTLineGetTypographicBounds(line, nullptr, nullptr, nullptr));
            ctl.push_back(line);
            CFRelease(as); CFRelease(attr); CFRelease(colr); CFRelease(csp); CFRelease(str);
        }
        tw = (int) (maxw + pad * 2) + 2;
        th = (int) (lh * lines.size() + pad * 2) + 2;
        std::vector<uint8_t> px(tw * th * 4, 0);
        CGColorSpaceRef csp = CGColorSpaceCreateDeviceRGB();
        CGContextRef cg = CGBitmapContextCreate(px.data(), tw, th, 8, tw * 4, csp, kCGImageAlphaPremultipliedLast);
        CGContextSetRGBFillColor(cg, 0.02, 0.02, 0.03, 0.78);
        CGPathRef rr = CGPathCreateWithRoundedRect(CGRectMake(0, 0, tw, th), pad * 0.6, pad * 0.6, nullptr);
        CGContextAddPath(cg, rr);
        CGContextFillPath(cg);
        CGPathRelease(rr);
        for (size_t i = 0; i < ctl.size(); i++)
        {
            CGContextSetTextPosition(cg, pad, th - pad - lh * (i + 1) + (lh - fs) * 0.5 + fs * 0.22);
            CTLineDraw(ctl[i], cg);
            CFRelease(ctl[i]);
        }
        CGContextRelease(cg);
        CGColorSpaceRelease(csp);
        CFRelease(font);
        glBindTexture(GL_TEXTURE_2D, tex);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, tw, th, 0, GL_RGBA, GL_UNSIGNED_BYTE, px.data());
    }
    void draw(int winW, int winH, float x, float y, float opacity)
    {
        if (!tw) return;
        float x0 = x * 2 - 1, y0 = 1 - y * 2;
        float x1 = x0 + 2.0f * tw / winW, y1 = y0 - 2.0f * th / winH;
        // the bitmap's first row in memory is its top, which glTexImage2D puts at t = 0
        float v[] = {x0, y0, 0, 0, x1, y0, 1, 0, x0, y1, 0, 1, x1, y1, 1, 1};
        glViewport(0, 0, winW, winH);
        glUseProgram(prog);
        glUniform1f(glGetUniformLocation(prog, "op"), opacity);
        glBindVertexArray(vao);
        glBindBuffer(GL_ARRAY_BUFFER, vbo);
        glBufferData(GL_ARRAY_BUFFER, sizeof(v), v, GL_DYNAMIC_DRAW);
        glEnableVertexAttribArray(0);
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 16, (void*) 0);
        glEnableVertexAttribArray(1);
        glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, 16, (void*) 8);
        glActiveTexture(GL_TEXTURE0);
        glBindTexture(GL_TEXTURE_2D, tex);
        glEnable(GL_BLEND);
        glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
        glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
        glDisable(GL_BLEND);
        glBindVertexArray(0);
        glUseProgram(0);
    }
};

// ------------------------------------------------------------------ mixer.py
static std::string run(const std::string& cmd)
{
    std::string out;
    FILE* p = popen(cmd.c_str(), "r");
    if (!p) return out;
    char buf[65536];
    size_t n;
    while ((n = fread(buf, 1, sizeof(buf), p)) > 0) out.append(buf, n);
    int rc = pclose(p);
    if (rc != 0) logf("mixer: '%s' exited with %d", cmd.c_str(), rc);
    return out;
}

static std::string q(const std::string& s)
{
    std::string r = "'";
    for (char c : s) r += c == '\'' ? std::string("'\\''") : std::string(1, c);
    return r + "'";
}

struct Lab
{
    std::vector<std::string> sources, motions, geoms, looks, posts;
    int source = 0, motion = 0, look = 0;
    unsigned geomBits = 0, postBits = 0;
    bool on = false, autoCycle = false;
    double lastAuto = 0;
    std::string labText;

    bool load(const std::string& python, const std::string& mixer)
    {
        std::istringstream in(run(q(python) + " " + q(mixer) + " --list"));
        std::string line;
        while (std::getline(in, line))
        {
            std::istringstream ls(line);
            std::string slot, w;
            ls >> slot;
            std::vector<std::string> items;
            while (ls >> w) items.push_back(w);
            if (slot == "sources") sources = items;
            else if (slot == "motions") motions = items;
            else if (slot == "geoms") geoms = items;
            else if (slot == "looks") looks = items;
            else if (slot == "posts") posts = items;
        }
        labText = run(q(python) + " " + q(mixer) + " --lab");
        logf("lab: %zu sources, %zu motions, %zu geoms, %zu looks, %zu posts; lab preset %zu bytes", sources.size(),
             motions.size(), geoms.size(), looks.size(), posts.size(), labText.size());
        return !sources.empty() && !labText.empty();
    }
    void push() const
    {
        projectm_bc_set_external(0, on ? 1.0 : 0.0);
        projectm_bc_set_external(1, source);
        projectm_bc_set_external(2, motion);
        projectm_bc_set_external(3, look);
        projectm_bc_set_external(4, geomBits);
        projectm_bc_set_external(5, postBits);
    }
    static std::string pick(const std::vector<std::string>& v, int i)
    {
        return v.empty() ? "-" : v[(size_t) i % v.size()];
    }
    static std::string bits(const std::vector<std::string>& v, unsigned b)
    {
        std::string s;
        for (size_t i = 0; i < v.size(); i++) s += (b >> i & 1u ? "[" + v[i] + "] " : " " + v[i] + "  ");
        return s;
    }
    std::string combo() const
    {
        std::string g, p;
        for (size_t i = 0; i < geoms.size(); i++) if (geomBits >> i & 1u) g += (g.empty() ? "" : ",") + geoms[i];
        for (size_t i = 0; i < posts.size(); i++) if (postBits >> i & 1u) p += (p.empty() ? "" : ",") + posts[i];
        return "source=" + pick(sources, source) + " motion=" + pick(motions, motion) + " geoms=" + g + " look=" +
               pick(looks, look) + " posts=" + p;
    }
    void randomize(std::mt19937& rng)
    {
        auto r = [&](size_t n) { return n ? (int) (rng() % n) : 0; };
        source = r(sources.size());
        motion = r(motions.size());
        look = r(looks.size());
        geomBits = 0;
        for (size_t i = 0; i < geoms.size(); i++) if (rng() % 4 == 0) geomBits |= 1u << i;
        postBits = 0;
        for (size_t i = 0; i < posts.size(); i++) if (rng() % 4 == 0) postBits |= 1u << i;
    }
};

static int wrap(int v, size_t n) { return n ? (int) ((v % (int) n + (int) n) % (int) n) : 0; }

// ------------------------------------------------------------------ main
int main(int argc, char** argv)
{
    mkdir(g_supportDir.c_str(), 0755);
    mkdir((g_home + "/Library/Logs").c_str(), 0755);
    g_log = fopen((g_home + "/Library/Logs/Bog Couture Xmas.log").c_str(), "w");

    std::string settingsPath = g_supportDir + "/settings.txt", keysPath = g_supportDir + "/keys.txt";
    ensureFile(settingsPath, DEFAULT_SETTINGS);
    ensureFile(keysPath, DEFAULT_KEYS);
    Settings S;
    {
        std::istringstream d(DEFAULT_SETTINGS);
        readKV(d, S.v);
        std::ifstream f(settingsPath);
        readKV(f, S.v);
    }
    for (int i = 1; i < argc; i++)
    {
        std::string a = argv[i];
        if (a.rfind("--", 0) != 0) continue;
        auto eq = a.find('=');
        std::string k = a.substr(2, eq == std::string::npos ? std::string::npos : eq - 2);
        S.v[k] = eq == std::string::npos ? "1" : a.substr(eq + 1);
    }
    if (!S.get("displayDuration").empty() && S.get("presetDuration").empty()) S.v["presetDuration"] = S.get("displayDuration");
    std::map<std::string, std::string> keyNames;
    {
        std::istringstream d(DEFAULT_KEYS);
        readKV(d, keyNames);
        std::ifstream f(keysPath);
        readKV(f, keyNames);
    }

    if (SDL_Init(SDL_INIT_VIDEO | SDL_INIT_AUDIO) != 0)
    {
        logf("SDL_Init failed: %s", SDL_GetError());
        return 1;
    }
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_CORE);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_MINOR_VERSION, 3);
    SDL_GL_SetAttribute(SDL_GL_CONTEXT_FLAGS, SDL_GL_CONTEXT_FORWARD_COMPATIBLE_FLAG);
    SDL_GL_SetAttribute(SDL_GL_DOUBLEBUFFER, 1);

    int monitor = std::max(0, std::min((int) S.num("monitor"), SDL_GetNumVideoDisplays() - 1));
    bool fullscreen = S.flag("fullscreen");
    int w = std::max(160, (int) S.num("width")), h = std::max(90, (int) S.num("height"));
    Uint32 wflags = SDL_WINDOW_OPENGL | SDL_WINDOW_RESIZABLE | SDL_WINDOW_ALLOW_HIGHDPI;
    if (fullscreen) wflags |= SDL_WINDOW_FULLSCREEN_DESKTOP;
    SDL_Window* win = SDL_CreateWindow("Bog Couture", SDL_WINDOWPOS_CENTERED_DISPLAY(monitor),
                                       SDL_WINDOWPOS_CENTERED_DISPLAY(monitor), w, h, wflags);
    if (!win)
    {
        logf("window: %s", SDL_GetError());
        return 1;
    }
    SDL_GLContext gl = SDL_GL_CreateContext(win);
    SDL_GL_SetSwapInterval(1);
    if (fullscreen) SDL_ShowCursor(SDL_DISABLE);

    projectm_handle pm = projectm_create();
    if (!pm)
    {
        logf("projectM could not start (OpenGL 3.3 core needed)");
        return 1;
    }
    int dw, dh;
    SDL_GL_GetDrawableSize(win, &dw, &dh);
    projectm_set_window_size(pm, dw, dh);
    projectm_set_fps(pm, (int) S.num("fps"));
    projectm_set_mesh_size(pm, (size_t) S.num("meshX"), (size_t) S.num("meshY"));
    projectm_set_preset_duration(pm, S.num("presetDuration"));
    projectm_set_soft_cut_duration(pm, S.num("transitionDuration"));
    projectm_set_hard_cut_enabled(pm, S.flag("hardCutsEnabled"));
    projectm_set_hard_cut_duration(pm, S.num("hardCutDuration"));
    projectm_set_hard_cut_sensitivity(pm, (float) S.num("hardCutSensitivity"));
    projectm_set_beat_sensitivity(pm, (float) S.num("beatSensitivity"));
    projectm_set_aspect_correction(pm, true);
    std::string texPath = expandPack(S.get("texturePath")), presetPath = expandPack(S.get("presetPath"));
    const char* tp[] = {texPath.c_str()};
    projectm_set_texture_search_paths(pm, tp, 1);
    if (S.flag("preloadTextures"))
    {
        glClearColor(0, 0, 0, 1);
        glClear(GL_COLOR_BUFFER_BIT);
        SDL_GL_SwapWindow(win);
        auto pt0 = std::chrono::steady_clock::now();
        projectm_bc_preload_textures(pm);
        logf("textures preloaded in %.1f s", std::chrono::duration<double>(std::chrono::steady_clock::now() - pt0).count());
    }

    projectm_playlist_handle pl = projectm_playlist_create(pm);
    projectm_playlist_set_shuffle(pl, S.flag("shuffleEnabled"));
    uint32_t added = projectm_playlist_add_path(pl, presetPath.c_str(), true, false);
    projectm_playlist_sort(pl, 0, projectm_playlist_size(pl), SORT_PREDICATE_FILENAME_ONLY, SORT_ORDER_ASCENDING);
    logf("presets: %u from %s; textures from %s", added, presetPath.c_str(), texPath.c_str());
    std::string currentPreset = "-";
    projectm_playlist_set_preset_switched_event_callback(
        pl, [](bool, unsigned int index, void* ud) {
            auto* st = static_cast<std::pair<projectm_playlist_handle, std::string*>*>(ud);
            char* item = projectm_playlist_item(st->first, index);
            if (item)
            {
                std::string s = item;
                auto sl = s.find_last_of('/');
                s = s.substr(sl == std::string::npos ? 0 : sl + 1);
                if (s.size() > 5 && s.substr(s.size() - 5) == ".milk") s = s.substr(0, s.size() - 5);
                if (s.rfind("Bog Couture - ", 0) == 0) s = s.substr(14);
                *st->second = s;
                projectm_playlist_free_string(item);
            }
        },
        new std::pair<projectm_playlist_handle, std::string*>(pl, &currentPreset));
    if (added) projectm_playlist_play_next(pl, true);

    Audio audio;
    audio.open(S.get("audioDevice"));

    Hud hud;
    hud.init();
    bool hudOn = S.flag("hudOnStart");
    std::vector<std::string> hudLines;
    {
        std::istringstream ls(S.get("hudLines"));
        std::string w2;
        while (ls >> w2) hudLines.push_back(w2);
    }

    Lab lab;
    std::string python = S.get("python"), mixer = expandPack(S.get("mixer"));
    bool labReady = lab.load(python, mixer);
    std::mt19937 rng((unsigned) std::chrono::steady_clock::now().time_since_epoch().count());
    std::string flashMsg;
    double flashUntil = 0;
    auto note = [&](const std::string& m, double now) { flashMsg = m; flashUntil = now + 2.5; logf("%s", m.c_str()); };

    auto enterLab = [&](double now) {
        if (!labReady) labReady = lab.load(python, mixer);
        if (!labReady) { note("Mixer Lab: mixer.py did not answer (see the log)", now); return; }
        lab.on = true;
        lab.push();
        projectm_set_preset_locked(pm, true);
        projectm_load_preset_data(pm, lab.labText.c_str(), true);
        currentPreset = "Mixer Lab";
        lab.lastAuto = now;
    };
    auto leaveLab = [&]() {
        lab.on = false;
        lab.push();
        projectm_set_preset_locked(pm, false);
        projectm_playlist_play_next(pl, false);
    };
    auto keyIs = [&](const SDL_Keysym& ks, const char* action) {
        auto i = keyNames.find(action);
        if (i == keyNames.end() || i->second.empty()) return false;
        SDL_Keycode sym = ks.sym;      // keypad digits count as the number-row digits
        if (sym >= SDLK_KP_1 && sym <= SDLK_KP_9) sym = SDLK_1 + (sym - SDLK_KP_1);
        else if (sym == SDLK_KP_0) sym = SDLK_0;
        else if (sym == SDLK_KP_ENTER) sym = SDLK_RETURN;
        return SDL_GetKeyFromName(i->second.c_str()) == sym;
    };

    auto t0 = std::chrono::steady_clock::now();
    double fpsShown = 0, fpsAcc = 0;
    int fpsFrames = 0;
    bool dropPulse = false;
    if (S.flag("labOnStart")) enterLab(0);
    bool running = true;
    while (running)
    {
        double now = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        SDL_Event e;
        while (SDL_PollEvent(&e))
        {
            if (e.type == SDL_QUIT) running = false;
            else if (e.type == SDL_WINDOWEVENT && (e.window.event == SDL_WINDOWEVENT_SIZE_CHANGED || e.window.event == SDL_WINDOWEVENT_RESIZED))
            {
                SDL_GL_GetDrawableSize(win, &dw, &dh);
                projectm_set_window_size(pm, dw, dh);
            }
            else if (e.type == SDL_KEYDOWN && !e.key.repeat)
            {
                const SDL_Keysym& k = e.key.keysym;
                if (S.flag("logKeys")) logf("key: %s (%d)", SDL_GetKeyName(k.sym), (int) k.sym);
                if ((k.mod & KMOD_GUI) && k.sym == SDLK_q) running = false;
                else if (keyIs(k, "hud")) hudOn = !hudOn;
                else if (keyIs(k, "lab")) { if (lab.on) leaveLab(); else enterLab(now); }
                else if (keyIs(k, "fullscreen"))
                {
                    fullscreen = !fullscreen;
                    SDL_SetWindowFullscreen(win, fullscreen ? SDL_WINDOW_FULLSCREEN_DESKTOP : 0);
                    SDL_ShowCursor(fullscreen ? SDL_DISABLE : SDL_ENABLE);
                }
                else if (keyIs(k, "lock") && !lab.on) projectm_set_preset_locked(pm, !projectm_get_preset_locked(pm));
                else if (keyIs(k, "audio_next")) { audio.openNext(); note("Audio: " + audio.name, now); }
                else if (!lab.on && keyIs(k, "next_preset")) projectm_playlist_play_next(pl, false);
                else if (!lab.on && keyIs(k, "prev_preset")) projectm_playlist_play_previous(pl, false);
                else if (lab.on)
                {
                    bool changed = true;
                    if (keyIs(k, "source_prev")) lab.source = wrap(lab.source - 1, lab.sources.size());
                    else if (keyIs(k, "source_next")) lab.source = wrap(lab.source + 1, lab.sources.size());
                    else if (keyIs(k, "motion_prev")) lab.motion = wrap(lab.motion - 1, lab.motions.size());
                    else if (keyIs(k, "motion_next")) lab.motion = wrap(lab.motion + 1, lab.motions.size());
                    else if (keyIs(k, "look_prev")) lab.look = wrap(lab.look - 1, lab.looks.size());
                    else if (keyIs(k, "look_next")) lab.look = wrap(lab.look + 1, lab.looks.size());
                    else if (keyIs(k, "random")) lab.randomize(rng);
                    else if (keyIs(k, "auto")) { lab.autoCycle = !lab.autoCycle; lab.lastAuto = now; }
                    else if (keyIs(k, "drop")) dropPulse = true;
                    else if (keyIs(k, "save"))
                    {
                        std::string path = mixer.substr(0, mixer.find_last_of('/')) + "/saved_mixes.txt";
                        std::ofstream f(path, std::ios::app);
                        f << lab.combo() << "\n";
                        note("Saved: " + lab.combo(), now);
                    }
                    else
                    {
                        changed = false;
                        for (int i = 0; i < 6; i++)
                            if (keyIs(k, ("geom_" + std::to_string(i + 1)).c_str()) && (size_t) i < lab.geoms.size()) { lab.geomBits ^= 1u << i; changed = true; }
                        for (int i = 0; i < 3; i++)
                            if (keyIs(k, ("post_" + std::to_string(i + 1)).c_str()) && (size_t) i < lab.posts.size()) { lab.postBits ^= 1u << i; changed = true; }
                    }
                    if (changed) lab.push();
                }
            }
        }
        if (lab.on && lab.autoCycle && now - lab.lastAuto > std::max(1.0, S.num("autoSeconds")))
        {
            lab.randomize(rng);
            lab.push();
            lab.lastAuto = now;
        }

        {
            std::lock_guard<std::mutex> lock(g_audioMutex);
            size_t frames = g_audioBuf.size() / 2, maxf = projectm_pcm_get_max_samples();
            size_t off = 0;
            while (frames > 0)
            {
                size_t n = std::min(frames, maxf);
                projectm_pcm_add_float(pm, g_audioBuf.data() + off * 2, (unsigned) n, PROJECTM_STEREO);
                off += n;
                frames -= n;
            }
            g_audioBuf.clear();
        }
        projectm_bc_set_external(6, dropPulse ? 1.0 : 0.0);
        glBindFramebuffer(GL_FRAMEBUFFER, 0);
        projectm_opengl_render_frame(pm);
        if (dropPulse) { dropPulse = false; note("Drop!", now); }

        fpsFrames++;
        if (now - fpsAcc >= 1.0) { fpsShown = fpsFrames / (now - fpsAcc); fpsFrames = 0; fpsAcc = now; }
        if (hudOn || now < flashUntil)
        {
            std::vector<std::string> L;
            if (hudOn)
            {
                for (auto& item : hudLines)
                {
                    if (item == "preset") L.push_back(std::string(lab.on ? ">MIXER LAB" : "PRESET  ") + (lab.on ? "" : currentPreset));
                    else if (!lab.on) {
                        if (item == "lock") L.push_back(std::string("LOCK    ") + (projectm_get_preset_locked(pm) ? "on" : "off"));
                        else if (item == "audio") L.push_back("AUDIO   " + audio.name);
                        else if (item == "fps") L.push_back("FPS     " + std::to_string((int) std::lround(fpsShown)));
                    }
                    else if (item == "source") L.push_back("SOURCE  < " + Lab::pick(lab.sources, lab.source) + " >   (" + keyNames["source_prev"] + "/" + keyNames["source_next"] + ")");
                    else if (item == "motion") L.push_back("MOTION  < " + Lab::pick(lab.motions, lab.motion) + " >   (" + keyNames["motion_prev"] + "/" + keyNames["motion_next"] + ")");
                    else if (item == "geoms") L.push_back("FOLDS   " + Lab::bits(lab.geoms, lab.geomBits) + "  (" + keyNames["geom_1"] + "..)");
                    else if (item == "look") L.push_back("LOOK    < " + Lab::pick(lab.looks, lab.look) + " >   (" + keyNames["look_prev"] + "/" + keyNames["look_next"] + ")");
                    else if (item == "posts") L.push_back("POSTS   " + Lab::bits(lab.posts, lab.postBits) + "  (" + keyNames["post_1"] + "..)");
                    else if (item == "auto") L.push_back(std::string("AUTO    ") + (lab.autoCycle ? ">on" : "off") + "   (" + keyNames["auto"] + ")");
                    else if (item == "audio") L.push_back("AUDIO   " + audio.name);
                    else if (item == "fps") L.push_back("FPS     " + std::to_string((int) std::lround(fpsShown)));
                    else if (item == "keys") L.push_back("random " + keyNames["random"] + "  save " + keyNames["save"] + "  drop " + keyNames["drop"] + "  lab " + keyNames["lab"]);
                }
                for (auto& l : L) if (l.find(">on") != std::string::npos) { l.erase(l.find(">on"), 1); l = ">" + l; }
            }
            if (now < flashUntil) L.push_back(">" + flashMsg);
            hud.render(L, (float) S.num("hudScale") * (dw > 2000 ? 2.0f : 1.0f));
            hud.draw(dw, dh, (float) S.num("hudX"), (float) S.num("hudY"), (float) S.num("hudOpacity"));
        }
        SDL_GL_SwapWindow(win);
    }

    projectm_playlist_destroy(pl);
    projectm_destroy(pm);
    if (audio.dev) SDL_CloseAudioDevice(audio.dev);
    SDL_GL_DeleteContext(gl);
    SDL_DestroyWindow(win);
    SDL_Quit();
    return 0;
}
