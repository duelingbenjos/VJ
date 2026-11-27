// Bog Couture additions to projectMSDL: the Mixer Lab, its HUD and hotkeys, and the app's own settings file.
// See MixerLab.h and "Source (for tinkering)/app/README.txt".
#include "MixerLab.h"

#include "AudioCapture.h"
#include "ProjectMWrapper.h"
#include "SDLRenderingWindow.h"

#include "notifications/PlaybackControlNotification.h"
#include "notifications/UpdateWindowTitleNotification.h"

#if __has_include("BogCouturePack.h")
#include "BogCouturePack.h" // written by build_app.sh: #define BC_PACK_ROOT "<the pack folder>"
#endif
#ifndef BC_PACK_ROOT
#define BC_PACK_ROOT "."
#endif

#include "imgui.h"

#include <Poco/File.h>
#include <Poco/NotificationCenter.h>
#include <Poco/Path.h>
#include <Poco/Util/Application.h>

#include <algorithm>
#include <cctype>
#include <cfloat>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <sstream>
#include <unistd.h>

namespace {

const char* DEFAULT_KEYS = R"(# Bog Couture keys. One "action = key" per line, key names as SDL writes them
# (A-Z, 0-9, Space, Return, Tab, Left, Right, Up, Down, F1-F12, Backspace, ...). Lines starting with # are ignored.
# Delete this file to get the defaults back.
#
# projectM's own keys always keep their meaning outside the Mixer Lab: Esc (menu), A, N, P, R, Y, Space, Backspace,
# Up, Down, and Cmd+C, Cmd+F, Cmd+I, Cmd+M, Cmd+Q. A key below that lands on one of those only works in the lab.
# Esc always shows and hides the menu, and none of these keys work while you are typing in the menu.

hud = H
lab = Tab
fullscreen = F
lock = L
next_preset = Right
prev_preset = Left
audio_next = D

# Mixer Lab (only while the lab is on; here they win over projectM's A, R and Space)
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

const char* LAB_ACTIONS[] = {"source_prev", "source_next", "motion_prev", "motion_next", "look_prev", "look_next",
                             "random", "auto", "drop", "save", "geom_1", "geom_2", "geom_3", "geom_4", "geom_5",
                             "geom_6", "post_1", "post_2", "post_3"};

std::string Trim(const std::string& s)
{
    size_t a = s.find_first_not_of(" \t\r\n"), b = s.find_last_not_of(" \t\r\n");
    return a == std::string::npos ? "" : s.substr(a, b - a + 1);
}

std::string Lower(std::string s)
{
    for (auto& c : s)
    {
        c = static_cast<char>(tolower(static_cast<unsigned char>(c)));
    }
    return s;
}

void ReadKV(std::istream& in, std::map<std::string, std::string>& out)
{
    std::string line;
    while (std::getline(in, line))
    {
        line = Trim(line);
        if (line.empty() || line[0] == '#')
        {
            continue;
        }
        auto eq = line.find('=');
        if (eq == std::string::npos)
        {
            continue;
        }
        out[Trim(line.substr(0, eq))] = Trim(line.substr(eq + 1));
    }
}

bool Truthy(const std::string& v)
{
    auto s = Lower(v);
    return s == "1" || s == "true" || s == "yes" || s == "on";
}

std::string Shell(const std::string& s)
{
    std::string r = "'";
    for (char c : s)
    {
        r += c == '\'' ? std::string("'\\''") : std::string(1, c);
    }
    return r + "'";
}

std::string Run(const std::string& cmd, Poco::Logger& logger)
{
    std::string out;
    FILE* p = popen(cmd.c_str(), "r");
    if (!p)
    {
        return out;
    }
    char buf[65536];
    size_t n;
    while ((n = fread(buf, 1, sizeof(buf), p)) > 0)
    {
        out.append(buf, n);
    }
    int rc = pclose(p);
    if (rc != 0)
    {
        poco_error_f2(logger, "mixer: '%s' exited with %d", cmd, rc);
    }
    return out;
}

/// projectM's own keys when no Cmd/Ctrl is held (RenderLoop::KeyEvent). Ours never take these outside the lab.
bool IsOriginalKey(SDL_Keycode sym)
{
    switch (sym)
    {
        case SDLK_ESCAPE:
        case SDLK_a:
        case SDLK_n:
        case SDLK_p:
        case SDLK_r:
        case SDLK_y:
        case SDLK_BACKSPACE:
        case SDLK_SPACE:
        case SDLK_UP:
        case SDLK_DOWN:
            return true;
        default:
            return false;
    }
}

std::string Pick(const std::vector<std::string>& v, int i)
{
    return v.empty() ? "-" : v[static_cast<size_t>(i) % v.size()];
}

std::string Bits(const std::vector<std::string>& v, unsigned b)
{
    std::string s;
    for (size_t i = 0; i < v.size(); i++)
    {
        s += (b >> i & 1u ? "[" + v[i] + "] " : " " + v[i] + "  ");
    }
    return s;
}

int Wrap(int v, size_t n)
{
    return n ? static_cast<int>((v % static_cast<int>(n) + static_cast<int>(n)) % static_cast<int>(n)) : 0;
}

} // namespace

// ------------------------------------------------------------------------------------------ settings

std::string BogCouture::SupportDir()
{
    return Poco::Path::home() + "Library/Application Support/Bog Couture/";
}

std::string BogCouture::PackRoot()
{
    return BC_PACK_ROOT;
}

std::string BogCouture::ExpandPath(const std::string& path)
{
    std::string s = path;
    if (s.rfind("PACK/", 0) == 0)
    {
        s = PackRoot() + s.substr(4);
    }
    if (s.rfind("~/", 0) == 0)
    {
        s = Poco::Path::home() + s.substr(2);
    }
    return s;
}

void BogCouture::SeedUserConfiguration(const std::string& propertiesFile)
{
    if (Poco::File(propertiesFile).exists())
    {
        return;
    }
    Poco::File(SupportDir()).createDirectories();

    // The old player's settings (same meanings), if Benji has them; these defaults otherwise.
    std::map<std::string, std::string> old{
        {"presetPath", "PACK/Bog Couture/presets"},
        {"texturePath", "PACK/Bog Couture/textures"},
        {"mixer", "PACK/Source (for tinkering)/mixer.py"},
        {"python", "/usr/bin/python3"},
        {"audioDevice", "X1800"},
        {"presetDuration", "30"},
        {"transitionDuration", "2"},
        {"hardCutsEnabled", "1"},
        {"hardCutDuration", "15"},
        {"hardCutSensitivity", "2"},
        {"beatSensitivity", "1"},
        {"shuffleEnabled", "1"},
        {"fps", "60"},
        {"preloadTextures", "1"},
        {"fullscreen", "1"},
        {"monitor", "0"},
        {"width", "1280"},
        {"height", "720"},
        {"meshX", "48"},
        {"meshY", "32"},
        {"hudX", "0.02"},
        {"hudY", "0.03"},
        {"hudScale", "1.0"},
        {"hudOpacity", "0.80"},
        {"hudLines", "preset source motion geoms look posts auto lock audio"},
        {"hudOnStart", "0"},
        {"labOnStart", "0"},
        {"autoSeconds", "8"}};
    std::string from = "the defaults";
    {
        std::ifstream f(SupportDir() + "settings.txt");
        if (f)
        {
            ReadKV(f, old);
            from = "settings.txt";
        }
    }
    auto b = [&](const char* k) { return std::string(Truthy(old[k]) ? "true" : "false"); };
    int monitor = atoi(old["monitor"].c_str());     // old player: 0 = main screen, 1 = the next; projectM: 0 = default, 1 = first

    std::ostringstream o;
    o << "# Bog Couture settings, in projectM's own settings format. Made on first run from " << from << "\n"
      << "# (~/Library/Application Support/Bog Couture/settings.txt is the old player's file).\n"
      << "# Change them in the app (Esc, File > Settings..., then Save Settings) or here. Delete this file to start\n"
      << "# again. Every setting, with notes: Bog Couture.app/Contents/Resources/Bog Couture.properties\n\n"
      << "projectM.presetPath = " << BogCouture::ExpandPath(old["presetPath"]) << "\n"
      << "projectM.texturePath = " << BogCouture::ExpandPath(old["texturePath"]) << "\n"
      << "projectM.enableSplash = false\n"
      << "projectM.displayDuration = " << old["presetDuration"] << "\n"
      << "projectM.transitionDuration = " << old["transitionDuration"] << "\n"
      << "projectM.hardCutsEnabled = " << b("hardCutsEnabled") << "\n"
      << "projectM.hardCutDuration = " << old["hardCutDuration"] << "\n"
      << "projectM.hardCutSensitivity = " << old["hardCutSensitivity"] << "\n"
      << "projectM.beatSensitivity = " << old["beatSensitivity"] << "\n"
      << "projectM.shuffleEnabled = " << b("shuffleEnabled") << "\n"
      << "projectM.presetLocked = false\n"
      << "projectM.fps = " << old["fps"] << "\n"
      << "projectM.meshX = " << old["meshX"] << "\n"
      << "projectM.meshY = " << old["meshY"] << "\n"
      << "projectM.aspectCorrectionEnabled = true\n"
      << "audio.device = " << old["audioDevice"] << "\n"
      << "window.fullscreen = " << b("fullscreen") << "\n"
      << "window.monitor = " << (monitor > 0 ? monitor + 1 : 0) << "\n"
      << "window.width = " << old["width"] << "\n"
      << "window.height = " << old["height"] << "\n"
      << "window.waitForVerticalSync = true\n"
      << "window.adaptiveVerticalSync = true\n"
      << "\n# Bog Couture's own (File > Settings..., the Mixer Lab & HUD tab)\n"
      << "bogCouture.preloadTextures = " << b("preloadTextures") << "\n"
      << "bogCouture.hudOnStart = " << b("hudOnStart") << "\n"
      << "bogCouture.hudX = " << old["hudX"] << "\n"
      << "bogCouture.hudY = " << old["hudY"] << "\n"
      << "bogCouture.hudScale = " << old["hudScale"] << "\n"
      << "bogCouture.hudOpacity = " << old["hudOpacity"] << "\n"
      << "bogCouture.hudLines = " << old["hudLines"] << "\n"
      << "bogCouture.labOnStart = " << b("labOnStart") << "\n"
      << "bogCouture.autoSeconds = " << old["autoSeconds"] << "\n"
      << "bogCouture.mixer = " << BogCouture::ExpandPath(old["mixer"]) << "\n"
      << "bogCouture.python = " << old["python"] << "\n";

    // Written whole and then renamed, so several copies starting at once (the test rig) never see half a file.
    std::string tmp = propertiesFile + "." + std::to_string(getpid()) + ".tmp";
    {
        std::ofstream f(tmp);
        f << o.str();
    }
    if (!Poco::File(propertiesFile).exists())
    {
        Poco::File(tmp).renameTo(propertiesFile);
    }
    else
    {
        Poco::File(tmp).remove();
    }
}

// ------------------------------------------------------------------------------------------ the subsystem

const char* MixerLab::name() const
{
    return "Bog Couture Mixer Lab";
}

void MixerLab::initialize(Poco::Util::Application& app)
{
    _config = app.config().createView("bogCouture");
    auto& projectMWrapper = app.getSubsystem<ProjectMWrapper>();
    _projectM = projectMWrapper.ProjectM();
    _playlist = projectMWrapper.Playlist();
    _startTicks = SDL_GetTicks64();
    _rng.seed(static_cast<unsigned>(SDL_GetPerformanceCounter()));

    // keys.txt (shared with the old player, same format)
    std::string keysPath = BogCouture::SupportDir() + "keys.txt";
    if (!Poco::File(keysPath).exists())
    {
        Poco::File(BogCouture::SupportDir()).createDirectories();
        std::ofstream f(keysPath);
        f << DEFAULT_KEYS;
    }
    {
        std::istringstream d(DEFAULT_KEYS);
        ReadKV(d, _keys);
        std::ifstream f(keysPath);
        ReadKV(f, _keys);
    }
    for (const char* action : {"hud", "lab", "fullscreen", "lock", "next_preset", "prev_preset", "audio_next"})
    {
        auto key = SDL_GetKeyFromName(KeyName(action).c_str());
        if (key != SDLK_UNKNOWN && IsOriginalKey(key))
        {
            poco_warning_f2(_logger, "keys.txt: %s = %s is one of projectM's own keys, so it keeps projectM's meaning.",
                            std::string(action), KeyName(action));
        }
    }

    _python = _config->getString("python", "/usr/bin/python3");
    _mixer = BogCouture::ExpandPath(_config->getString("mixer", "PACK/Source (for tinkering)/mixer.py"));
    _hudOn = _config->getBool("hudOnStart", false);
    _ready = Load();
    Push();
}

void MixerLab::uninitialize()
{
    _projectM = nullptr;
    _playlist = nullptr;
}

bool MixerLab::Load()
{
    std::istringstream in(Run(Shell(_python) + " " + Shell(_mixer) + " --list", _logger));
    std::string line;
    while (std::getline(in, line))
    {
        std::istringstream ls(line);
        std::string slot, w;
        ls >> slot;
        std::vector<std::string> items;
        while (ls >> w)
        {
            items.push_back(w);
        }
        if (slot == "sources") _parts.sources = items;
        else if (slot == "motions") _parts.motions = items;
        else if (slot == "geoms") _parts.geoms = items;
        else if (slot == "looks") _parts.looks = items;
        else if (slot == "posts") _parts.posts = items;
    }
    _labText = Run(Shell(_python) + " " + Shell(_mixer) + " --lab", _logger);
    poco_information(_logger, Poco::format("lab: %z sources, %z motions, %z geoms, %z looks, %z posts; lab preset %z bytes (%s)",
                                           _parts.sources.size(), _parts.motions.size(), _parts.geoms.size(),
                                           _parts.looks.size(), _parts.posts.size(), _labText.size(), _mixer));
    return !_parts.sources.empty() && !_labText.empty();
}

void MixerLab::Start()
{
    if (_config->getBool("labOnStart", false))
    {
        EnterLab();
    }
}

double MixerLab::Now() const
{
    return static_cast<double>(SDL_GetTicks64() - _startTicks) * 0.001;
}

void MixerLab::Push() const
{
    projectm_bc_set_external(0, _on ? 1.0 : 0.0);
    projectm_bc_set_external(1, _source);
    projectm_bc_set_external(2, _motion);
    projectm_bc_set_external(3, _look);
    projectm_bc_set_external(4, _geomBits);
    projectm_bc_set_external(5, _postBits);
}

void MixerLab::EnterLab()
{
    if (!_ready)
    {
        _ready = Load();
    }
    if (!_ready)
    {
        Note("Mixer Lab: mixer.py did not answer (see the log)");
        return;
    }
    _on = true;
    Push();
    projectm_set_preset_locked(_projectM, true);
    projectm_load_preset_data(_projectM, _labText.c_str(), true);
    _lastAuto = Now();
    poco_information(_logger, "Mixer Lab on");
    Poco::NotificationCenter::defaultCenter().postNotification(new UpdateWindowTitleNotification);
}

void MixerLab::LeaveLab(bool playNext)
{
    _on = false;
    Push();
    projectm_set_preset_locked(_projectM, Poco::Util::Application::instance().config().getBool("projectM.presetLocked", false));
    poco_information(_logger, "Mixer Lab off");
    if (playNext)
    {
        projectm_playlist_play_next(_playlist, false);
    }
    Poco::NotificationCenter::defaultCenter().postNotification(new UpdateWindowTitleNotification);
}

void MixerLab::ToggleLab()
{
    if (_on)
    {
        LeaveLab(true);
    }
    else
    {
        EnterLab();
    }
}

void MixerLab::Randomize()
{
    auto r = [&](size_t n) { return n ? static_cast<int>(_rng() % n) : 0; };
    _source = r(_parts.sources.size());
    _motion = r(_parts.motions.size());
    _look = r(_parts.looks.size());
    _geomBits = 0;
    for (size_t i = 0; i < _parts.geoms.size(); i++)
    {
        if (_rng() % 4 == 0) _geomBits |= 1u << i;
    }
    _postBits = 0;
    for (size_t i = 0; i < _parts.posts.size(); i++)
    {
        if (_rng() % 4 == 0) _postBits |= 1u << i;
    }
}

std::string MixerLab::Combo() const
{
    std::string g, p;
    for (size_t i = 0; i < _parts.geoms.size(); i++)
    {
        if (_geomBits >> i & 1u) g += (g.empty() ? "" : ",") + _parts.geoms[i];
    }
    for (size_t i = 0; i < _parts.posts.size(); i++)
    {
        if (_postBits >> i & 1u) p += (p.empty() ? "" : ",") + _parts.posts[i];
    }
    return "source=" + Pick(_parts.sources, _source) + " motion=" + Pick(_parts.motions, _motion) + " geoms=" + g +
           " look=" + Pick(_parts.looks, _look) + " posts=" + p;
}

void MixerLab::Save()
{
    std::string path = _mixer.substr(0, _mixer.find_last_of('/')) + "/saved_mixes.txt";
    std::ofstream f(path, std::ios::app);
    f << Combo() << "\n";
    Note("Saved: " + Combo());
}

void MixerLab::Note(const std::string& message)
{
    _message = message;
    _messageUntil = Now() + 2.5;
    poco_information(_logger, message);
}

std::string MixerLab::KeyName(const std::string& action) const
{
    auto i = _keys.find(action);
    return i == _keys.end() ? "" : i->second;
}

bool MixerLab::KeyIs(const SDL_Keysym& key, const std::string& action) const
{
    auto name = KeyName(action);
    if (name.empty())
    {
        return false;
    }
    SDL_Keycode sym = key.sym; // keypad digits count as the number-row digits
    if (sym >= SDLK_KP_1 && sym <= SDLK_KP_9) sym = SDLK_1 + (sym - SDLK_KP_1);
    else if (sym == SDLK_KP_0) sym = SDLK_0;
    else if (sym == SDLK_KP_ENTER) sym = SDLK_RETURN;
    return SDL_GetKeyFromName(name.c_str()) == sym;
}

bool MixerLab::KeyDown(const SDL_KeyboardEvent& event)
{
    const SDL_Keysym& k = event.keysym;
    if (_config->getBool("logKeys", false))
    {
        poco_information_f3(_logger, "key: %s (%d) mod %d", std::string(SDL_GetKeyName(k.sym)), static_cast<int>(k.sym), static_cast<int>(k.mod));
    }
    if (k.sym == SDLK_ESCAPE || (k.mod & (KMOD_GUI | KMOD_CTRL | KMOD_ALT)))
    {
        return false; // Esc always shows/hides the menu; Cmd+Q, Cmd+F, Cmd+C... stay projectM's
    }

    bool original = IsOriginalKey(k.sym);
    auto ours = [&](const char* a) { return !original && KeyIs(k, a); };
    std::string action;
    if (ours("hud")) action = "hud";
    else if (ours("lab")) action = "lab";
    else if (ours("fullscreen")) action = "fullscreen";
    else if (ours("audio_next")) action = "audio_next";
    else if (!_on && ours("lock")) action = "lock";
    else if (!_on && ours("next_preset")) action = "next_preset";
    else if (!_on && ours("prev_preset")) action = "prev_preset";
    else if (_on)
    {
        for (const char* a : LAB_ACTIONS)
        {
            if (KeyIs(k, a))
            {
                action = a;
                break;
            }
        }
    }
    if (action.empty())
    {
        return false;
    }
    if (event.repeat)
    {
        return true; // held down: ours fire once, and the key never reaches projectM's handler
    }

    auto& app = Poco::Util::Application::instance();
    auto& notifications = Poco::NotificationCenter::defaultCenter();
    bool shift = (k.mod & KMOD_SHIFT) != 0;
    using Action = PlaybackControlNotification::Action;

    if (action == "hud") _hudOn = !_hudOn;
    else if (action == "lab") ToggleLab();
    else if (action == "fullscreen") app.getSubsystem<SDLRenderingWindow>().ToggleFullscreen();
    else if (action == "audio_next") app.getSubsystem<AudioCapture>().NextAudioDevice();
    else if (action == "lock") notifications.postNotification(new PlaybackControlNotification(Action::TogglePresetLocked));
    else if (action == "next_preset") notifications.postNotification(new PlaybackControlNotification(Action::NextPreset, shift));
    else if (action == "prev_preset") notifications.postNotification(new PlaybackControlNotification(Action::PreviousPreset, shift));
    else
    {
        if (action == "source_prev") _source = Wrap(_source - 1, _parts.sources.size());
        else if (action == "source_next") _source = Wrap(_source + 1, _parts.sources.size());
        else if (action == "motion_prev") _motion = Wrap(_motion - 1, _parts.motions.size());
        else if (action == "motion_next") _motion = Wrap(_motion + 1, _parts.motions.size());
        else if (action == "look_prev") _look = Wrap(_look - 1, _parts.looks.size());
        else if (action == "look_next") _look = Wrap(_look + 1, _parts.looks.size());
        else if (action == "random") Randomize();
        else if (action == "auto")
        {
            _autoCycle = !_autoCycle;
            _lastAuto = Now();
        }
        else if (action == "drop") _dropPulse = true;
        else if (action == "save") Save();
        else if (action.rfind("geom_", 0) == 0)
        {
            size_t i = static_cast<size_t>(atoi(action.c_str() + 5) - 1);
            if (i < _parts.geoms.size()) _geomBits ^= 1u << i;
        }
        else if (action.rfind("post_", 0) == 0)
        {
            size_t i = static_cast<size_t>(atoi(action.c_str() + 5) - 1);
            if (i < _parts.posts.size()) _postBits ^= 1u << i;
        }
        Push();
    }
    return true;
}

void MixerLab::BeforeRender()
{
    double now = Now();
    if (_on && _autoCycle && now - _lastAuto > std::max(1.0, _config->getDouble("autoSeconds", 8.0)))
    {
        Randomize();
        Push();
        _lastAuto = now;
    }
    projectm_bc_set_external(6, _dropPulse ? 1.0 : 0.0);

    _fpsFrames++;
    if (now - _fpsSince >= 1.0)
    {
        _fps = _fpsFrames / (now - _fpsSince);
        _fpsFrames = 0;
        _fpsSince = now;
    }
}

void MixerLab::AfterRender()
{
    if (_dropPulse)
    {
        _dropPulse = false;
        Note("Drop!");
    }
}

void MixerLab::PresetSwitched(const std::string& presetPath)
{
    std::string s = presetPath;
    auto slash = s.find_last_of('/');
    s = s.substr(slash == std::string::npos ? 0 : slash + 1);
    if (s.size() > 5 && s.substr(s.size() - 5) == ".milk") s = s.substr(0, s.size() - 5);
    if (s.rfind("Bog Couture - ", 0) == 0) s = s.substr(14);
    _currentPreset = s;
    if (_on)
    {
        LeaveLab(false); // N, P, Backspace, the menu, the mouse wheel... all leave the lab for the playlist
    }
}

bool MixerLab::HudWanted() const
{
    return _hudOn || Now() < _messageUntil;
}

void MixerLab::DrawHud(ImFont* font)
{
    std::vector<std::string> lines;
    if (_hudOn)
    {
        std::istringstream items(_config->getString("hudLines", "preset source motion geoms look posts auto lock audio"));
        std::string item;
        auto& app = Poco::Util::Application::instance();
        while (items >> item)
        {
            if (item == "preset") lines.push_back(_on ? ">MIXER LAB" : "PRESET  " + _currentPreset);
            else if (!_on)
            {
                if (item == "lock") lines.push_back(std::string("LOCK    ") + (projectm_get_preset_locked(_projectM) ? "on" : "off"));
                else if (item == "audio") lines.push_back("AUDIO   " + app.getSubsystem<AudioCapture>().AudioDeviceName());
                else if (item == "fps") lines.push_back("FPS     " + std::to_string(static_cast<int>(std::lround(_fps))));
            }
            else if (item == "source") lines.push_back("SOURCE  < " + Pick(_parts.sources, _source) + " >   (" + KeyName("source_prev") + "/" + KeyName("source_next") + ")");
            else if (item == "motion") lines.push_back("MOTION  < " + Pick(_parts.motions, _motion) + " >   (" + KeyName("motion_prev") + "/" + KeyName("motion_next") + ")");
            else if (item == "geoms") lines.push_back("FOLDS   " + Bits(_parts.geoms, _geomBits) + "  (" + KeyName("geom_1") + "..)");
            else if (item == "look") lines.push_back("LOOK    < " + Pick(_parts.looks, _look) + " >   (" + KeyName("look_prev") + "/" + KeyName("look_next") + ")");
            else if (item == "posts") lines.push_back("POSTS   " + Bits(_parts.posts, _postBits) + "  (" + KeyName("post_1") + "..)");
            else if (item == "auto") lines.push_back(std::string("AUTO    ") + (_autoCycle ? ">on" : "off") + "   (" + KeyName("auto") + ")");
            else if (item == "audio") lines.push_back("AUDIO   " + app.getSubsystem<AudioCapture>().AudioDeviceName());
            else if (item == "fps") lines.push_back("FPS     " + std::to_string(static_cast<int>(std::lround(_fps))));
            else if (item == "keys") lines.push_back("random " + KeyName("random") + "  save " + KeyName("save") + "  drop " + KeyName("drop") + "  lab " + KeyName("lab"));
        }
        for (auto& l : lines)
        {
            auto at = l.find(">on");
            if (at != std::string::npos)
            {
                l.erase(at, 1);
                l = ">" + l;
            }
        }
    }
    if (Now() < _messageUntil)
    {
        lines.push_back(">" + _message);
    }
    if (lines.empty())
    {
        return;
    }

    ImGuiIO& io = ImGui::GetIO();
    if (!font)
    {
        font = ImGui::GetFont();
    }
    float fbScale = io.DisplayFramebufferScale.x > 0 ? io.DisplayFramebufferScale.x : 1.0f;
    float pixelsWide = io.DisplaySize.x * fbScale;
    // Same size as the old player's HUD: 22 px text, doubled on screens over 2000 px wide.
    float size = 22.0f * static_cast<float>(_config->getDouble("hudScale", 1.0)) * (pixelsWide > 2000 ? 2.0f : 1.0f) / fbScale;
    size = std::max(6.0f, size);
    float lineHeight = size * 1.35f, pad = size * 0.7f;
    float opacity = std::min(1.0f, std::max(0.0f, static_cast<float>(_config->getDouble("hudOpacity", 0.8))));

    float maxWidth = 0;
    for (auto& raw : lines)
    {
        const char* text = raw.c_str() + (!raw.empty() && raw[0] == '>' ? 1 : 0);
        maxWidth = std::max(maxWidth, font->CalcTextSizeA(size, FLT_MAX, 0.0f, text).x);
    }
    ImVec2 pos(static_cast<float>(_config->getDouble("hudX", 0.02)) * io.DisplaySize.x,
               static_cast<float>(_config->getDouble("hudY", 0.03)) * io.DisplaySize.y);
    ImVec2 end(pos.x + maxWidth + pad * 2, pos.y + lineHeight * static_cast<float>(lines.size()) + pad * 2);

    auto* drawList = ImGui::GetBackgroundDrawList(); // behind the menu and every window
    drawList->AddRectFilled(pos, end, ImGui::GetColorU32(ImVec4(0.02f, 0.02f, 0.03f, 0.78f * opacity)), pad * 0.6f);
    for (size_t i = 0; i < lines.size(); i++)
    {
        bool highlight = !lines[i].empty() && lines[i][0] == '>';
        const char* text = lines[i].c_str() + (highlight ? 1 : 0);
        ImVec4 colour = highlight ? ImVec4(1.0f, 0.85f, 0.25f, opacity) : ImVec4(0.92f, 0.95f, 0.92f, opacity);
        drawList->AddText(font, size, ImVec2(pos.x + pad, pos.y + pad + lineHeight * static_cast<float>(i) + (lineHeight - size) * 0.5f),
                          ImGui::GetColorU32(colour), text);
    }
}

void MixerLab::DrawMenu()
{
    if (!ImGui::BeginMenu("Mixer"))
    {
        return;
    }
    auto ensureLab = [&]() {
        if (!_on) EnterLab();
    };
    auto partMenu = [&](const char* label, const std::vector<std::string>& parts, int& index) {
        if (ImGui::BeginMenu(label, !parts.empty()))
        {
            for (size_t i = 0; i < parts.size(); i++)
            {
                if (ImGui::MenuItem(parts[i].c_str(), "", _on && static_cast<size_t>(index) == i))
                {
                    ensureLab();
                    index = static_cast<int>(i);
                    Push();
                }
            }
            ImGui::EndMenu();
        }
    };
    auto bitsMenu = [&](const char* label, const std::vector<std::string>& parts, unsigned& bits, const char* keyPrefix) {
        if (ImGui::BeginMenu(label, !parts.empty()))
        {
            for (size_t i = 0; i < parts.size(); i++)
            {
                std::string key = KeyName(keyPrefix + std::to_string(i + 1));
                if (ImGui::MenuItem(parts[i].c_str(), key.c_str(), _on && (bits >> i & 1u)))
                {
                    ensureLab();
                    bits ^= 1u << i;
                    Push();
                }
            }
            ImGui::EndMenu();
        }
    };

    if (ImGui::MenuItem("Mixer Lab", KeyName("lab").c_str(), _on))
    {
        ToggleLab();
    }
    if (ImGui::MenuItem("Show HUD", KeyName("hud").c_str(), _hudOn))
    {
        _hudOn = !_hudOn;
    }
    ImGui::Separator();
    partMenu("Source", _parts.sources, _source);
    partMenu("Motion", _parts.motions, _motion);
    partMenu("Look", _parts.looks, _look);
    bitsMenu("Folds", _parts.geoms, _geomBits, "geom_");
    bitsMenu("Posts", _parts.posts, _postBits, "post_");
    ImGui::Separator();
    if (ImGui::MenuItem("Random Combination", KeyName("random").c_str()))
    {
        ensureLab();
        Randomize();
        Push();
    }
    if (ImGui::MenuItem("Auto-Cycle", KeyName("auto").c_str(), _autoCycle))
    {
        ensureLab();
        _autoCycle = !_autoCycle;
        _lastAuto = Now();
    }
    if (ImGui::MenuItem("Save This Combination", KeyName("save").c_str(), false, _on))
    {
        Save();
    }
    if (ImGui::MenuItem("Fire the Drop", KeyName("drop").c_str(), false, _on))
    {
        _dropPulse = true;
    }
    ImGui::EndMenu();
}

std::vector<std::pair<std::string, std::string>> MixerLab::ShortcutHelp() const
{
    auto k = [&](const char* a) { return KeyName(a); };
    return {
        {"Bog Couture: HUD On/Off", k("hud")},
        {"Bog Couture: Mixer Lab On/Off", k("lab")},
        {"Bog Couture: Toggle Fullscreen", k("fullscreen")},
        {"Bog Couture: Lock Current Preset (not in the lab)", k("lock")},
        {"Bog Couture: Next / Previous Preset (not in the lab)", k("next_preset") + " / " + k("prev_preset")},
        {"Bog Couture: Next Audio Input Device", k("audio_next")},
        {"Mixer Lab: Source Back / On", k("source_prev") + " / " + k("source_next")},
        {"Mixer Lab: Motion Back / On", k("motion_prev") + " / " + k("motion_next")},
        {"Mixer Lab: Look Back / On", k("look_prev") + " / " + k("look_next")},
        {"Mixer Lab: Folds On/Off", k("geom_1") + " - " + k("geom_6")},
        {"Mixer Lab: Posts On/Off", k("post_1") + " - " + k("post_3")},
        {"Mixer Lab: Random Combination", k("random")},
        {"Mixer Lab: Auto-Cycle On/Off", k("auto")},
        {"Mixer Lab: Save This Combination", k("save")},
        {"Mixer Lab: Fire the Drop", k("drop")}};
}
