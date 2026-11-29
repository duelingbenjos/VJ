#pragma once
// Bog Couture additions to projectMSDL (the projectM SDL frontend): the Mixer Lab, its panel, toasts and keys, the
// groups and named sets, the texture preload and the app's own settings file. Built by
// "Source (for tinkering)/app/build_app.sh", which copies this file and MixerLab.cpp into the frontend's src folder and
// applies patches/frontend-bc.patch.
//
// The Mixer Lab is a few presets made ahead of time by mixer.py --lab-all (into ~/Library/Caches/Bog Couture/Mixer Lab,
// with lab.json saying which parts each holds). Each holds a run of sources, a bank of backs and every treatment; the
// keys pick parts through bcx1..bcx16 (projectm_bc_set_external, our libprojectM patch), so a treatment changes
// instantly and a source or back in another lab preset costs one preset load.
//
// Playlists (mixer_playlists.txt, read through mixer.py --playlists-json): named sets, groups and pack presets played
// one after another, each moving on after a time, after a number of drops, or only by the keys. Drops are counted
// from q24 (the drop count of the shared FRAME engine in build_presets.py), read after every frame through
// projectm_bc_get_q (our libprojectM patch); auto-cycle can pick on the drop the same way.
//
// Mood and chapters (MoodDetector.cpp): the mood of the last 40 s of music (dark, bright, sparse, chaotic, driving), DJ
// changeovers and breakdowns, read once a frame; the chapter director turns them into chapters (sets or groups tagged
// mood= in mixer_groups.txt / mixer_sets.txt), with brakes. "Mood Drives Chapters" (moodDrives) is off by default: then
// it only shows its read in the HUD and writes it to the mood log ("Bog Couture mood.log" next to the app's log).
// Every random pick has a memory for the night: a source does not come back for noRepeatMinutes (freshness-weighted,
// so favourites return, spaced out), and a whole combination is never shown twice in a session.

#include "BeatTracker.h"
#include "MoodDetector.h"

#include <projectM-4/projectM.h>
#include <projectM-4/playlist.h>

#include <SDL2/SDL.h>

#include <Poco/JSON/Object.h>
#include <Poco/Logger.h>
#include <Poco/Util/AbstractConfiguration.h>
#include <Poco/Util/Subsystem.h>

#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <future>
#include <map>
#include <set>
#include <random>
#include <string>
#include <utility>
#include <vector>

extern "C" void projectm_bc_set_external(int index, double value);    // our libprojectM patch (bcx1..bcx16)
extern "C" void projectm_bc_preload_textures(projectm_handle instance); // our libprojectM patch: load every texture now
extern "C" double projectm_bc_get_q(projectm_handle instance, int n);   // our libprojectM patch: q1..q32 after the last frame
extern "C" void projectm_bc_set_output_fbo(projectm_handle instance, unsigned int framebuffer); // our libprojectM patch: where the finished frame goes (0 = the window)
extern "C" void projectm_bc_set_tempo(int index, double value);       // our libprojectM patch: the beat clock (bt_bpm ... bt_phrasepulse)

struct ImFont;
struct ImDrawList;

namespace BogCouture {

/// The folder holding the app's settings: ~/Library/Application Support/Bog Couture/, or BOG_SETTINGS_DIR
std::string SupportDir();

/// True when BOG_SETTINGS_DIR=<folder> is set (the test rig): the settings, keys.txt, UI.ini, the log and the Mixer
/// Lab's presets all live in that folder instead, so test runs never touch the real ones.
bool SettingsDirOverridden();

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
    /// Then the BACK layer (mixer_parts/backdrop.py): what is behind (0 = none), how the two layers are put together,
    /// when they trade places, and how the palette colours the back. All four pick one.
    enum Slot
    {
        kSource = 0,
        kMotion,
        kGeom,
        kLook,
        kPalette,
        kPost,
        kBack,
        kBackStyle,
        kBackSwap,
        kBackPal,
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
        std::vector<int> moods; //!< mood=dark,driving (BogCouture::Mood)
    };
    /// One line of mixer_encounters.txt: who (the source) + where (the back) + how, as a group's slots, with a weight.
    struct Encounter
    {
        Group g;               //!< name, text, line, slots (source, back, back style, swap, colour, and any others), moods
        double weight{1.0};
    };
    /// A cast member somewhere tonight (for callbacks: they come back in a place they have not been).
    struct Visit
    {
        std::string place, encounter;
        double at{0};
    };
    struct NamedSet
    {
        std::string name, text;
        int line{0};
        std::vector<std::string> groups;
        bool hasAuto{false};
        double autoSeconds{0};
        int autoDrops{0};       //!< auto=drop: 1, auto=2drops: 2 (0: seconds, or off)
        int autoBars{0};        //!< auto=8bars: 8, auto=phrase: 16 (0: not by bars)
        std::vector<int> moods; //!< its own mood= or, without one, its groups' moods
    };
    /// One entry of a playlist (mixer.py --playlists-json).
    struct PlEntry
    {
        int line{0};
        std::string text, body, what, kind, label, set, ruleText, problem; //!< kind: set, groups, preset or unknown
        std::vector<std::string> groups, presets, presetNames;
        double seconds{0};      //!< moves on after this long (0: not by time)
        int drops{0};           //!< moves on after this many drops (0: not by drops)
        int bars{0};            //!< moves on after this many bars, on the phrase grid (0: not by bars; 16 = a phrase)
        bool onPhrase{false};   //!< a time rule waits for the next bar 1 ("2 min on the phrase")
        bool ownRule{false};    //!< the rule is on the entry's line (else the playlist's)
        int ruleCol{-1};        //!< where the rule starts on the line
        bool hasAuto{false};    //!< the auto-cycle it brings (its own auto= or its named set's)
        double autoSeconds{0};
        int autoDrops{0};
        int autoBars{0};
    };
    struct Playlist
    {
        std::string name, text, ruleText, thenKind, thenName, indent;
        int line{0}, endLine{0};
        std::vector<PlEntry> entries;
    };
    struct LineOp
    {
        int line{0};            //!< 1-based; for an insert, the line it goes after (0: at the top, past the end: at the end)
        std::string oldText;    //!< what the line must still say (checked first: the file may have changed)
        int op{0};              //!< 0 replace, 1 delete, 2 insert after
        std::string newText;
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
    void StartPlaylistsReload();
    void ApplyPlaylistsJson(const std::string& json);
    std::string PlaylistsStamp() const;
    bool EditFile(const std::string& file, std::vector<LineOp> ops);
    void CheckFiles();
    bool RewriteLine(const std::string& file, int line, const std::string& oldText, const std::string& newText);
    bool AppendLine(const std::string& file, const std::string& text);

    // the lab
    void Push() const;
    int BackAmount() const; //!< bcx16: how much of the back (0-7), the intensity ramp's level when backRamp is on
    void EnterLab();
    void LeaveLab(bool backToPreset);
    void ToggleLab();
    int LabFor(const Combo& c) const;
    bool LabHas(int lab, const Combo& c) const;
    void FitToLab(int slot, int index);
    void LoadLab(int lab, bool smooth);

    // picking
    Combo PickOnce(const std::vector<int>& active, int& from, double intensity = 1.0);
    void DrawSlot(Combo& c, int s, const std::vector<char>& allowed, const std::vector<char>& always, bool grouped, double intensity);
    void Pick(bool forAuto, bool quiet = false, bool bridge = false);
    void RequiresFix(Combo& c, int slot, int index, bool turnedOn) const;
    std::vector<char> Allowed(int slot) const;
    std::vector<int> ActiveGroups() const;
    void Step(int slot, int dir, bool jump);
    void SetPart(int slot, int index);
    void TogglePart(int slot, int index);
    void MoveCursor(int dir);
    double AutoPeriod() const;
    std::string AutoText() const;
    void CycleAutoMode();
    int NamedSetNow() const;

    // cast and encounters (mixer_encounters.txt)
    bool EncountersOn() const;
    bool PickEncounter(int mode, bool forAuto, bool quiet); //!< mode 0: the director's share, 1: the key, 2: a callback (due, or the key)
    void EndEncounter(bool restoreBack);
    std::vector<int> ContextMoods() const;
    std::string EncounterText() const;
    void EncounterAction(const std::string& action);
    void LoadSpecs(Poco::JSON::Object::Ptr slots, Group& g) const;

    // the night's memory (no repeats) and the intensity ramp
    std::string ComboKey(const Combo& c) const;
    double Freshness(const std::string& key, double cooldown) const;
    void Remember();
    void ClearMemory();
    double Intensity() const;
    void NewChapterRamp();
    void MoreLess(int dir);

    // mood and chapters
    void ReadMood();
    void MoodAction(const std::string& action);
    void ApplyChapter(int mood, const std::string& why, bool byHand);
    void ApplyCalm(bool on);
    void MoodLog(const std::string& line);
    std::string MoodText(bool full) const;
    void OpenMoodLog();
    void MoodDrivesChanged(bool on, bool atStart, const std::string& from);
    std::string ChapterShortName() const;
    bool SavedMoodDrives() const;
    bool SaveMoodDrives(bool on);
    bool SaveSetting(const std::string& key, const std::string& value); //!< one line of the settings file (bogCouture.<key>)

    // random rows: which rows a random pick (R, auto-cycle, playlists, chapters, encounters) changes; the rest are locked
    void SetRow(int slot, bool rolls, bool toast);
    void AllRowsOn();
    std::string LockedText() const; //!< "SOURCE, PALETTE" ("" when every row rolls)

    // drops and playlists
    void ReadDrops();
    void ReadTempo();
    void TempoAction(const std::string& action);
    std::string TempoText() const;
    float DrawBeatDots(ImDrawList* dl, float x, float y, float size, float alpha) const;
    void PlaylistAction(const std::string& action);
    bool PlaylistsReady() const;
    void PlStart(int index, int dir, const std::string& why);
    bool PlPlay(const PlEntry& e, int index, const std::string& why);
    void PlAdvance(int dir, const std::string& why);
    void PlStop(const std::string& why);
    bool PlTick();
    void PlPick(int dir);
    void PlPickIndex(int list);
    void PlAddCurrent();
    void PlRemove();
    void PlMove(int dir);
    void PlCycleRule();
    int PlSel() const;
    std::string PlLeft() const;
    std::string PlTag(int index) const;
    bool PlCurrentIs(int index) const;

    // groups and sets
    void ToggleGroup(int g);
    void SoloGroup(int dir);
    void ClearSet();
    void RecallSet(int dir);
    std::string SaveSetAsNamed();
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
    double ToastLife() const;
    std::string Combo2Text() const;
    std::string Label(int slot, int index) const;
    double Now() const;
    bool PanelShown() const;
    void DrawPanel(ImFont* font, float size, float opacity);
    void DrawCompact(ImFont* font, float size, float opacity);
    void DrawToast(ImFont* font, float hudSize);
    void DrawColumn(int slot, float width, float height, int subColumns, float rowHeight);
    void DrawGroupsColumn(float width, float height, float rowHeight);
    void DrawPlaylistColumn(float width, float height, float rowHeight);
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
    std::string _playlistsFile;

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

    // cast and encounters: the encounter on screen, where each cast member has been, the callbacks waiting
    std::vector<Encounter> _encounters;
    std::string _encountersFile;
    bool _encOn{false};          //!< the combination on screen is an encounter (the HUD names it)
    bool _encCallback{false};    //!< ... and a callback
    std::string _encName;
    int _encSaved[4]{};          //!< the back slots before the encounter (put back by the next pick that is not one)
    bool _encRestore{false};
    std::map<std::string, std::vector<Visit>> _castVisits; //!< source name -> where it has been tonight
    std::vector<std::pair<std::string, double>> _callbacks; //!< cast member (source name), when it is due back
    long _picksSeen{0}, _encountersSeen{0}, _callbacksSeen{0};
    int _encCfgSeen{-1};

    std::vector<Group> _groups;
    std::vector<char> _groupOn;
    std::vector<NamedSet> _sets;
    std::vector<std::string> _groupProblems;
    std::string _fromGroup;   //!< the group the current combination was picked from ("" after a change by hand)
    int _shownGroup{-1};      //!< the group whose parts the panel highlights
    int _targetGroup{-1};     //!< the group Shift+G adds to
    int _recalledSet{-1};     //!< the named set last recalled (V / B)
    bool _groupsLoaded{false};

    // playlists
    std::future<std::pair<int, std::string>> _plJob;
    bool _plReloadAgain{false};
    std::string _plStamp;        //!< what the files were when last read ("" = never)
    bool _plLoaded{false};
    std::vector<Playlist> _playlists;
    std::vector<std::string> _plProblems;
    int _plList{0};              //!< the playlist picked (Shift , / Shift .)
    int _plIndex{0};             //!< the entry playing (or, before the first, the one / starts with)
    bool _plOn{false};
    bool _plStarted{false};      //!< an entry of this playlist has been played
    bool _plGap{false};          //!< the entry playing was taken out: _plIndex is the one that came after it
    bool _plAnnounce{false};     //!< the next entry's toast also names the playlist
    PlEntry _plCur;              //!< the entry playing (a copy, so it survives the file changing)
    double _plStartAt{0};
    long _plDropsAt{0};
    bool _plLockedByUs{false};   //!< a pack-preset entry locked the preset
    bool _plSwitching{false};    //!< we are changing the preset (PresetSwitched is ours)
    int _plSel{-1};              //!< the entry the edit keys act on (-1: the one playing)
    std::string _plPending;      //!< a playlist key pressed before the files were read: done when they are
    int _plDepth{0};             //!< playlists chained by "then" while skipping (stops a loop of empty ones)

    // drops (q24 of the shared engine) and auto-cycle on them
    double _lastQ24{0};
    long _drops{0};
    bool _dropNow{false};
    int _autoDrops{0};           //!< auto-cycle: 0 every few seconds, N every N drops
    int _autoDropCount{0};
    int _autoDropsCfgSeen{-1};

    // the beat clock (BeatTracker, fed by the audio callback): read once a frame, handed to every preset
    BogCouture::TempoState _tempo;
    long _barStarts{0};          //!< bars started since the app started (for the playlist's bar rules)
    long _plBarsAt{0};           //!< _barStarts when the entry playing started
    long _plUnitsSeen{0};        //!< bar-rule boundaries passed since the entry started
    bool _plWaitPhrase{false};   //!< its time is up: moving on at the next bar 1
    int _autoBars{0};            //!< auto-cycle every N bars (0: not by bars)
    int _autoBarsCfgSeen{-1};
    double _tempoLowSeen{-1};
    double _tempoOffsetSeen{-1e9};
    double _debugQAt{0};
    double _accentCheck{0}, _accentQ10{0}; //!< the log line about the bar-1 accent, 0.2 s after bar 1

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
    std::string _currentPresetPath;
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

    // the night's memory: when each source / group / set / preset was last on screen (Now()), every combination shown
    std::map<std::string, double> _seenAt;
    std::set<std::string> _combosSeen;
    std::string _seenSource, _seenGroup;  //!< what is on screen now (its time is kept fresh while it stays)
    double _memorySince{0};

    // the intensity ramp: lighter at the start of a chapter, more folds and posts as it goes on
    double _chapterStart{0};     //!< when the set (the chapter) last changed
    double _intensityOffset{0};  //!< the more / less keys

    // mood and chapters
    BogCouture::MoodRead _mood;
    BogCouture::ChapterDirector _director;
    bool _chapterNext{false};    //!< the next-chapter key: tell the director on the next frame
    bool _frozen{false};         //!< the hold key: no auto-cycle, chapter or playlist change touches the look
    double _holdDownAt{-100};
    bool _holdHeld{false};
    int _missedChapter{-1};      //!< a chapter that came while the look was held: played when it is let go
    bool _calm{false};           //!< a breakdown's calm look is on (moodDrives)
    std::string _chapterName;    //!< the set or group the chapter is playing
    int _chapterMood{-1};
    bool _chapterApplied{false}; //!< the director's chapter is the one on screen (not log only, the playlist, outside the lab)
    double _chapterAppliedAt{0}; //!< when it was put on screen (the HUD's chapter clock)
    bool _drivesInit{false};     //!< moodDrives read once (at start)
    bool _drivesSeen{false};     //!< moodDrives as last seen: a change to on asks for a chapter at once
    bool _wantChapter{false};    //!< moodDrives is on and no chapter is on screen: one as soon as nothing blocks it
    bool _chapterToast{false};   //!< the next chapter put on screen gets a toast (the first after moodDrives came on)
    bool _catchUp{false};        //!< the director's next switch is the one _wantChapter asked for
    double _moodWindowSeen{-1};
    std::ofstream _moodLog;
    std::string _moodLogPath;
    double _moodLogAt{0};
    int _logChangeovers{0};

    // random rows (bogCouture.randomLocked): true = a random pick re-rolls the row, false = locked (it keeps its part)
    bool _rollRow[kSlots]{};
    int _rowCursor{0};           //!< the row the random-row keys act on (Y moves it, Shift+Y flips it)

    std::mt19937 _rng;
    Uint64 _startTicks{0};

    Poco::Logger& _logger{Poco::Logger::get("MixerLab")};
};
