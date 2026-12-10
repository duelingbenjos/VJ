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
#include "RemoteServer.h"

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
#include <functional>
#include <future>
#include <map>
#include <memory>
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
extern "C" void projectm_bc_set_react(int index, double gain);        // our libprojectM patch: reactivity 0..1 (kick, snare, hats, bass)
extern "C" double projectm_bc_get_react(int index);

struct ImFont;
struct ImDrawList;

namespace BogCouture {

/// The folder holding the app's settings: ~/Library/Application Support/Bog Couture/ on the Mac, ~/.config/bog-couture/
/// on Linux, or BOG_SETTINGS_DIR
std::string SupportDir();

/// Where the Mixer Lab's presets are made when bogCouture.labDir is not set: ~/Library/Caches/Bog Couture/Mixer Lab on
/// the Mac, ~/.cache/bog-couture/Mixer Lab on Linux
std::string DefaultLabDir();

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
        double cost{0.0};                          //!< GPU ms a frame it adds (mixer_costs.py, measured with perf.sh)
        double foldMult{0.0};                      //!< a look: each fold costs (1 + this) times under it (mixer_costs.py)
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
    /// How a look moves while it plays (rhythm=, pace=, size=, movers=, accent=, energy= on its line; mixer_looks.py)
    struct Rhythm
    {
        bool on{false};
        std::string preset;     //!< slowburn, pulse, punchy, hold, custom ("" = none named)
        int pace{2};            //!< index in RHYTHM_PACES: 0 none, 1 beat, 2 bar, 3 2bars, 4 4bars, 5 8bars, 6 phrase
        int size{1};            //!< rows a step changes (4 = all)
        bool movers[kSlots]{};  //!< the rows it may change (none ticked = every row)
        std::string drop;       //!< on the drop: "" nothing, all, 1, 2, 3, swap (a new back), or a row (palette...)
        bool bar1Fold{false};   //!< bar 1 of the phrase: one fold flips
        bool lastStutter{false};//!< the phrase's last bar: a fold stutters on (beat 3) and off again on bar 1
        bool energy{true};      //!< follows the music's energy
        std::map<std::string, std::string> raw; //!< the fields as written on the line
    };
    struct Group
    {
        std::string name, text;
        int line{0};
        Spec slots[kSlots];
        std::vector<int> moods; //!< mood=dark,driving (BogCouture::Mood)
        Rhythm rhythm;
        std::vector<std::string> nearNames, nearBlock; //!< near=A,B,!C (the walk between looks)
        std::string search;     //!< lower case: name, line and part labels (the browser's filter)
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

    /// The look editor and browser (Shift+H): one look's parts as ticks, with a live preview of its pool.
    struct LookSnap
    {
        std::vector<char> tick[kSlots];
        bool given[kSlots]{};
        bool touched[kSlots]{};
        bool mood[5]{};
        Rhythm rh;
    };
    struct LookEd
    {
        bool open{false};
        std::string editing;        //!< the look being edited ("" = a new one)
        std::string origText;       //!< its line as read (checked before rewriting)
        int origLine{0};
        char name[128]{};
        LookSnap cur;
        std::vector<LookSnap> undo;
        char nearText[512]{};
        bool pin{false};
        bool dirty{false};
        int col{0}, row{0};         //!< the keyboard cursor (a column of GROUP_LINE_ORDER, a row in it)
        int focus{0};               //!< 0 the editor's columns, 1 the browser
        std::string sel;            //!< the look picked in the browser
        std::set<std::string> marked; //!< looks marked for MERGE
        char filter[96]{};
        int confirm{0};             //!< 1 delete the picked look?  2 close without saving?
        bool renaming{false}, merging{false};
        char renameBuf[128]{}, mergeBuf[128]{};
        bool focusFilter{false}, focusName{false}, focusRename{false}, focusMerge{false};
        Combo before;               //!< what was on screen when it opened (put back by Cancel, unless a look was played)
        std::vector<char> groupOnBefore;
        std::string fromBefore;
        bool played{false};
        bool scrollToSel{false};
        bool scrollCursor{false};   //!< the keyboard cursor moved: its row scrolls into view
        int previewSteps{0};
        std::string pending;        //!< a look clicked while there were unsaved changes (the question asks first)
    };
    struct Thumb
    {
        unsigned int tex{0};
        int w{0}, h{0};
        std::string stamp;          //!< the file's mtime when loaded ("" = not there)
        double checked{-100};
    };
    struct LookStats
    {
        double lastStart{-1}, lastEnd{-1}, playSeconds{0};
        int loves{0}, visits{0};
    };
    struct Ban
    {
        int slotA{0}, a{0}, slotB{0}, b{0};
        std::string text;
    };
    /// Smart auto-cycle: what a part or a pair of parts has scored on screen (mixer_scores.txt)
    struct ScoreStat
    {
        double n{0}, sum{0};        //!< sightings (their weights, 20 at most), and the scores added up
    };
    /// Smart auto-cycle's state (MixerLab.cpp, SMART AUTO-CYCLE)
    struct Smart
    {
        // the read-back: small framebuffers (64 x 36 and its doublings up to 1024 x 576) and two pixel buffers, read a
        // tick late (or later: never before the GPU is done with it)
        unsigned int fbo[5]{}, rb[5]{}, pbo[2]{};
        void* fence[2]{};           //!< each pixel buffer's GLsync: taken out only once the GPU has finished it
        int pboNext{0};
        int ticks{0}, waits{0};     //!< read-backs and waits for the GPU since the last BOG_SCORE_LOG line
        double tickMsSum{0}, tickMsMax{0};
        bool pboFull[2]{}, pboOk[2]{};
        double pboAt[2]{};
        int pboSeg[2]{};
        double nextAt{0};
        std::vector<std::vector<unsigned char>> ring; //!< the last 34 pictures (luma, 1.65 s), newest last
        std::vector<double> ringAt;
        std::vector<int> ringSeg;
        // what is on screen: the record (since its source, look or back changed), the segment (since any row did)
        bool have{false};
        Combo combo;
        int seg{0};
        double changedAt{-100}, lastSampleAt{-100}, startAt{0};
        long startBars{0};
        int stayBars{4};
        // the score now: its parts smoothed, then light, life and the lower of the two
        double lit{0}, top{0}, con{0}, fill{0}, mov{0}, fast{0}, peak{0};
        double scoredT{0}, movT{0}, fastT{0};
        double light{0}, life{0}, score{0};
        bool valid{false};
        double recT{0}, recScore{0}, recLight{0}, recLife{0}, recDark{0}, recBoring{0};
        double segT{0}, segLit{0}, segTop{0}, segCon{0}, segFill{0}, segMov{0}, segMovT{0}, segFast{0}, segFastT{0};
        // skips, the undo, why the picture last changed
        bool noSkip{false};
        int skipRun{0};
        bool undoHave{false};
        Combo undoBefore, undoAfter;
        double undoScore{0};
        std::string why;            //!< set by whatever is about to change the picture by itself (read on the next frame)
        double autoAt{-100};        //!< when the picture last changed by itself (a quick R after it counts against it)
        double movedAt{-100};       //!< when smart auto-cycle itself last picked anew (a skip, moving on)
        bool picking{false};        //!< SmartMove's Pick: candidates in the loaded lab preset are preferred
        // the read-back itself failed (a framebuffer not complete, or exactly black for 20 s while the music played):
        // smart auto-cycle is off for the session, and says so
        bool readOff{false};
        std::string readOffWhy;
        double blackSince{-1};
        // the parts' and pairs' scores
        std::map<std::string, ScoreStat> stats, seed;
        std::map<std::string, double> goodCombos; //!< combinations that scored well or were kept: when last on screen
        bool loaded{false}, dirty{false};
        std::string file;
        double savedAt{0}, logAt{0};
        long frame{0}, tickFrame{-10}; //!< BeforeRender's frame count, and the frame SmartTick last ran in
    };

    // looks: the editor, the browser, thumbnails, rhythm, the walk, previous / love / never (MixerLab.cpp, LOOKS)
    void OpenEditor(const std::string& look, bool fromScreen);
    void CloseEditor(bool keep);
    void EdSeed(const std::string& look, bool fromScreen);
    void EdPush();
    void EdUndo();
    void EdTick(int slot, int index, int how); //!< how: 0 flip allowed, 1 flip always, 2 on, 3 off
    void EdColumn(int slot, int what);         //!< 0 all, 1 none, 2 invert
    void EdFit();                              //!< what is on screen into the ticked pool (unless pinned)
    std::string EdLine() const;
    bool EdSave(bool asNew);
    bool EditorKey(const std::string& action);
    void DrawEditor(ImFont* font, float size, float opacity);
    void DrawBrowser(float width, float height, float rowH);
    void DrawEdColumn(int slot, float width, float height, float rowH, int col);
    void DrawRhythmRow(float size);
    std::string RhythmText(const Rhythm& r) const;
    std::string RhythmFields(const Rhythm& r) const;
    void PlayLook(const std::string& look, const std::string& why);
    bool DeleteLook(const std::string& look);
    bool RenameLook(const std::string& look, const std::string& to);
    bool DuplicateLook(const std::string& look);
    bool MergeLooks(const std::vector<std::string>& looks, const std::string& name);
    int GroupIndex(const std::string& name) const;
    bool BackupFile(const std::string& file);
    bool SetLineField(const std::string& file, int g, const std::string& key, const std::string& value);
    std::vector<std::string> FilteredLooks() const;
    void PoolFor(int g, int slot, std::vector<char>& allowed, std::vector<char>& always, bool& grouped) const;
    int LookInForce() const;                   //!< the look whose rhythm moves the picture (-1: none; -2: the editor)
    const Rhythm* RhythmInForce(int& look) const;
    void RhythmTick(bool drop);
    bool RhythmStep(int look, int rows, const bool* movers, bool foldsOnly, const std::string& why);
    void VeilStep(int look, int rows, const bool* movers, bool all, const std::string& why, double rise, double fall);
    double VeilNow() const;     //!< the float rhythm's veil, 0..1 (into the lab as bcx1 = 1 + veil)
    int Energy() const;
    void LoveNow();
    void NeverNow();
    void LoadBans();
    bool SaveBans();
    bool Banned(const Combo& c) const;
    void PreviousCombo();
    void HistoryTick();
    std::string ThumbPath(const std::string& look) const;
    Thumb* ThumbFor(const std::string& look);
    void CaptureThumb();
    void DrawKeyCardOverlay(ImFont* font, float size);
    // the walk between looks
    void WalkToggle(bool on, const std::string& why);
    void WalkTick(bool drop);
    void WalkMove(const std::string& to, const std::string& reason, bool longJump);
    std::string WalkChoose(bool longJump, std::string& reason);
    const std::vector<std::pair<int, double>>& Neighbours(int g);
    std::string WalkText() const;
    void WalkStatsTick(double dt);

    // smart auto-cycle (MixerLab.cpp, SMART AUTO-CYCLE): a live score of the picture, and what it does with it
    bool SmartOn() const;                      //!< bogCouture.scoreDrives (and the read-back works)
    void SmartReadOff(const std::string& why); //!< the read-back failed: smart auto-cycle off for the session
    void SetSmart(bool on, const std::string& from);
    void ScoreTick();                          //!< AfterRender: a sample of the picture, 20 times a second
    void ScoreSample(const unsigned char* px, double at, bool ok, int seg);
    void SmartTick(bool plMoved);              //!< BeforeRender: what is on screen and its score; skips, the undo, moving on
    void SmartOpen(bool core);
    void SmartClose(const std::string& why);
    void SmartSegmentEnd(bool skipped);
    void SmartMove(int look, const std::string& why, bool skipped);
    bool SmartStep(int look, int rows, const bool* movers, const std::string& why);
    bool SmartHolding() const;                 //!< what is on screen is inside its stay: its source, look and back wait
    bool SmartLightRows(bool* light, const bool* within) const;
    int StayBars(double score) const;
    double SmartSegScore() const;
    std::string SmartText() const;             //!< "0.71 good, stays 20 more bars"
    std::string SmartComboText(const Combo& c) const;
    std::vector<std::string> ScoreKeys(const Combo& c) const;
    void ScoreAdd(const Combo& c, double value, double weight);
    void ScoreMark(double value, double weight, const std::string& why); //!< his keys: a quick R (bad), hold / LOVE / PREVIOUS (good)
    double ScorePrior(const Combo& c) const;   //!< a pick's weight from what its parts and pairs scored before
    double SmartSeenFactor(const std::string& comboKey, double cooldown) const;
    void LoadScores();
    void SaveScores();

    // mixer.py and the files
    bool LabStale() const;
    double TearAmount() const;                                   //!< bogCouture.tearAmount, 0..1 (0.35)
    double TearTarget() const;                                   //!< the amount the lab is made with until the lab starts again
    bool TearStale() const;                                      //!< the lab presets need making again for Tears and Cuts
    void LabMade(double asked);                                  //!< after a good --lab-all: lab.json read, the amount checked
    void SetTear(double amount, const std::string& from);       //!< a step of Tears and Cuts: the lab is made again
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
    // the cost budget (mixer_costs.py via lab.json; bogCouture.costBudget): what a combination costs the GPU a frame,
    // and slimming one that is over (optional posts, then the back, then optional folds; never the source or look)
    double CostOf(const Combo& c) const;
    double CostBudget() const;
    bool OverBudget(const Combo& c) const;
    bool FitBudget(Combo& c, const Group* g, bool keepBack, std::string* dropped = nullptr) const;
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
    // the beat gate (bogCouture.gate, gateLength): black between the beats, the picture at the start of each one
    bool GateOn() const;                        //!< the setting (the picture still stays while no beat is heard)
    double GateLength() const;                  //!< the part of each beat that shows the picture (0.05 .. 1)
    std::string GateLengthName() const;         //!< short, medium, long (or the number)
    std::string GateText() const;               //!< the HUD's GATE line
    bool GateShut() const;                      //!< black now
    void SetGate(bool on, double length);       //!< sets and saves it, with a toast and a log line
    void GateAction(const std::string& action); //!< the keys: gate (on / off), gate_length (short, medium, long)
    void DrawGate();                            //!< AfterRender: clears the window's picture to black while it is shut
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

    // the phone remote and designer (MixerLabRemote.inc; the web server is RemoteServer.cpp; app/REMOTE.txt)
    void RemoteStart();
    void RemoteStop();
    void RemoteTick();      //!< every frame (BeforeRender): the commands, then the state
    void RemoteMenu();      //!< Esc > Mixer > Phone Remote: the address and the PIN (never a toast)
    std::string RemoteHostName() const;
    std::string RemoteCommand(const std::string& body);
    std::string RemoteLibrary() const;
    std::string RemoteLibrarySig() const;
    std::string RemoteLive() const;
    int RemotePart(int slot, const Poco::Dynamic::Var& v) const;
    bool RemoteSpec(int slot, const std::vector<std::string>& tokens, Spec& sp, std::string& error) const;
    bool RemoteGroup(Poco::JSON::Object::Ptr slots, Group& g, std::string& error) const;
    void RemotePoolPick(const Group& pool, bool forAuto);
    // the browser designer (MixerLabDesigner.inc): sets, playlists, many looks at once and the never list, written
    // through the app (backups first, whole files renamed into place)
    std::string DesignerCommand(const std::string& cmd, Poco::JSON::Object::Ptr o, std::string& error);
    bool DesignerWrite(const std::string& file, const std::function<std::string(std::vector<std::string>&)>& edit, std::string& error);
    void DesignerSessionBackup();
    bool DesignerSetAdd(const std::string& set, const std::vector<std::string>& looks, std::string& error);
    std::map<std::string, std::string> DesignerSections() const; //!< lower-case look name -> its section (the comment heading above it in mixer_groups.txt)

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
    double _labCostBudget{0.0};                                  //!< lab.json's cost_budget (ms; 0 = no budget)
    double _labTear{0.35};                                       //!< lab.json's tear_amount: the presets were made with it
    double _labJobTear{-1.0};                                    //!< the tear amount the running lab job makes them with
    double _labAskedTear{-1.0};                                  //!< the amount the last good --lab-all was asked for (-1 = none yet)
    double _tearTarget{-1.0};                                    //!< the amount this lab start makes them with (set at launch / lab on)
    bool _tearIgnoredLogged{false};                              //!< "mixer.py did not use the amount" logged once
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

    // looks: the editor and browser, thumbnails, rhythm, history, bans, the walk
    LookEd _led;
    std::map<std::string, Thumb> _thumbs;
    std::string _thumbDir;
    std::string _thumbWant;      //!< capture this look's thumbnail ...
    double _thumbAt{-1};         //!< ... at this time (Now())
    double _labLoadedAt{0};
    double _labDrawnAt{0};        //!< the first frame after a lab load was drawn (a first compile can take seconds)
    int _thumbLoadsThisFrame{0};
    double _lastRhythmChange{-100};
    int _rhythmPush{0};          //!< Shift+] / Shift+[ on the look's pace and size
    std::string _rhythmLook;     //!< the look the push belongs to
    int _energySeen{0};
    long _dropBar{-1000};        //!< _barStarts at the last drop (energy: the 16 bars after it build)
    bool _stutterOn{false};
    int _stutterFold{-1};
    std::vector<Combo> _history; //!< the last combinations (PREVIOUS steps back through them)
    std::vector<std::string> _historyFrom;
    Combo _histCur;
    bool _histInit{false};
    int _histBack{0};
    std::vector<Ban> _bans;
    std::string _bansFile, _bansStamp;
    bool _keyCard{false};
    std::map<std::string, LookStats> _lookStats;
    bool _walkOn{false};
    std::string _walkLook, _walkNext, _walkNextWhy;
    double _walkElapsed{0}, _walkDwell{240};
    bool _walkDue{false}, _walkLong{false};
    double _walkDueAt{0};
    long _walkDueBars{0};
    std::vector<std::string> _walkCrumbs;
    std::string _neighbourStamp;
    std::map<int, std::vector<std::pair<int, double>>> _neighbours;
    double _lastTickAt{0};
    bool _walkNowKey{false};
    bool _pickNoEncounter{false}; //!< PlayLook's pick: a look played by hand shows the look itself, never an encounter
    Smart _sm;                    //!< smart auto-cycle (bogCouture.scoreDrives)
    // the float rhythm (rhythm=float): a change waits under a soft veil that rises to it and clears after it, so it
    // dissolves instead of cutting; the lab reads the veil from bcx1 (1 + veil while the lab is on: mixer.py LAB_VEIL)
    bool _veilPend{false}, _veilAll{false};
    int _veilLook{-1}, _veilRows{1};
    bool _veilMovers[kSlots]{};
    std::string _veilWhy;
    double _veilStart{-100}, _veilRise{0.4}, _veilFall{1.0};
    double _dropPendingAt{-100}; //!< a drop that came inside the rhythm's gap: its accent, as soon as the gap allows (1 s at most)     //!< the next-look key: on the next bar
    bool _uiDump{false};         //!< the control file's "uidump": the editor's widgets' places into the log
    std::map<std::string, std::array<float, 4>> _uiRects;
    std::vector<std::pair<int, int>> _mouseQueue; //!< the control file's clicks: (button, 1 down / 0 up / 2 shift on / 3 shift off), a frame each

    // the phone remote (MixerLabRemote.inc)
    std::unique_ptr<BogRemote::Server> _remote;
    std::string _remoteError;
    bool _remoteQuiet{false};          //!< a remote command is running: its toasts stay off the screen (remoteToasts)
    double _remoteQuietUntil{-100};
    std::string _lastToastLabel, _lastToastValue; //!< what the last toast said (shown or not), for the remote's replies
    long _toastSeq{0};
    Group _pool;                       //!< the phone's pool: every random pick draws from it while _poolOn
    bool _poolOn{false};
    bool _inPoolPick{false};
    double _remoteLiveAt{-1}, _remoteLibCheck{-100}, _remoteLogAt{0};
    std::string _remoteLibSig, _remoteLiveLast;
    std::chrono::steady_clock::time_point _remoteFrameAt;
    double _remoteWorstMs{0}, _remoteMsSum{0}, _remoteLastWorst{0}, _remoteLastMean{0}, _remoteFrameSince{0};
    int _remoteFrames{0};
    double _remoteQ10{0}, _remoteFlashes{0};
    bool _designerBackedUp{false};     //!< this run's copy of his files is made (backups/session_<time>/)

    std::mt19937 _rng;
    Uint64 _startTicks{0};

    Poco::Logger& _logger{Poco::Logger::get("MixerLab")};
};
