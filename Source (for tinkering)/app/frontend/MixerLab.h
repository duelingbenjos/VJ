#pragma once
// Bog Couture additions to projectMSDL (the projectM SDL frontend): the Mixer Lab, its panel, toasts and keys, the
// groups and named sets, the texture preload and the app's own settings file. Built by
// "Source (for tinkering)/app/build_app.sh", which copies this file and MixerLab.cpp into the frontend's src folder and
// applies patches/frontend-bc.patch.
//
// The Mixer Lab is a few presets made ahead of time by mixer.py --lab-all (into ~/Library/Caches/Bog Couture/Mixer Lab,
// with lab.json saying which parts each holds). Each holds a run of sources and every treatment; the keys pick parts
// through bcx1..bcx8 (projectm_bc_set_external, our libprojectM patch), so a treatment changes instantly and a source in
// another lab preset costs one preset load.

#include <projectM-4/projectM.h>
#include <projectM-4/playlist.h>

#include <SDL2/SDL.h>

#include <Poco/Logger.h>
#include <Poco/Util/AbstractConfiguration.h>
#include <Poco/Util/Subsystem.h>

#include <array>
#include <chrono>
#include <cstdint>
#include <future>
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

    /// Key releases (hold H to peek at the panel).
    void KeyUp(const SDL_KeyboardEvent& event);

    /// Tells the lab where projectM's window is drawn from (for the control file's mouse commands).
    void PollControl();

    /// Every frame, just before projectM renders: auto-cycle, the drop pulse, loading the lab preset a pick needs.
    void BeforeRender();

    /// Every frame, just after projectM renders.
    void AfterRender();

    /// The playlist switched to a preset (any way: keys, menu, timer). Leaves the lab if it was on.
    void PresetSwitched(const std::string& presetPath);

    /// True if the panel, the compact HUD or a toast needs drawing this frame.
    bool HudWanted() const;

    /// Draws the panel or compact HUD and the toasts (inside the frontend's Dear ImGui frame).
    void DrawHud(ImFont* font);

    /// The "Mixer" menu in the Esc menu bar.
    void DrawMenu();

    /// The key card (Help > Quick Help, first tab).
    void DrawKeyCard();

    /// Our rows for the Quick Help window's shortcut table.
    std::vector<std::pair<std::string, std::string>> ShortcutHelp() const;

    bool LabOn() const { return _on; }

    /// The slots, in the panel's order (and the order the comp shader applies them: folds, look, palette, posts).
    enum Slot
    {
        kSource = 0,
        kMotion,
        kGeom,
        kLook,
        kPalette,
        kPost,
        kSlots
    };

private:
    struct Part
    {
        std::string name, label, about, origin, family;
        std::vector<std::pair<int, int>> requires; //!< (slot, index) this part needs on with it
        std::vector<std::array<float, 3>> stops;   //!< a palette's colours, dark to bright (for the panel's swatch)
        bool steps{false};                         //!< a palette in hard bands
    };
    struct Lab
    {
        std::string file;
        std::vector<char> has[kSlots];
    };
    struct Spec
    {
        bool given{false};
        bool any{false};
        std::string raw;
        std::vector<char> allowed, always;
    };
    struct Group
    {
        std::string name, text;
        int line{0};
        Spec slots[kSlots];
    };
    struct NamedSet
    {
        std::string name, text;
        int line{0};
        std::vector<std::string> groups;
        bool hasAuto{false};
        double autoSeconds{0};
    };
    struct Combo
    {
        int sel[kSlots]{};      //!< source, motion, look, palette: the index
        uint64_t on[kSlots]{};  //!< geoms, posts: bit k = the k-th part (up to 48)
        bool operator==(const Combo& o) const;
    };
    struct KeySpec
    {
        SDL_Keycode sym{SDLK_UNKNOWN};
        bool shift{false};
    };
    /// A group being made or edited in the panel.
    struct Edit
    {
        bool active{false};
        int group{-1};          //!< -1: a new group
        int set{-1};            //!< >= 0: renaming that named set instead
        char name[128]{};
        int mode[kSlots]{};     //!< 0 left out, 1 any (*), 2 the ticked ones
        bool touched[kSlots]{};
        std::vector<int> tick[kSlots]; //!< 0 off, 1 listed (folds/posts: may be on), 2 always on (+)
    };

    // mixer.py and the files
    bool LabStale() const;
    bool LoadManifest();
    void RebuildLab(bool wait);
    bool EnsureParts();
    void StartGroupsReload();
    void ApplyGroupsJson(const std::string& json);
    void CheckFiles();
    bool RewriteLine(const std::string& file, int line, const std::string& oldText, const std::string& newText);
    bool AppendLine(const std::string& file, const std::string& text);

    // the lab
    void Push() const;
    void EnterLab();
    void LeaveLab(bool playNext);
    void ToggleLab();
    int LabFor(const Combo& c) const;
    bool LabHas(int lab, const Combo& c) const;
    void FitToLab(int slot, int index);
    void LoadLab(int lab, bool smooth);

    // picking
    Combo PickOnce(const std::vector<int>& active, int& from);
    void Pick(bool forAuto);
    void RequiresFix(Combo& c, int slot, int index, bool turnedOn) const;
    std::vector<char> Allowed(int slot) const;
    std::vector<int> ActiveGroups() const;
    void Step(int slot, int dir, bool jump);
    void SetPart(int slot, int index);
    void TogglePart(int slot, int index);
    void MoveCursor(int dir);
    double AutoPeriod() const;
    int NamedSetNow() const;

    // groups and sets
    void ToggleGroup(int g);
    void SoloGroup(int dir);
    void ClearSet();
    void RecallSet(int dir);
    void SaveSetAsNamed();
    void SaveComboAsGroup();
    void AddPartToGroup();
    void BeginEdit(int group);
    void BeginRenameSet(int set);
    void SaveEdit();
    std::string SetText() const;
    std::string GroupTag(int g) const;

    // keys, toasts, the panel
    bool KeyIs(const SDL_Keysym& key, const std::string& action, bool exactShift) const;
    std::string KeyName(const std::string& action) const;
    std::string KeyNames(const std::string& action) const;
    std::string FindAction(const SDL_Keysym& key, const std::vector<std::string>& actions) const;
    void LoadKeys();
    void DoAction(const std::string& action, bool shift);
    void Toast(const std::string& label, const std::string& value, bool force = false);
    void Note(const std::string& message);
    bool ToastsOn();
    std::string Combo2Text() const;
    std::string Label(int slot, int index) const;
    double Now() const;
    bool PanelShown() const;
    void DrawPanel(ImFont* font, float size, float opacity);
    void DrawCompact(ImFont* font, float size, float opacity);
    void DrawToast(ImFont* font, float hudSize);
    void DrawColumn(int slot, float width, float height, int subColumns, float rowHeight);
    void DrawGroupsColumn(float width, float height, float rowHeight);
    void DrawSwatch(int index, float x, float y, float w, float h) const;
    void WarmUp();
    void PartTooltip(int slot, int index) const;

    Poco::AutoPtr<Poco::Util::AbstractConfiguration> _config; //!< View of "bogCouture" in the effective configuration.
    projectm_handle _projectM{nullptr};
    projectm_playlist_handle _playlist{nullptr};

    std::map<std::string, std::vector<KeySpec>> _keys; //!< action -> its keys (keys.txt)
    std::map<std::string, std::string> _keyText;       //!< action -> the keys as written in keys.txt
    std::string _python;
    std::string _mixer;
    std::string _labDir;
    std::string _groupsFile;
    std::string _setsFile;

    std::vector<Part> _parts[kSlots];
    std::vector<Lab> _labs;
    int _loadedLab{-1};
    int _framesToTime{0};
    std::chrono::steady_clock::time_point _renderStart;
    std::string _loadedFile, _loadedStamp;
    bool _ready{false};
    std::future<std::pair<int, std::string>> _labJob;
    std::future<std::pair<int, std::string>> _groupsJob;
    bool _groupsReloadAgain{false};
    std::string _groupsStamp;
    std::string _manifestStamp;                                  //!< lab.json's mtime when it was read ("" = none)
    std::vector<std::pair<std::string, std::string>> _inputs;    //!< what the lab was made from: path, mtime
    std::string _partsDir;
    std::vector<std::string> _partsFiles;
    double _lastFileCheck{0};

    std::vector<Group> _groups;
    std::vector<char> _groupOn;
    std::vector<NamedSet> _sets;
    std::vector<std::string> _groupProblems;
    std::string _fromGroup;   //!< the group the current combination was picked from ("" after a change by hand)
    int _shownGroup{-1};      //!< the group whose parts the panel highlights
    int _targetGroup{-1};     //!< the group Shift+G adds to
    int _recalledSet{-1};     //!< the named set last recalled (V / B)

    bool _on{false};
    bool _hudOn{false};
    bool _peeking{false};
    double _hudDownAt{0};
    bool _autoCycle{false};
    bool _dropPulse{false};
    Combo _c;
    int _cursor{0};           //!< the switch cursor (E / D): geoms first, then posts
    int _lastSlot{-1};        //!< the part last changed by hand (Shift+G adds it to a group)
    int _lastIndex{-1};
    double _lastAuto{0};
    bool _scrollTo[kSlots]{};

    std::string _currentPreset{"-"};
    std::string _toastLabel, _toastValue;
    double _toastAt{-100};
    bool _toastsOn{true};
    int _toastsCfgSeen{-1};

    Edit _edit;
    float _lastMouseX{-1}, _lastMouseY{-1};
    double _lastMouseMove{-100};
    bool _panelHovered{false};
    double _drawnUntil{0};

    std::string _controlFile;   //!< BOG_CONTROL: a file of test commands (key, keyup, action, mouse, click)
    std::streamoff _controlPos{0};
    double _lastControl{0};
    int _releaseMouse{0};

    double _fps{0};
    double _fpsSince{0};
    int _fpsFrames{0};

    std::mt19937 _rng;
    Uint64 _startTicks{0};

    Poco::Logger& _logger{Poco::Logger::get("MixerLab")};
};
