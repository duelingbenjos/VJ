#pragma once
// Bog Couture additions to projectMSDL (the projectM SDL frontend): the Mixer Lab, its HUD and hotkeys, the texture
// preload and the app's own settings file. Built by "Source (for tinkering)/app/build_app.sh", which copies this file
// and MixerLab.cpp into the frontend's src folder and applies patches/frontend-bc.patch.
//
// The Mixer Lab is one preset (python3 mixer.py --lab) holding every part in mixer.py. The keys pick which parts are
// on through bcx1..bcx8 (projectm_bc_set_external, our libprojectM patch), so nothing reloads.

#include <projectM-4/projectM.h>
#include <projectM-4/playlist.h>

#include <SDL2/SDL.h>

#include <Poco/Logger.h>
#include <Poco/Util/AbstractConfiguration.h>
#include <Poco/Util/Subsystem.h>

#include <map>
#include <random>
#include <string>
#include <utility>
#include <vector>

extern "C" void projectm_bc_set_external(int index, double value);    // our libprojectM patch (bcx1..bcx8)
extern "C" void projectm_bc_preload_textures(projectm_handle instance); // our libprojectM patch: load every texture now

struct ImFont;

namespace BogCouture {

/// The folder holding the app's settings: ~/Library/Application Support/Bog Couture/
std::string SupportDir();

/// The pack this app was built from (compiled in by build_app.sh).
std::string PackRoot();

/// "PACK/..." -> the pack root, "~/..." -> the home folder.
std::string ExpandPath(const std::string& path);

/// Writes the user settings file on first run, from the old player's settings.txt if there is one.
void SeedUserConfiguration(const std::string& propertiesFile);

} // namespace BogCouture

class MixerLab : public Poco::Util::Subsystem
{
public:
    const char* name() const override;

    void initialize(Poco::Util::Application& app) override;

    void uninitialize() override;

    /// Called once the first preset is shown: turns the lab on if bogCouture.labOnStart is set.
    void Start();

    /**
     * @brief Our keys. Called for every key press the frontend gets (never while Dear ImGui has the keyboard).
     * @return true if the key is one of ours, in which case the frontend's own handler is skipped.
     */
    bool KeyDown(const SDL_KeyboardEvent& event);

    /// Every frame, just before projectM renders: auto-cycle and the drop pulse.
    void BeforeRender();

    /// Every frame, just after projectM renders.
    void AfterRender();

    /// The playlist switched to a preset (any way: keys, menu, timer). Leaves the lab if it was on.
    void PresetSwitched(const std::string& presetPath);

    /// True if the HUD or a short message needs drawing this frame.
    bool HudWanted() const;

    /// Draws the HUD (inside the frontend's Dear ImGui frame, behind every window).
    void DrawHud(ImFont* font);

    /// The "Mixer" menu in the Esc menu bar.
    void DrawMenu();

    /// Our rows for the Quick Help window's shortcut table.
    std::vector<std::pair<std::string, std::string>> ShortcutHelp() const;

    bool LabOn() const { return _on; }

private:
    struct Parts
    {
        std::vector<std::string> sources, motions, geoms, looks, posts;
    };

    bool Load();
    void Push() const;
    void EnterLab();
    void LeaveLab(bool playNext);
    void ToggleLab();
    void Randomize();
    void Save();
    void Note(const std::string& message);
    bool KeyIs(const SDL_Keysym& key, const std::string& action) const;
    std::string KeyName(const std::string& action) const;
    std::string Combo() const;
    double Now() const;

    Poco::AutoPtr<Poco::Util::AbstractConfiguration> _config; //!< View of "bogCouture" in the effective configuration.
    projectm_handle _projectM{nullptr};
    projectm_playlist_handle _playlist{nullptr};

    std::map<std::string, std::string> _keys; //!< action -> key name (keys.txt)
    std::string _python;
    std::string _mixer;

    Parts _parts;
    std::string _labText;
    bool _ready{false};

    bool _on{false};
    bool _hudOn{false};
    bool _autoCycle{false};
    bool _dropPulse{false};
    int _source{0};
    int _motion{0};
    int _look{0};
    unsigned _geomBits{0};
    unsigned _postBits{0};
    double _lastAuto{0};

    std::string _currentPreset{"-"};
    std::string _message;
    double _messageUntil{0};

    double _fps{0};
    double _fpsSince{0};
    int _fpsFrames{0};

    std::mt19937 _rng;
    Uint64 _startTicks{0};

    Poco::Logger& _logger{Poco::Logger::get("MixerLab")};
};
