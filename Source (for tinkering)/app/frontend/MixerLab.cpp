// Bog Couture additions to projectMSDL: the Mixer Lab, its panel, toasts and keys, groups and named sets, and the app's
// own settings file. See MixerLab.h and "Source (for tinkering)/app/README.txt".
#include "MixerLab.h"

#include "AudioCapture.h"
#include "ProjectMSDLApplication.h"
#include "ProjectMWrapper.h"
#include "SDLRenderingWindow.h"

#include "gui/ProjectMGUI.h"

#include "notifications/PlaybackControlNotification.h"
#include "notifications/UpdateWindowTitleNotification.h"

#if __has_include("BogCouturePack.h")
#include "BogCouturePack.h" // written by build_app.sh: #define BC_PACK_ROOT "<the pack folder>"
#endif
#ifndef BC_PACK_ROOT
#define BC_PACK_ROOT "."
#endif

#include "imgui.h"

// the look browser's thumbnails (a texture each) and their capture (read back from the frame)
#include "BogPlatform.h" // the Mac / Linux differences: GL headers, stat times

#include <Poco/Checksum.h>
#include <Poco/DeflatingStream.h>
#include <Poco/File.h>
#include <Poco/InflatingStream.h>
#include <Poco/JSON/Array.h>
#include <Poco/JSON/Object.h>
#include <Poco/JSON/Parser.h>
#include <Poco/NotificationCenter.h>
#include <Poco/Path.h>
#include <Poco/Util/Application.h>

#include <algorithm>
#include <cctype>
#include <cfloat>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <dirent.h>
#include <fstream>
#include <set>
#include <sstream>
#include <stdexcept>
#include <sys/stat.h>
#include <unistd.h>

namespace {

const char* V2_MARK = "# keys version 2";
const char* V3_MARK = "# keys version 3";

const char* DEFAULT_KEYS = R"(# VJ keys. One "action = key" per line. Key names as SDL writes them (A-Z, 0-9, Space, Return, Tab,
# Left, Right, Up, Down, Backspace, [ ] , . / and so on). Shift+X means X with Shift held. Several keys for one action:
# put spaces between them. Nothing after "=" means no key. Anything after " #" is a comment.
# Delete this file to get the defaults back. (If an older keys.txt was replaced, it was kept as keys.txt.v1 or .v2.)
#
# projectM's own keys always keep their meaning outside the Mixer Lab: Esc (the menu), A, N, P, R, Y, Space,
# Backspace, Up, Down, and every Cmd key (Cmd+F, Cmd+I, Cmd+M, Cmd+Q...). In the lab, the lab's keys win over A, R,
# Y and Space. None of these keys work while you are typing in a box.
# keys version 3

# ---- everywhere
hud = H                   # tap: the panel on/off. Hold: peek (it shows while held)
peek =                    # an extra hold-to-peek key, if you want one
toasts = T                # the one-line toasts on/off
lab = Tab                 # Mixer Lab on/off
audio_next = I            # next audio input (Cmd+I does it too)
fullscreen = F            # (not in the lab, where F is the palette; Cmd+F works everywhere)
lock = L                  # lock the preset (not in the lab)
next_preset = Right       # (not in the lab)
prev_preset = Left        # (not in the lab)

# ---- the Mixer Lab: one row per slot, back / on. With Shift: jump to the next family (parts from one preset), or 5 on
source_prev = Q
source_next = W
source_jump_prev = Shift+Q
source_jump_next = Shift+W
motion_prev = A
motion_next = S
motion_jump_prev = Shift+A
motion_jump_next = Shift+S
look_prev = Z
look_next = X
look_jump_prev = Shift+Z
look_jump_next = Shift+X
palette_prev = D          # the palette: on the motion row, next to it (D F)
palette_next = F
palette_jump_prev = Shift+D
palette_jump_next = Shift+F
# folds and posts: 1-6 and 7-9 switch the first ones on/off. E moves the switch cursor through all of them
# (Shift+E back), 0 flips the one under it (the number row is the switches).
geom_1 = 1
geom_2 = 2
geom_3 = 3
geom_4 = 4
geom_5 = 5
geom_6 = 6
post_1 = 7
post_2 = 8
post_3 = 9
switch_next = E
switch_prev = Shift+E
switch_flip = 0
random = R                # a new combination (from the set, when groups are on)
auto = C                  # auto-cycle on/off
auto_mode = Shift+C       # auto-cycle: every few seconds, every drop, every 2 drops, every 4 drops
drop = Space              # fire the drop (still at most 2 flashes a second)
save = Return             # this combination into saved_mixes.txt

# ---- groups (mixer_groups.txt). The set = the groups that are on; R and C pick from it, Q/W, A/S, Z/X step in it.
group_1 = Shift+1
group_2 = Shift+2
group_3 = Shift+3
group_4 = Shift+4
group_5 = Shift+5
group_6 = Shift+6
group_7 = Shift+7
group_8 = Shift+8
group_9 = Shift+9
set_clear = Shift+0       # no groups on: everything
group_solo_prev = [       # only the group before / after on
group_solo_next = ]
group_save = G            # this exact combination as a new group
group_add = Shift+G       # add the part you changed last to the group you picked last
# ---- named sets (mixer_sets.txt)
set_prev = V
set_next = B
set_save = Shift+B        # the groups that are on, as a new named set

# ---- playlists (mixer_playlists.txt): named sets, groups and pack presets, one after another. These work everywhere,
# in the lab or not, and always, whatever an entry's own rule (a time, a number of drops, or until next).
playlist = /              # the playlist on / off
playlist_prev = ,         # the entry before / after
playlist_next = .
playlist_restart = M      # this entry again from its start
playlist_pick_prev = Shift+,  # which playlist: the one before / after
playlist_pick_next = Shift+.
playlist_add = Shift+/    # add the set on screen to the end (saved as a named set first if it is not one), or the preset
playlist_rule = Shift+M   # this entry's rule, round: until next, 1, 2, 4, 8 drops, 30 s, 1, 2, 4 min
playlist_up = ;           # move this entry earlier / later
playlist_down = '
playlist_remove = Shift+; # take this entry out (it keeps playing; Shift+/ adds what is on screen back)

# ---- tempo and phrase (the beat the app hears; everywhere, in the lab or not)
tempo_tap = J             # tap the beat: 4 taps set the tempo (the first tap is beat 1 of its bar)
tempo_auto = Shift+J      # forget the taps and the halve / double: back to what the audio says
bar_one = K               # bar 1 now: the phrase starts on the beat nearest this press
beat_one = Shift+K        # beat 1 now: the bar starts on the nearest beat (the bar keeps its number)
nudge_earlier = -         # the beats show 10 ms earlier (if the picture lags the music)
nudge_later = =           # 10 ms later
beat_back = Shift+-       # the count: this beat is one earlier in the bar (beat 3 -> 2)
beat_on = Shift+=         # one later (beat 2 -> 3)
tempo_halve = U           # half the tempo (174 -> 87)
tempo_double = O          # double the tempo (87 -> 174)

# ---- the beat gate (everywhere, in the lab or not): black between the beats, the picture at the start of each one
gate = Shift+V            # the gate on / off (while no beat is heard it never blacks the screen)
gate_length = Shift+'     # how much of each beat shows the picture: short (0.25), medium (0.4), long (0.6)

# ---- mood and chapters (the music's mood picks the next set; everywhere, in the lab or not)
intensity_less = Shift+[  # fewer folds and posts: one off now, and lighter picks from here on
intensity_more = Shift+]  # more folds and posts: one on now, and fuller picks from here on
look_hold = \             # hold the look (no auto-cycle, chapter or playlist change): tap = hold / let go, held down = until released
chapter_next = Shift+\    # the next chapter now (on the next bar), for the mood the music has now
mood_show = `             # what the mood detector hears now (a toast)
memory_reset = Shift+`    # forget tonight's memory: every source and combination is fresh again

# ---- the BACK layer (in the lab): a second picture behind the first. The arrows are the back.
back_prev = Left          # the back before / after (the first is none: the scene as it always was)
back_next = Right
back_jump_prev = Shift+Left   # the slogan boards / the next family of sources / none
back_jump_next = Shift+Right
backstyle_next = L        # how the layers go together: depth, window, tv, silhouette, wallpaper, double, peek, giant
backstyle_prev = Shift+L
back_swap = Shift+Up      # when front and back trade places: still, on the drop, on bar 1, both
back_colour = Shift+Down  # the back's colour: the same, darker, complementary, faded

# ---- cast and encounters (in the lab; mixer_encounters.txt): who meets where
encounter_now = Shift+R   # an encounter now: somebody from the cast in one of the places, to suit the mood
callback_now = Shift+T    # a callback now: a cast member from earlier tonight comes back, somewhere new

# ---- random rows (in the lab): which rows a random pick changes (R, auto-cycle, playlists, chapters, encounters)
random_row_next = Y       # the highlight to the next row (SOURCE, MOTION, FOLDS ... BACK COLOUR); a toast says which
random_row_toggle = Shift+Y   # that row: changed by random picks, or locked (it keeps its part)
)";

// The random-row keys (keys version 8). A keys.txt without any of them gets this block added at its end.
const char* RANDOM_ROW_KEYS_BLOCK = R"(
# ---- added by the app, keys version 8
# ---- random rows (in the lab): which rows a random pick changes (R, auto-cycle, playlists, chapters, encounters)
random_row_next = Y       # the highlight to the next row (SOURCE, MOTION, FOLDS ... BACK COLOUR); a toast says which
random_row_toggle = Shift+Y   # that row: changed by random picks, or locked (it keeps its part)
)";
const char* RANDOM_ROW_ACTIONS[] = {"random_row_next", "random_row_toggle"};

// The beat gate's keys (keys version 10). A keys.txt without any of them gets this block added at its end.
const char* GATE_KEYS_BLOCK = R"(
# ---- added by the app, keys version 10
# ---- the beat gate (everywhere, in the lab or not): black between the beats, the picture at the start of each one
gate = Shift+V            # the gate on / off (while no beat is heard it never blacks the screen)
gate_length = Shift+'     # how much of each beat shows the picture: short (0.25), medium (0.4), long (0.6)
)";
const char* GATE_ACTIONS[] = {"gate", "gate_length"};
// the gate's lengths (the part of each beat that shows the picture), as gate_length goes round them
const double GATE_LENGTHS[] = {0.25, 0.4, 0.6};
const char* GATE_LENGTH_NAMES[] = {"short", "medium", "long"};

/// The editor's own keys (keys.txt, keys version 9; only while the look editor is open)
const std::vector<std::string> EDITOR_ACTIONS = {"ed_left", "ed_right", "ed_up", "ed_down", "ed_always", "ed_tick", "ed_all", "ed_none",
                                                 "ed_invert", "ed_pin", "ed_undo", "ed_save_new", "ed_enter", "ed_pane", "ed_dup",
                                                 "ed_rename", "ed_delete", "ed_merge", "ed_filter", "ed_name"};
const char* RHYTHM_PACES[] = {"none", "beat", "bar", "2bars", "4bars", "8bars", "phrase"};
const int RHYTHM_BEATS[] = {0, 1, 4, 8, 16, 32, 64};
const char* RHYTHM_PRESETS[] = {"none", "slowburn", "pulse", "punchy", "hold", "float"};
const char* RHYTHM_SIZES[] = {"1", "2", "3", "all"};
const char* RHYTHM_DROPS[] = {"nothing", "all", "1", "2", "3", "swap", "source", "motion", "look", "palette", "folds", "posts", "back", "swell"};
const char* LOOK_ACTIONS[] = {"look_editor", "combo_back", "love", "never", "walk", "walk_next", "walk_stay"};

const char* LOOKS_KEYS_BLOCK = R"(
# ---- added by the app, keys version 9
# ---- looks (in the lab): the look editor and browser, previous, love, never, the walk between looks
look_editor = Shift+H     # the look editor and browser (opens on what is on screen; Shift+H again closes it)
combo_back = Shift+Backspace  # PREVIOUS: the combination before this one (again: further back, up to 20); it holds
love = Shift+Return       # LOVE: this combination's parts into the look playing (or into "Loved tonight")
never = Shift+N           # NEVER: this source with this look never again (mixer_never.txt; the browser lists them)
key_card = Shift+I        # the key card on screen (again: off)
walk = Shift+O            # the walk between looks on / off
walk_next = Shift+P       # the walk: the next look now (on the next bar)
walk_stay = Shift+U       # the walk: stay with this look 3 minutes longer
# in the look editor only (they win over the lab's keys while it is open)
ed_left = Left            # the column before / after (in the browser: to the editor)
ed_right = Right
ed_up = Up                # the part above / below (in the browser: the look above / below, shown in the editor)
ed_down = Down
ed_tick = Space           # tick the part (may be on) or untick it  (in the browser: mark the look for MERGE)
ed_always = Shift+Space   # folds and posts: ALWAYS on (again: back to may be on)
ed_all = A                # the column: every part / none / turned round
ed_none = N
ed_invert = I
ed_pin = P                # the preview: hold this combination still / roll again
ed_undo = Z               # undo the last tick (up to 30)
ed_enter = Return         # save (in the browser: play the look; in a question: yes)
ed_save_new = Shift+Return  # save as a new look
ed_pane = Tab             # the editor's columns / the browser
ed_dup = D                # the browser: duplicate / rename / delete / merge the marked looks / the filter box
ed_rename = R
ed_delete = Backspace
ed_merge = M
ed_filter = F
ed_name = Shift+N         # the name box
)";


// The encounter keys (keys version 7). A keys.txt without any of them gets this block added at its end.
const char* ENCOUNTER_KEYS_BLOCK = R"(
# ---- added by the app, keys version 7
# ---- cast and encounters (in the lab; mixer_encounters.txt): who meets where
encounter_now = Shift+R   # an encounter now: somebody from the cast in one of the places, to suit the mood
callback_now = Shift+T    # a callback now: a cast member from earlier tonight comes back, somewhere new
)";
const char* ENCOUNTER_ACTIONS[] = {"encounter_now", "callback_now"};

// The BACK layer's keys (keys version 6). A keys.txt without any of them gets this block added at its end.
const char* BACK_KEYS_BLOCK = R"(
# ---- added by the app, keys version 6
# ---- the BACK layer (in the lab): a second picture behind the first. The arrows are the back.
back_prev = Left          # the back before / after (the first is none: the scene as it always was)
back_next = Right
back_jump_prev = Shift+Left   # the slogan boards / the next family of sources / none
back_jump_next = Shift+Right
backstyle_next = L        # how the layers go together: depth, window, tv, silhouette, wallpaper, double, peek, giant
backstyle_prev = Shift+L
back_swap = Shift+Up      # when front and back trade places: still, on the drop, on bar 1, both
back_colour = Shift+Down  # the back's colour: the same, darker, complementary, faded
)";
const char* BACK_ACTIONS[] = {"back_prev", "back_next", "back_jump_prev", "back_jump_next", "backstyle_next", "backstyle_prev",
                              "back_swap", "back_colour"};

// The tempo keys (keys version 4). A keys.txt without any of them gets this block added at its end.
const char* TEMPO_KEYS_BLOCK = R"(
# ---- tempo and phrase (added by the app, keys version 4; the beat the app hears, everywhere, in the lab or not)
tempo_tap = J             # tap the beat: 4 taps set the tempo (the first tap is beat 1 of its bar)
tempo_auto = Shift+J      # forget the taps and the halve / double: back to what the audio says
bar_one = K               # bar 1 now: the phrase starts on the beat nearest this press
beat_one = Shift+K        # beat 1 now: the bar starts on the nearest beat (the bar keeps its number)
nudge_earlier = -         # the beats show 10 ms earlier (if the picture lags the music)
nudge_later = =           # 10 ms later
beat_back = Shift+-       # the count: this beat is one earlier in the bar (beat 3 -> 2)
beat_on = Shift+=         # one later (beat 2 -> 3)
tempo_halve = U           # half the tempo (174 -> 87)
tempo_double = O          # double the tempo (87 -> 174)
)";

// The mood keys (keys version 5). A keys.txt without any of them gets this block added at its end.
const char* MOOD_KEYS_BLOCK = R"(
# ---- added by the app, keys version 5
# ---- mood and chapters (the music's mood picks the next set; everywhere, in the lab or not)
intensity_less = Shift+[  # fewer folds and posts: one off now, and lighter picks from here on
intensity_more = Shift+]  # more folds and posts: one on now, and fuller picks from here on
look_hold = \             # hold the look (no auto-cycle, chapter or playlist change): tap = hold / let go, held down = until released
chapter_next = Shift+\    # the next chapter now (on the next bar), for the mood the music has now
mood_show = `             # what the mood detector hears now (a toast)
memory_reset = Shift+`    # forget tonight's memory: every source and combination is fresh again
)";
const char* MOOD_ACTIONS[] = {"intensity_less", "intensity_more", "look_hold", "chapter_next", "mood_show", "memory_reset"};

// The actions version 3 added, and the version 2 names they replace (a changed keys.txt keeps its own keys for them)
const char* V3_NEW[] = {"auto_mode", "playlist", "playlist_prev", "playlist_next", "playlist_restart", "playlist_pick_prev",
                        "playlist_pick_next", "playlist_add", "playlist_rule", "playlist_up", "playlist_down", "playlist_remove"};
const char* V2_RENAMED[][3] = {{"queue", "playlist", "/"}, {"queue_prev", "playlist_prev", ","}, {"queue_next", "playlist_next", "."},
                               {"queue_restart", "playlist_restart", "M"}};   // old name, new name, version 2's key

// keys.txt as the app wrote it before version 2 (replaced by version 2 if it was never changed)
const char* V1_KEYS[][2] = {{"hud", "H"}, {"lab", "Tab"}, {"fullscreen", "F"}, {"lock", "L"}, {"next_preset", "Right"},
                            {"prev_preset", "Left"}, {"audio_next", "D"}, {"source_prev", "Q"}, {"source_next", "W"},
                            {"motion_prev", "A"}, {"motion_next", "S"}, {"look_prev", "Z"}, {"look_next", "X"},
                            {"geom_1", "1"}, {"geom_2", "2"}, {"geom_3", "3"}, {"geom_4", "4"}, {"geom_5", "5"},
                            {"geom_6", "6"}, {"post_1", "7"}, {"post_2", "8"}, {"post_3", "9"}, {"random", "R"},
                            {"auto", "C"}, {"save", "Return"}, {"drop", "Space"}};

const std::vector<std::string> GLOBAL_ACTIONS = {"hud", "peek", "lab", "toasts", "audio_next", "playlist", "playlist_prev",
                                                 "playlist_next", "playlist_restart", "playlist_pick_prev", "playlist_pick_next",
                                                 "playlist_add", "playlist_rule", "playlist_up", "playlist_down", "playlist_remove",
                                                 "tempo_tap", "tempo_auto", "bar_one", "beat_one", "nudge_earlier", "nudge_later",
                                                 "beat_back", "beat_on", "tempo_halve", "tempo_double",
                                                 "intensity_less", "intensity_more", "look_hold", "chapter_next", "mood_show", "memory_reset",
                                                 "key_card", "gate", "gate_length"};
const char* TEMPO_ACTIONS[] = {"tempo_tap", "tempo_auto", "bar_one", "beat_one", "nudge_earlier", "nudge_later", "beat_back", "beat_on",
                               "tempo_halve", "tempo_double"};
const std::vector<std::string> PLAYLIST_ACTIONS = {"lock", "next_preset", "prev_preset", "fullscreen"};
std::vector<std::string> LabActions()
{
    std::vector<std::string> a = {"source_prev", "source_next", "source_jump_prev", "source_jump_next", "motion_prev",
                                  "motion_next", "motion_jump_prev", "motion_jump_next", "look_prev", "look_next",
                                  "look_jump_prev", "look_jump_next", "palette_prev", "palette_next", "palette_jump_prev",
                                  "palette_jump_next", "switch_next", "switch_prev", "switch_flip",
                                  "random", "auto", "auto_mode", "drop", "save", "set_clear", "group_solo_prev", "group_solo_next",
                                  "group_save", "group_add", "set_prev", "set_next", "set_save"};
    for (auto* b : BACK_ACTIONS) a.push_back(b);
    for (auto* b : ENCOUNTER_ACTIONS) a.push_back(b);
    for (auto* b : RANDOM_ROW_ACTIONS) a.push_back(b);
    for (auto* b : LOOK_ACTIONS) a.push_back(b);
    for (int i = 1; i <= 6; i++) a.push_back("geom_" + std::to_string(i));
    for (int i = 1; i <= 3; i++) a.push_back("post_" + std::to_string(i));
    for (int i = 1; i <= 9; i++) a.push_back("group_" + std::to_string(i));
    return a;
}

const char* SLOT_JSON[] = {"sources", "motions", "geoms", "looks", "palettes", "posts", "backs", "backstyles", "backswaps", "backpals"};
const char* SLOT_TITLE[] = {"SOURCE", "MOTION", "FOLDS", "LOOK", "PALETTE", "POSTS", "BACK", "BACK STYLE", "SWAP", "BACK COLOUR"};
const char* SLOT_TOAST[] = {"SOURCE", "MOTION", "FOLD", "LOOK", "PALETTE", "POST", "BACK", "BACK STYLE", "BACK SWAP", "BACK COLOUR"};
const char* SLOT_GROUPKEY[] = {"source", "motion", "folds", "look", "palette", "posts", "back", "backstyle", "backswap", "backpal"};
const int GROUP_LINE_ORDER[] = {MixerLab::kSource, MixerLab::kMotion, MixerLab::kLook, MixerLab::kPalette, MixerLab::kGeom,
                                MixerLab::kPost, MixerLab::kBack, MixerLab::kBackStyle, MixerLab::kBackSwap, MixerLab::kBackPal};
static_assert(sizeof(SLOT_JSON) / sizeof(SLOT_JSON[0]) == MixerLab::kSlots, "a name for every slot");

bool IsPick(int slot)
{
    return slot != MixerLab::kGeom && slot != MixerLab::kPost;
}

/// The BACK layer's four slots (back, its style, swap, colour)
bool IsBackSlot(int slot)
{
    return slot >= MixerLab::kBack && slot <= MixerLab::kBackPal;
}

// The show's colours: warm yellow for what is on, a cool teal for group highlights, off-white text.
const ImVec4 ACCENT(1.0f, 0.83f, 0.25f, 1.0f);
const ImVec4 TEAL(0.35f, 0.85f, 0.80f, 1.0f);
const ImVec4 INK(0.93f, 0.95f, 0.92f, 1.0f);
const ImVec4 DIM(0.60f, 0.63f, 0.62f, 1.0f);
const ImVec4 DARK(0.05f, 0.05f, 0.06f, 1.0f);

ImVec4 Alpha(ImVec4 c, float a)
{
    c.w *= a;
    return c;
}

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
        std::string value = line.substr(eq + 1);
        auto hash = value.find(" #");
        if (hash != std::string::npos)
        {
            value = value.substr(0, hash);
        }
        out[Trim(line.substr(0, eq))] = Trim(value);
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

/// Runs a shell command: (exit code, what it printed).
std::pair<int, std::string> Run(const std::string& cmd)
{
    std::string out;
    FILE* p = popen(cmd.c_str(), "r");
    if (!p)
    {
        return {-1, out};
    }
    char buf[65536];
    size_t n;
    while ((n = fread(buf, 1, sizeof(buf), p)) > 0)
    {
        out.append(buf, n);
    }
    return {pclose(p), out};
}

std::string MTime(const std::string& path)
{
    struct stat st{};
    if (stat(path.c_str(), &st) != 0)
    {
        return "";
    }
    return std::to_string(static_cast<long long>(st.BOG_ST_MTIM.tv_sec) * 1000000000LL + st.BOG_ST_MTIM.tv_nsec);
}

std::string ReadFile(const std::string& path)
{
    std::ifstream f(path, std::ios::binary);
    std::stringstream ss;
    ss << f.rdbuf();
    return ss.str();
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

int Wrap(int v, size_t n)
{
    return n ? static_cast<int>((v % static_cast<int>(n) + static_cast<int>(n)) % static_cast<int>(n)) : 0;
}

std::string Join(const std::vector<std::string>& v, const std::string& sep)
{
    std::string s;
    for (size_t i = 0; i < v.size(); i++)
    {
        s += (i ? sep : "") + v[i];
    }
    return s;
}

std::string Fmt(double v)
{
    char b[32];
    snprintf(b, sizeof(b), "%g", v);
    return b;
}

/// Tears and Cuts (stage 6's tear window, mixer.py's TEAR_AMOUNT): the steps the Mixer Lab and the remote offer. Each
/// change makes the lab presets again (in the background), so steps and not a slider.
struct TearStep
{
    const char* name;
    double amount;
};
const TearStep TEAR_STEPS[] = {{"Off", 0.0}, {"A little", 0.15}, {"Some", 0.35}, {"A lot", 0.65}, {"Full", 1.0}};

std::string TearName(double amount)
{
    for (const TearStep& t : TEAR_STEPS)
        if (std::fabs(t.amount - amount) < 0.005) return t.name;
    return Fmt(amount);
}

/// Seconds as the playlist shows them: 0:45, 3:20, 1:02:00.
std::string Clock(double seconds)
{
    long s = std::max(0L, static_cast<long>(std::ceil(seconds - 0.05)));
    char b[32];
    if (s >= 3600) snprintf(b, sizeof(b), "%ld:%02ld:%02ld", s / 3600, s / 60 % 60, s % 60);
    else snprintf(b, sizeof(b), "%ld:%02ld", s / 60, s % 60);
    return b;
}

std::string BaseName(const std::string& path)
{
    auto slash = path.find_last_of('/');
    return slash == std::string::npos ? path : path.substr(slash + 1);
}

/// The key as the panel and the key card show it: "Shift+W" -> "Shift W", "Return" stays.
/// The moods of a group or set in mixer.py's JSON ("moods": ["dark", "driving"]).
std::vector<int> MoodsOf(Poco::JSON::Object::Ptr x)
{
    std::vector<int> out;
    auto a = x->has("moods") ? x->getArray("moods") : nullptr;
    for (size_t j = 0; a && j < a->size(); j++)
    {
        int m = BogCouture::MoodFromName(a->getElement<std::string>(static_cast<unsigned>(j)));
        if (m >= 0) out.push_back(m);
    }
    return out;
}

/// A playlist bar rule's unit: N bars move on at every N-th bar of the phrase grid when N divides 16 (8: bars 1 and
/// 9), at bar 1 when N is a multiple of 16 (phrases), and at any bar otherwise.
int PlBarUnit(int bars)
{
    if (bars <= 0) return 1;
    if (bars % 16 == 0) return 16;
    if (16 % bars == 0) return bars;
    return 1;
}

std::string Pretty(const std::string& keys)
{
    std::string s = keys;
    size_t at;
    while ((at = s.find("Shift+")) != std::string::npos)
    {
        s.replace(at, 6, "Shift ");
    }
    return s;
}

} // namespace

// ------------------------------------------------------------------------------------------ settings

BogCouture::BeatTracker& BogCouture::AppTempo()
{
    static BeatTracker tracker(44100.0); // projectMSDL records at 44.1 kHz (AudioCaptureImpl_SDL)
    return tracker;
}

BogCouture::MoodDetector& BogCouture::AppMood()
{
    static MoodDetector detector(44100.0);
    return detector;
}

double BogCouture::TempoClock()
{
    return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

std::string BogCouture::SupportDir()
{
    // BOG_SETTINGS_DIR=<folder> (the test rig): everything the app keeps (settings, keys.txt, UI.ini, the log, the
    // lab presets) goes there instead, so a test run never reads or writes the real settings.
    if (SettingsDirOverridden())
    {
        Poco::Path dir(ExpandPath(getenv("BOG_SETTINGS_DIR")));
        dir.makeDirectory();
        dir.makeAbsolute();
        return dir.toString();
    }
#ifdef __APPLE__
    return Poco::Path::home() + "Library/Application Support/Bog Couture/";
#else
    // Linux: ~/.config/bog-couture/ ($XDG_CONFIG_HOME if set). The log and the mood log go here too (Bog Couture.properties).
    Poco::Path dir(Poco::Path::configHome());
    dir.makeDirectory();
    dir.pushDirectory("bog-couture");
    return dir.toString();
#endif
}

std::string BogCouture::DefaultLabDir()
{
#ifdef __APPLE__
    return "~/Library/Caches/Bog Couture/Mixer Lab";
#else
    // Linux: ~/.cache/bog-couture/Mixer Lab ($XDG_CACHE_HOME if set)
    Poco::Path dir(Poco::Path::cacheHome());
    dir.makeDirectory();
    dir.pushDirectory("bog-couture");
    return dir.toString() + "Mixer Lab";
#endif
}

bool BogCouture::SettingsDirOverridden()
{
    const char* dir = getenv("BOG_SETTINGS_DIR");
    return dir && *dir;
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
        {"hudLines", "preset tempo source motion geoms look posts auto lock audio"},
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
    o << "# VJ settings, in projectM's own settings format. Made on first run from " << from << "\n"
#ifdef __APPLE__
      << "# (~/Library/Application Support/Bog Couture/settings.txt is the old player's file).\n"
      << "# Change them in the app (Esc, File > Settings..., then Save Settings) or here. Delete this file to start\n"
      << "# again. Every setting, with notes: VJ.app/Contents/Resources/Bog Couture.properties\n\n"
#else
      << "# (settings.txt next to this file is the old player's file).\n"
      << "# Change them in the app (Esc, File > Settings..., then Save Settings) or here. Delete this file to start\n"
      << "# again. Every setting, with notes: Bog Couture.properties next to the app (~/.local/opt/bog-couture)\n\n"
#endif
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
      << "\n# VJ's own (File > Settings..., the Mixer Lab & HUD tab)\n"
      << "bogCouture.renderWidth = 1400\n"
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

bool MixerLab::Combo::operator==(const Combo& o) const
{
    for (int s = 0; s < kSlots; s++)
    {
        if (sel[s] != o.sel[s] || on[s] != o.on[s]) return false;
    }
    return true;
}

const char* MixerLab::name() const
{
    return "Bog Couture Mixer Lab";
}

void MixerLab::initialize(Poco::Util::Application& app)
{
    _config = app.config().createView("bogCouture");
    // the beat gate starts off at every start, whatever it was at the last quit: a show must never open gated by
    // surprise (its length is kept)
    _config->setBool("gate", false);
    auto& projectMWrapper = app.getSubsystem<ProjectMWrapper>();
    _projectM = projectMWrapper.ProjectM();
    _playlist = projectMWrapper.Playlist();
    _startTicks = SDL_GetTicks64();
    // BOG_SEED=n (tests): the same random picks on every run, so two builds can be compared on the same music
    if (const char* seed = getenv("BOG_SEED")) _rng.seed(static_cast<unsigned>(strtoul(seed, nullptr, 10)));
    else _rng.seed(static_cast<unsigned>(SDL_GetPerformanceCounter()));

    LoadKeys();

    _python = _config->getString("python", "/usr/bin/python3");
    _mixer = BogCouture::ExpandPath(_config->getString("mixer", "PACK/Source (for tinkering)/mixer.py"));
    _labDir = BogCouture::SettingsDirOverridden() ? BogCouture::SupportDir() + "Mixer Lab"     // BOG_SETTINGS_DIR: its own lab
                                                  : BogCouture::ExpandPath(_config->getString("labDir", BogCouture::DefaultLabDir()));
    std::string here = _mixer.substr(0, _mixer.find_last_of('/'));
    _groupsFile = here + "/mixer_groups.txt";
    _setsFile = here + "/mixer_sets.txt";
    _playlistsFile = here + "/mixer_playlists.txt";
    _encountersFile = here + "/mixer_encounters.txt";
    // other files (for tests; mixer.py reads the same variables, and inherits them)
    if (const char* f = getenv("BOG_GROUPS_FILE")) _groupsFile = f;
    if (const char* f = getenv("BOG_SETS_FILE")) _setsFile = f;
    if (const char* f = getenv("BOG_PLAYLISTS_FILE")) _playlistsFile = f;
    if (const char* f = getenv("BOG_ENCOUNTERS_FILE")) _encountersFile = f;
    _hudOn = _config->getBool("hudOnStart", false);
    // random rows: every row rolls, except those named in bogCouture.randomLocked (source, motion, folds, look, palette,
    // posts, back, backstyle, backswap, backpal)
    for (int s = 0; s < kSlots; s++) _rollRow[s] = true;
    {
        std::string locked = _config->getString("randomLocked", "");
        for (char& ch : locked) if (ch == ',') ch = ' ';
        std::istringstream in(locked);
        std::string w;
        while (in >> w)
        {
            w = Lower(w);
            bool found = false;
            for (int s = 0; s < kSlots; s++)
            {
                std::string title = Lower(SLOT_TITLE[s]);
                title.erase(std::remove(title.begin(), title.end(), ' '), title.end());
                if (w == SLOT_GROUPKEY[s] || w == SLOT_JSON[s] || w == title || (s == kGeom && w == "geoms") ||
                    (s == kBackSwap && w == "swap") || (s == kBackPal && w == "backcolor"))
                {
                    _rollRow[s] = false;
                    found = true;
                }
            }
            if (!found) poco_warning_f1(_logger, "settings: randomLocked: no row called %s", w);
        }
        if (!LockedText().empty()) poco_information(_logger, "random rows: locked " + LockedText());
    }
    if (const char* control = getenv("BOG_CONTROL")) _controlFile = control;
    RemoteStart(); // the phone remote (MixerLabRemote.inc): its address and PIN go to the log and Esc > Mixer > Phone Remote

    // The lab presets are made ahead of time; only remade (in the background) when mixer.py or its parts changed.
    // No Python at start (the test rig starts many copies): the lab presets from last time, if any. The lab is made
    // again if mixer.py or its parts changed, and the groups read, when the lab is first turned on (or now, with
    // labOnStart, in the background).
    LoadManifest();
    _tearTarget = TearAmount(); // Tears and Cuts: a launch is a lab start; a change later waits for the next one
    bool stale = LabStale();
    if (_config->getBool("labOnStart", false))
    {
        if (stale) RebuildLab(false);
        StartGroupsReload();
    }
    Push();
}

void MixerLab::uninitialize()
{
    SaveScores(); // smart auto-cycle's part and pair scores (nothing unless it ran)
    RemoteStop();
    if (_labJob.valid()) _labJob.wait();
    if (_groupsJob.valid()) _groupsJob.wait();
    if (_plJob.valid()) _plJob.wait();
    _projectM = nullptr;
    _playlist = nullptr;
}

// ------------------------------------------------------------------------------------------ keys

void MixerLab::LoadKeys()
{
    std::string keysPath = BogCouture::SupportDir() + "keys.txt";
    Poco::File(BogCouture::SupportDir()).createDirectories();
    std::map<std::string, std::string> fileKv; // what keys.txt itself says (for the version 2 names)
    if (Poco::File(keysPath).exists())
    {
        std::string text = ReadFile(keysPath);
        if (text.find(V2_MARK) != std::string::npos && text.find(V3_MARK) == std::string::npos)
        {
            // Version 2. If it is exactly what the app wrote then, replace it; if it has changes, keep it (the new
            // keys get their defaults, and its queue keys become the playlist keys).
            std::map<std::string, std::string> kv, v2;
            std::istringstream in(text), d(DEFAULT_KEYS);
            ReadKV(in, kv);
            ReadKV(d, v2);
            for (auto* n : V3_NEW) v2.erase(n);
            for (auto& r : V2_RENAMED)
            {
                v2.erase(r[1]);
                v2[r[0]] = r[2];
            }
            bool unchanged = kv.size() == v2.size();
            for (auto& p : v2) unchanged = unchanged && kv.count(p.first) && Lower(kv[p.first]) == Lower(p.second);
            if (unchanged)
            {
                Poco::File(keysPath).renameTo(keysPath + ".v2");
                poco_information(_logger, "keys.txt: replaced the version 2 default keys with version 3 (the old file is keys.txt.v2)");
            }
            else
            {
                poco_warning(_logger, "keys.txt has your own changes from version 2: kept. The new keys (playlists, auto-cycle mode) "
                                      "get their defaults. Delete it to get the whole new map.");
            }
        }
        else if (text.find(V2_MARK) == std::string::npos && text.find(V3_MARK) == std::string::npos)
        {
            // An older keys.txt. If it is exactly what the app wrote, replace it; if it has changes, keep it (the
            // keys it does not name get the new defaults) and say so.
            std::map<std::string, std::string> kv;
            std::istringstream in(text);
            ReadKV(in, kv);
            bool unchanged = kv.size() == sizeof(V1_KEYS) / sizeof(V1_KEYS[0]);
            for (auto& p : V1_KEYS)
            {
                unchanged = unchanged && kv.count(p[0]) && Lower(kv[p[0]]) == Lower(p[1]);
            }
            if (unchanged)
            {
                Poco::File(keysPath).renameTo(keysPath + ".v1");
                poco_information(_logger, "keys.txt: replaced the old default keys with this version's map (the old file is keys.txt.v1)");
            }
            else
            {
                poco_warning(_logger, "keys.txt has your own changes from before version 2: kept. Keys it does not name get the new "
                                      "defaults. Delete it to get the whole new map.");
            }
        }
    }
    if (!Poco::File(keysPath).exists())
    {
        std::ofstream f(keysPath);
        f << DEFAULT_KEYS << LOOKS_KEYS_BLOCK;
    }
    else
    {
        // keys version 4 added the tempo keys: a keys.txt that names none of them gets them at its end (so they can be
        // changed there); one that names any of them is left alone
        std::map<std::string, std::string> have;
        std::ifstream in(keysPath);
        ReadKV(in, have);
        bool any = false;
        for (auto* a : TEMPO_ACTIONS) any = any || have.count(a);
        if (!any)
        {
            std::ofstream f(keysPath, std::ios::app);
            f << TEMPO_KEYS_BLOCK;
            poco_information(_logger, "keys.txt: added the tempo keys (J, Shift+J, K, Shift+K, -, =, Shift+-, Shift+=, U, O) at its end");
        }
        // keys version 5: the mood keys, the same way
        any = false;
        for (auto* a : MOOD_ACTIONS) any = any || have.count(a);
        if (!any)
        {
            std::ofstream f(keysPath, std::ios::app);
            f << MOOD_KEYS_BLOCK;
            poco_information(_logger, "keys.txt: added the mood keys (Shift+[, Shift+], \\, Shift+\\, `, Shift+`) at its end");
        }
        // keys version 6: the BACK layer's keys, the same way
        any = false;
        for (auto* a : BACK_ACTIONS) any = any || have.count(a);
        if (!any)
        {
            std::ofstream f(keysPath, std::ios::app);
            f << BACK_KEYS_BLOCK;
            poco_information(_logger, "keys.txt: added the back layer's keys (Left, Right, Shift+Left, Shift+Right, L, Shift+L, Shift+Up, Shift+Down) at its end");
        }
        // keys version 7: the encounter keys, the same way
        any = false;
        for (auto* a : ENCOUNTER_ACTIONS) any = any || have.count(a);
        if (!any)
        {
            std::ofstream f(keysPath, std::ios::app);
            f << ENCOUNTER_KEYS_BLOCK;
            poco_information(_logger, "keys.txt: added the encounter keys (Shift+R, Shift+T) at its end");
        }
        // keys version 8: the random-row keys, the same way
        any = false;
        for (auto* a : RANDOM_ROW_ACTIONS) any = any || have.count(a);
        if (!any)
        {
            std::ofstream f(keysPath, std::ios::app);
            f << RANDOM_ROW_KEYS_BLOCK;
            poco_information(_logger, "keys.txt: added the random-row keys (Y, Shift+Y) at its end");
        }
        // keys version 9: the looks (the editor and browser, previous, love, never, the key card, the walk), the same way
        any = false;
        for (auto* a : LOOK_ACTIONS) any = any || have.count(a);
        if (!any && !have.count("key_card"))
        {
            std::ofstream f(keysPath, std::ios::app);
            f << LOOKS_KEYS_BLOCK;
            poco_information(_logger, "keys.txt: added the look keys (Shift+H, Shift+Backspace, Shift+Return, Shift+N, Shift+I, Shift+O, Shift+P, "
                                      "Shift+U, and the editor's own) at its end");
        }
        // keys version 10: the beat gate's keys, the same way
        any = false;
        for (auto* a : GATE_ACTIONS) any = any || have.count(a);
        if (!any)
        {
            std::ofstream f(keysPath, std::ios::app);
            f << GATE_KEYS_BLOCK;
            poco_information(_logger, "keys.txt: added the beat gate's keys (Shift+V, Shift+') at its end");
        }
    }
    std::map<std::string, std::string> kv;
    {
        std::istringstream d(std::string(DEFAULT_KEYS) + LOOKS_KEYS_BLOCK);
        ReadKV(d, kv);
        std::ifstream f(keysPath);
        ReadKV(f, fileKv);
        for (auto& p : fileKv) kv[p.first] = p.second;
        for (auto& r : V2_RENAMED)
        {
            if (fileKv.count(r[0]) && !fileKv.count(r[1])) kv[r[1]] = fileKv[r[0]];
            kv.erase(r[0]);
        }
    }
    _keys.clear();
    _keyText = kv;
    for (auto& p : kv)
    {
        std::istringstream ks(p.second);
        std::string k;
        while (ks >> k)
        {
            KeySpec spec;
            std::string name = k;
            if (Lower(name).rfind("shift+", 0) == 0 && name.size() > 6)
            {
                spec.shift = true;
                name = name.substr(6);
            }
            spec.sym = SDL_GetKeyFromName(name.c_str());
            if (spec.sym == SDLK_UNKNOWN)
            {
                poco_warning_f2(_logger, "keys.txt: %s = %s: no such key", p.first, k);
                continue;
            }
            _keys[p.first].push_back(spec);
        }
    }
    // Clashes: two actions on one key in the same place, or one of ours on projectM's own outside the lab.
    auto labs = LabActions();
    std::vector<std::string> inLab = GLOBAL_ACTIONS;
    inLab.insert(inLab.end(), labs.begin(), labs.end());
    std::map<std::pair<SDL_Keycode, bool>, std::string> seen;
    for (auto& a : inLab)
    {
        for (auto& s : _keys[a])
        {
            auto key = std::make_pair(s.sym, s.shift);
            if (seen.count(key))
            {
                poco_warning_f3(_logger, "keys.txt: %s and %s are both on %s (in the lab the first wins)", seen[key], a, _keyText[a]);
            }
            else
            {
                seen[key] = a;
            }
        }
    }
    for (auto& a : GLOBAL_ACTIONS)
    {
        for (auto& s : _keys[a])
        {
            if (IsOriginalKey(s.sym) && !s.shift)
            {
                poco_warning_f2(_logger, "keys.txt: %s = %s is one of projectM's own keys, so it keeps projectM's meaning outside the lab.",
                                a, _keyText[a]);
            }
        }
    }
}

std::string MixerLab::KeyName(const std::string& action) const
{
    auto i = _keyText.find(action);
    if (i == _keyText.end()) return "";
    std::istringstream ks(i->second);
    std::string first;
    ks >> first;
    return Pretty(first);
}

std::string MixerLab::KeyNames(const std::string& action) const
{
    auto i = _keyText.find(action);
    return i == _keyText.end() ? "" : Pretty(i->second);
}

bool MixerLab::KeyIs(const SDL_Keysym& key, const std::string& action, bool exactShift) const
{
    auto i = _keys.find(action);
    if (i == _keys.end())
    {
        return false;
    }
    // The key without modifiers (Shift+1 is still 1), and keypad digits count as the number-row digits.
    SDL_Keycode sym = key.sym;
    SDL_Keycode plain = SDL_GetKeyFromScancode(key.scancode);
    if (plain != SDLK_UNKNOWN && (key.mod & KMOD_SHIFT)) sym = plain;
    if (sym >= 'A' && sym <= 'Z') sym += 'a' - 'A';
    if (sym >= SDLK_KP_1 && sym <= SDLK_KP_9) sym = SDLK_1 + (sym - SDLK_KP_1);
    else if (sym == SDLK_KP_0) sym = SDLK_0;
    else if (sym == SDLK_KP_ENTER) sym = SDLK_RETURN;
    bool shift = (key.mod & KMOD_SHIFT) != 0;
    for (auto& s : i->second)
    {
        if (s.sym == sym && (s.shift == shift || (!exactShift && !s.shift)))
        {
            return true;
        }
    }
    return false;
}

std::string MixerLab::FindAction(const SDL_Keysym& key, const std::vector<std::string>& actions) const
{
    for (auto& a : actions)
    {
        if (KeyIs(key, a, true)) return a;
    }
    if (key.mod & KMOD_SHIFT) // Shift+X with nothing on it: X (Shift+Space still drops)
    {
        for (auto& a : actions)
        {
            if (KeyIs(key, a, false)) return a;
        }
    }
    return "";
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

    std::string action;
    if (_on && _led.open)
    {
        // the look editor is open: its own keys first (arrows, Space, A N I, P, Z, Return, Tab...). A Shift key that is
        // not the editor's falls back to the editor's unshifted one only when no other key of ours is on it (Shift+I
        // stays the key card). Held arrows repeat.
        std::string ea;
        for (auto& a : EDITOR_ACTIONS)
            if (ea.empty() && KeyIs(k, a, true)) ea = a;
        if (ea.empty() && (k.mod & KMOD_SHIFT))
        {
            bool other = false;
            auto labs = LabActions();
            for (auto& a : labs) other = other || KeyIs(k, a, true);
            for (auto& a : GLOBAL_ACTIONS) other = other || KeyIs(k, a, true);
            for (auto& a : EDITOR_ACTIONS)
                if (!other && ea.empty() && KeyIs(k, a, false)) ea = a;
        }
        if (!ea.empty())
        {
            if (event.repeat && ea != "ed_up" && ea != "ed_down" && ea != "ed_left" && ea != "ed_right") return true;
            if (EditorKey(ea)) return true;
        }
    }
    if (_on)
    {
        // in the lab: the panel and lab keys first, then the lab's own, then the rest of ours. A key as it is written
        // (Shift+] for more) wins over a Shift fallback (Shift+X with nothing on it is X), wherever each is.
        std::vector<std::string> all = {"hud", "peek", "lab", "toasts"};
        auto labs = LabActions();
        all.insert(all.end(), labs.begin(), labs.end());
        all.insert(all.end(), GLOBAL_ACTIONS.begin(), GLOBAL_ACTIONS.end());
        action = FindAction(k, all);
    }
    else if (!IsOriginalKey(k.sym)) // outside the lab projectM's own keys (and their Shift versions) stay projectM's
    {
        std::vector<std::string> outside = GLOBAL_ACTIONS;
        outside.insert(outside.end(), PLAYLIST_ACTIONS.begin(), PLAYLIST_ACTIONS.end());
        action = FindAction(k, outside);
    }
    if (action.empty())
    {
        return false;
    }
    if (event.repeat)
    {
        return true; // held down: ours fire once, and the key never reaches projectM's handler
    }
    DoAction(action, (k.mod & KMOD_SHIFT) != 0);
    return true;
}

void MixerLab::KeyUp(const SDL_KeyboardEvent& event)
{
    const SDL_Keysym& k = event.keysym;
    if (_holdHeld && KeyIs(k, "look_hold", false))
    {
        _holdHeld = false;
        if (_frozen && Now() - _holdDownAt > 0.35)
        {
            // held down: the look was held while the key was; let go
            DoAction("look_hold", false);
        }
    }
    if (!_peeking)
    {
        return;
    }
    bool hud = KeyIs(k, "hud", false), peek = KeyIs(k, "peek", false);
    if ((hud && Now() - _hudDownAt > 0.35) || peek)
    {
        _hudOn = false; // held: it was a peek
    }
    if (hud || peek)
    {
        _peeking = false;
    }
}

void MixerLab::DoAction(const std::string& action, bool shift)
{
    auto& app = Poco::Util::Application::instance();
    auto& notifications = Poco::NotificationCenter::defaultCenter();
    using Action = PlaybackControlNotification::Action;

    if (action == "hud" || action == "peek")
    {
        if (!_hudOn)
        {
            _hudOn = true;
            _peeking = true;
            _hudDownAt = action == "peek" ? -100 : Now();
        }
        else if (action == "hud")
        {
            _hudOn = false;
            _peeking = false;
        }
        return;
    }
    if (action == "toasts")
    {
        _toastsOn = !_toastsOn;
        Toast("TOASTS", _toastsOn ? "on" : "off", true);
        return;
    }
    if (action == "lab") { ToggleLab(); return; }
    if (action == "fullscreen") { app.getSubsystem<SDLRenderingWindow>().ToggleFullscreen(); return; }
    if (action == "audio_next")
    {
        auto& audio = app.getSubsystem<AudioCapture>();
        audio.NextAudioDevice();
        Toast("AUDIO", audio.AudioDeviceName());
        return;
    }
    if (action.rfind("playlist", 0) == 0) { PlaylistAction(action); return; }
    for (auto* a : TEMPO_ACTIONS)
        if (action == a) { TempoAction(action); return; }
    for (auto* a : MOOD_ACTIONS)
        if (action == a) { MoodAction(action); return; }
    for (auto* a : GATE_ACTIONS)
        if (action == a) { GateAction(action); return; }
    if (action == "lock") { notifications.postNotification(new PlaybackControlNotification(Action::TogglePresetLocked)); return; }
    if (action == "next_preset") { notifications.postNotification(new PlaybackControlNotification(Action::NextPreset, shift)); return; }
    if (action == "prev_preset") { notifications.postNotification(new PlaybackControlNotification(Action::PreviousPreset, shift)); return; }
    if (action == "random_row_next")
    {
        // the highlight to the next row; the toast says what it is and how to flip it
        _rowCursor = (_rowCursor + 1) % kSlots;
        Toast("RANDOM", std::string(SLOT_TITLE[_rowCursor]) + (_rollRow[_rowCursor] ? " on" : " locked") + "   (" +
                            KeyName("random_row_toggle") + (_rollRow[_rowCursor] ? ": lock it)" : ": random again)"));
        return;
    }
    if (action == "random_row_toggle") { SetRow(_rowCursor, !_rollRow[_rowCursor], true); return; }
    if (action == "key_card")
    {
        _keyCard = !_keyCard;
        Toast("KEYS", _keyCard ? "the card is on screen (" + KeyName("key_card") + " again: off)" : "card off");
        return;
    }

    if (!_on)
    {
        EnterLab(); // the menu's and the panel's lab items start the lab
        if (!_on) return;
    }
    static const std::pair<const char*, int> steps[] = {{"source", kSource}, {"motion", kMotion}, {"look", kLook}, {"palette", kPalette},
                                                        {"back", kBack}, {"backstyle", kBackStyle}};
    for (auto& st : steps)
    {
        std::string p = st.first;
        if (action == p + "_prev") { Step(st.second, -1, false); return; }
        if (action == p + "_next") { Step(st.second, +1, false); return; }
        if (action == p + "_jump_prev") { Step(st.second, -1, true); return; }
        if (action == p + "_jump_next") { Step(st.second, +1, true); return; }
    }
    if (action == "back_swap") { Step(kBackSwap, +1, false); return; }
    if (action == "back_colour") { Step(kBackPal, +1, false); return; }
    if (action == "switch_next") { MoveCursor(+1); return; }
    if (action == "switch_prev") { MoveCursor(-1); return; }
    if (action == "switch_flip")
    {
        int ng = static_cast<int>(_parts[kGeom].size());
        if (_cursor < ng) TogglePart(kGeom, _cursor);
        else if (_cursor - ng < static_cast<int>(_parts[kPost].size())) TogglePart(kPost, _cursor - ng);
        return;
    }
    if (action.rfind("geom_", 0) == 0)
    {
        int i = atoi(action.c_str() + 5) - 1;
        if (i >= 0 && i < static_cast<int>(_parts[kGeom].size())) TogglePart(kGeom, i);
        return;
    }
    if (action.rfind("post_", 0) == 0)
    {
        int i = atoi(action.c_str() + 5) - 1;
        if (i >= 0 && i < static_cast<int>(_parts[kPost].size())) TogglePart(kPost, i);
        return;
    }
    if (action.rfind("group_", 0) == 0 && isdigit(static_cast<unsigned char>(action[6])))
    {
        int g = atoi(action.c_str() + 6) - 1;
        if (g < static_cast<int>(_groups.size())) ToggleGroup(g);
        else Toast("SET", "no group " + std::to_string(g + 1) + " (mixer_groups.txt has " + std::to_string(_groups.size()) + ")");
        return;
    }
    if (action == "random")
    {
        // smart auto-cycle: R soon after the picture changed by itself counts against what was on screen
        if (Now() - _sm.autoAt < 20.0)
        {
            ScoreMark(0.1, 3.0, "R within 20 s of an automatic change");
            _sm.autoAt = -100; // once: R's own pick is not automatic, a second R does not count against it
        }
        Pick(false);
        return;
    }
    if (action == "smart_cycle") { SetSmart(!SmartOn(), "the panel"); return; }
    if (action == "look_editor")
    {
        if (_led.open)
        {
            if (_led.dirty)
            {
                _led.confirm = 2;
                Toast("LOOK EDITOR", "unsaved changes: " + KeyName("ed_enter") + " closes without saving, any other key keeps editing (or SAVE)");
            }
            else CloseEditor(true);
            return;
        }
        int g = LookInForce();
        OpenEditor(g >= 0 ? _groups[g].name : std::string(), g < 0); // the look playing, else what is on screen
        return;
    }
    if (action == "combo_back") { PreviousCombo(); return; }
    if (action == "love") { LoveNow(); return; }
    if (action == "never") { NeverNow(); return; }
    if (action == "walk") { WalkToggle(!_walkOn, "the key"); return; }
    if (action == "walk_next" || action == "walk_stay")
    {
        if (!_walkOn)
        {
            Toast("WALK", "the walk is off (" + KeyName("walk") + " turns it on)");
            return;
        }
        if (action == "walk_next")
        {
            _walkNowKey = _walkDue = true;
            _walkDueBars = _barStarts;
            Toast("WALK", "next look on the next bar: " + (_walkNext.empty() ? std::string("(choosing)") : _walkNext));
        }
        else
        {
            _walkDwell = std::max(_walkDwell, _walkElapsed) + 180.0;
            _walkDue = _walkNowKey = false;
            Toast("WALK", "staying with " + _walkLook + ": next in " + Clock(_walkDwell - _walkElapsed));
            poco_information(_logger, "walk: stay here, the dwell is now " + Clock(_walkDwell));
        }
        return;
    }
    if (action == "encounter_now" || action == "callback_now") { EncounterAction(action); return; }
    if (action == "auto")
    {
        _autoCycle = !_autoCycle;
        _lastAuto = Now();
        _autoDropCount = 0;
        Toast("AUTO", _autoCycle ? "on, " + AutoText() + (ActiveGroups().empty() ? "" : "  " + SetText()) : "off");
        return;
    }
    if (action == "auto_mode") { CycleAutoMode(); return; }
    if (action == "drop") { _dropPulse = true; return; }
    if (action == "save")
    {
        std::string path = _mixer.substr(0, _mixer.find_last_of('/')) + "/saved_mixes.txt";
        std::ofstream f(path, std::ios::app);
        f << Combo2Text() << "\n";
        poco_information(_logger, "Saved: " + Combo2Text());
        Toast("SAVED", Label(kSource, _c.sel[kSource]) + " / " + Label(kMotion, _c.sel[kMotion]) + " / " + Label(kLook, _c.sel[kLook]));
        return;
    }
    if (action == "set_clear") { ClearSet(); return; }
    if (action == "group_solo_prev") { SoloGroup(-1); return; }
    if (action == "group_solo_next") { SoloGroup(+1); return; }
    if (action == "group_save") { OpenEditor("", true); return; } // G: the look editor, ticked with what is on screen (30 Nov)
    if (action == "group_add") { AddPartToGroup(); return; }
    if (action == "set_prev") { RecallSet(-1); return; }
    if (action == "set_next") { RecallSet(+1); return; }
    if (action == "set_save") { SaveSetAsNamed(); return; }
}

// ------------------------------------------------------------------------------------------ mixer.py and its files

bool MixerLab::LabStale() const
{
    // What lab.json said it was made from (read by LoadManifest), against the files now: a few stat() calls.
    if (_manifestStamp.empty() || MTime(_labDir + "/lab.json") != _manifestStamp)
    {
        return true;
    }
    if (TearStale()) return true; // made with another Tears and Cuts amount
    for (auto& in : _inputs)
    {
        if (MTime(in.first) != in.second) return true;
    }
    std::vector<std::string> now;
    if (DIR* d = opendir(_partsDir.c_str()))
    {
        while (auto* e = readdir(d))
        {
            std::string n = e->d_name;
            if (n.size() > 3 && n.substr(n.size() - 3) == ".py" && n[0] != '_' && n[0] != '.') now.push_back(n);
        }
        closedir(d);
    }
    std::sort(now.begin(), now.end());
    if (now != _partsFiles) return true; // a parts file added or removed
    for (auto& l : _labs)
    {
        if (MTime(_labDir + "/" + l.file).empty()) return true;
    }
    return false;
}

bool MixerLab::LoadManifest()
{
    std::string stamp = MTime(_labDir + "/lab.json");
    std::string text = ReadFile(_labDir + "/lab.json");
    _manifestStamp.clear();
    // what is selected now, by name, so a rebuild with more parts keeps it
    std::string keep[kSlots];
    std::vector<std::string> keepOn[kSlots];
    for (int s = 0; s < kSlots; s++)
    {
        if (IsPick(s))
        {
            if (_c.sel[s] < static_cast<int>(_parts[s].size())) keep[s] = _parts[s][_c.sel[s]].name;
        }
        else
        {
            for (size_t i = 0; i < _parts[s].size(); i++)
                if (_c.on[s] >> i & 1ull) keepOn[s].push_back(_parts[s][i].name);
        }
    }
    try
    {
        Poco::JSON::Parser parser;
        auto root = parser.parse(text).extract<Poco::JSON::Object::Ptr>();
        auto slots = root->getObject("slots");
        std::vector<Part> parts[kSlots];
        std::map<std::string, int> index[kSlots];
        for (int s = 0; s < kSlots; s++)
        {
            auto arr = slots->getArray(SLOT_JSON[s]);
            if (!arr && IsBackSlot(s)) // a lab.json from before the back layer: only "none" (and the first of each)
            {
                Part p;
                p.name = p.label = s == kBack ? "none" : "-";
                index[s][p.name] = 0;
                parts[s].push_back(p);
                continue;
            }
            if (!arr) throw std::runtime_error(std::string("no ") + SLOT_JSON[s]);
            for (size_t i = 0; i < arr->size(); i++)
            {
                auto o = arr->getObject(static_cast<unsigned>(i));
                Part p;
                p.name = o->getValue<std::string>("name");
                p.label = o->optValue<std::string>("label", p.name);
                p.about = o->optValue<std::string>("about", "");
                p.origin = o->optValue<std::string>("origin", "");
                p.family = Lower(Trim(p.origin.substr(0, p.origin.find(','))));
                if (auto st = o->getArray("stops"))
                {
                    for (size_t j = 0; j < st->size(); j++)
                    {
                        auto c = st->getArray(static_cast<unsigned>(j));
                        p.stops.push_back({c->getElement<float>(0), c->getElement<float>(1), c->getElement<float>(2)});
                    }
                }
                p.steps = o->optValue<bool>("steps", false);
                p.cost = o->optValue<double>("cost", 0.0);
                p.foldMult = o->optValue<double>("fold_mult", 0.0);
                index[s][p.name] = static_cast<int>(parts[s].size());
                parts[s].push_back(p);
            }
        }
        for (int s = 0; s < kSlots; s++) // requires: {"geoms": ["tape"]}
        {
            auto arr = slots->getArray(SLOT_JSON[s]);
            for (size_t i = 0; arr && i < arr->size(); i++)
            {
                auto req = arr->getObject(static_cast<unsigned>(i))->getObject("requires");
                if (!req) continue;
                for (auto& rs : req->getNames())
                {
                    int slot = -1;
                    for (int t = 0; t < kSlots; t++) if (rs == SLOT_JSON[t]) slot = t;
                    auto names = req->getArray(rs);
                    for (size_t j = 0; slot >= 0 && names && j < names->size(); j++)
                    {
                        auto it = index[slot].find(names->getElement<std::string>(static_cast<unsigned>(j)));
                        if (it != index[slot].end()) parts[s][i].requires.emplace_back(slot, it->second);
                    }
                }
            }
        }
        std::vector<Lab> labs;
        auto la = root->getArray("labs");
        for (size_t i = 0; i < la->size(); i++)
        {
            auto o = la->getObject(static_cast<unsigned>(i));
            Lab lab;
            lab.file = o->getValue<std::string>("file");
            for (int s = 0; s < kSlots; s++)
            {
                lab.has[s].assign(parts[s].size(), 0);
                auto names = o->getArray(SLOT_JSON[s]);
                if (!names && IsBackSlot(s) && !lab.has[s].empty()) lab.has[s][0] = 1; // from before the back layer
                for (size_t j = 0; names && j < names->size(); j++)
                {
                    auto it = index[s].find(names->getElement<std::string>(static_cast<unsigned>(j)));
                    if (it != index[s].end()) lab.has[s][it->second] = 1;
                }
            }
            labs.push_back(lab);
        }
        if (root->optValue<int>("format", 0) != 2 || root->optValue<std::string>("mixer", "") != _mixer)
        {
            throw std::runtime_error("made by another mixer.py, or an older one");
        }
        std::vector<std::pair<std::string, std::string>> inputs;
        auto ia = root->getArray("inputs");
        for (size_t i = 0; i < ia->size(); i++)
        {
            auto in = ia->getObject(static_cast<unsigned>(i));
            inputs.emplace_back(in->getValue<std::string>("path"), in->getValue<std::string>("mtime_ns"));
        }
        std::vector<std::string> partsFiles;
        auto pf = root->getArray("parts_files");
        for (size_t i = 0; i < pf->size(); i++) partsFiles.push_back(pf->getElement<std::string>(static_cast<unsigned>(i)));
        _inputs = inputs;
        _partsFiles = partsFiles;
        _partsDir = root->getValue<std::string>("parts_dir");
        if (parts[kGeom].size() > 48 || parts[kPost].size() > 48)
        {
            Note("Mixer Lab: more than 48 folds or posts; only the first 48 can be switched");
        }
        for (int s = 0; s < kSlots; s++) _parts[s] = parts[s];
        _labs = labs;
        _labCostBudget = root->optValue<double>("cost_budget", 0.0);
        _labTear = root->optValue<double>("tear_amount", 0.35); // (a lab.json from before the setting: mixer.py's 0.35)
        _config->setDouble("labTearAmount", _labTear); // the specialiser makes its presets with it too, not the setting
        _manifestStamp = stamp;
    }
    catch (const std::exception& e)
    {
        poco_error_f1(_logger, "lab.json: %s", std::string(e.what()));
        _ready = false;
        return false;
    }
    for (int s = 0; s < kSlots; s++)
    {
        if (IsPick(s))
        {
            _c.sel[s] = 0;
            for (size_t i = 0; i < _parts[s].size(); i++)
                if (_parts[s][i].name == keep[s]) _c.sel[s] = static_cast<int>(i);
        }
        else
        {
            _c.on[s] = 0;
            for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
                if (std::find(keepOn[s].begin(), keepOn[s].end(), _parts[s][i].name) != keepOn[s].end()) _c.on[s] |= 1ull << i;
        }
    }
    // the lab preset on screen stays loaded if its file did not change; otherwise it is loaded again when needed
    int stillLoaded = -1;
    for (size_t i = 0; i < _labs.size(); i++)
        if (_labs[i].file == _loadedFile && MTime(_labDir + "/" + _loadedFile) == _loadedStamp) stillLoaded = static_cast<int>(i);
    _loadedLab = _on ? stillLoaded : -1;
    for (auto& g : _groups) // until the groups are read again against the new parts
    {
        for (int s = 0; s < kSlots; s++)
        {
            g.slots[s].allowed.resize(_parts[s].size(), 0);
            g.slots[s].always.resize(_parts[s].size(), 0);
        }
    }
    if (_groupsStamp.size()) StartGroupsReload();
    _ready = !_parts[kSource].empty() && !_labs.empty();
    poco_information(_logger, Poco::format("lab: %z sources, %z motions, %z geoms, %z looks, %z posts, %z backs in %z lab presets (%s)",
                                           _parts[kSource].size(), _parts[kMotion].size(), _parts[kGeom].size(),
                                           _parts[kLook].size(), _parts[kPost].size(), _parts[kBack].size(), _labs.size(), _labDir));
    return _ready;
}

void MixerLab::RebuildLab(bool wait)
{
    // Tears and Cuts goes to mixer.py as BOG_TEAR_AMOUNT (its TEAR_AMOUNT; lab.json says which amount it used)
    char tear[48];
    const double asked = TearTarget();
    snprintf(tear, sizeof(tear), "BOG_TEAR_AMOUNT=%.3f ", asked);
    std::string cmd = std::string(tear) + Shell(_python) + " " + Shell(_mixer) + " --lab-all " + Shell(_labDir) + " 2>&1";
    if (!wait)
    {
        if (!_labJob.valid())
        {
            poco_information(_logger, "lab: mixer.py, its parts or Tears and Cuts (" + TearName(asked) +
                                          ") changed, making the lab presets again");
            _labJobTear = asked;
            _labJob = std::async(std::launch::async, [cmd]() { return Run(cmd); });
        }
        return;
    }
    const bool running = _labJob.valid();
    if (!running) poco_information(_logger, "lab: making the lab presets (Tears and Cuts " + TearName(asked) + "), waiting for mixer.py");
    const double was = running ? _labJobTear : asked;
    std::pair<int, std::string> r = running ? _labJob.get() : Run(cmd);
    _labJobTear = -1.0;
    if (r.first != 0)
    {
        poco_error_f1(_logger, "mixer.py --lab-all failed:\n%s", r.second);
        Note("Mixer Lab: mixer.py --lab-all failed (see the log)");
        LoadManifest();
        return;
    }
    LabMade(was);
}

void MixerLab::LabMade(double asked)
{
    // After a good --lab-all: remember what it was asked for, so a mixer.py that does not hand the amount back (an
    // older one, ignoring BOG_TEAR_AMOUNT) is not asked again and again; say so once.
    _labAskedTear = asked;
    LoadManifest();
    if (std::fabs(_labTear - asked) > 0.0005 && !_tearIgnoredLogged)
    {
        _tearIgnoredLogged = true;
        poco_warning(_logger, "tears and cuts: mixer.py was asked for " + Fmt(asked) + " but lab.json says " + Fmt(_labTear) +
                                  " (an older mixer.py? " + _mixer + "); not asking again");
        Note("Tears and Cuts: mixer.py did not use the amount (see the log)");
    }
}

double MixerLab::TearTarget() const
{
    return _tearTarget >= 0 ? _tearTarget : TearAmount();
}

bool MixerLab::TearStale() const
{
    const double want = TearTarget();
    if (std::fabs(_labTear - want) <= 0.0005) return false;
    if (_labAskedTear >= 0 && std::fabs(_labAskedTear - want) <= 0.0005) return false; // asked already; mixer.py gave another
    return true;
}

double MixerLab::TearAmount() const
{
    const double v = _config->getDouble("tearAmount", 0.35);
    return v != v ? 0.35 : std::max(0.0, std::min(1.0, v));
}

void MixerLab::SetTear(double amount, const std::string& from)
{
    // Tears and Cuts: kept in the settings file, never a remake now. Every lab preset has the amount in its shader
    // text, so a remake makes every one of them cold again (seconds of frozen picture at each first load). It applies
    // the next time the lab starts: the next launch, or the lab turned on (EnterLab), through LabStale().
    amount = amount != amount ? 0.35 : std::max(0.0, std::min(1.0, amount));
    _config->setDouble("tearAmount", amount);
    SaveSetting("tearAmount", Fmt(amount));
    if (!_on)
    {
        _tearTarget = amount; // the lab is off: made now in the background, so its next start does not wait for mixer.py
        if (TearStale()) RebuildLab(false);
    }
    const bool now = std::fabs(TearTarget() - amount) <= 0.0005;
    poco_information(_logger, "tears and cuts: " + TearName(amount) + " (" + Fmt(amount) + ", " + from + ")" +
                                  (now ? "" : "; the lab presets keep " + TearName(TearTarget()) + " until the lab starts again"));
    Toast("TEARS", TearName(amount) + (now ? (TearStale() ? ": the lab presets are made with it when the lab starts" : ": the lab presets have it")
                                           : ": next time the lab starts (now " + TearName(TearTarget()) + ")"));
}

bool MixerLab::EnsureParts()
{
    if (_labJob.valid())
    {
        if (_ready) return true; // never wait on the render thread: the presets there now are drawn until it is done
        RebuildLab(true); // no lab presets at all yet: nothing else to draw
    }
    if (MTime(_labDir + "/lab.json") != _manifestStamp)
    {
        LoadManifest(); // made again outside the app (mixer.py --lab-all by hand)
    }
    if (LabStale())
    {
        RebuildLab(true);
    }
    return _ready;
}

void MixerLab::StartGroupsReload()
{
    if (_groupsJob.valid())
    {
        _groupsReloadAgain = true;
        return;
    }
    _groupsStamp = MTime(_groupsFile) + "/" + MTime(_setsFile) + "/" + MTime(_encountersFile) + "/" + MTime(_labDir + "/lab.json");
    std::string cmd = Shell(_python) + " " + Shell(_mixer) + " --groups-json";
    _groupsJob = std::async(std::launch::async, [cmd]() { return Run(cmd); });
}

void MixerLab::ApplyGroupsJson(const std::string& json)
{
    std::set<std::string> wasOn;
    for (size_t g = 0; g < _groups.size(); g++)
        if (g < _groupOn.size() && _groupOn[g]) wasOn.insert(Lower(_groups[g].name));
    std::string shown = _shownGroup >= 0 && _shownGroup < static_cast<int>(_groups.size()) ? _groups[_shownGroup].name : "";
    std::string target = _targetGroup >= 0 && _targetGroup < static_cast<int>(_groups.size()) ? _groups[_targetGroup].name : "";
    std::string recalled = _recalledSet >= 0 && _recalledSet < static_cast<int>(_sets.size()) ? _sets[_recalledSet].name : "";
    try
    {
        Poco::JSON::Parser parser;
        auto root = parser.parse(json).extract<Poco::JSON::Object::Ptr>();
        std::vector<Group> groups;
        auto ga = root->getArray("groups");
        for (size_t i = 0; i < ga->size(); i++)
        {
            auto o = ga->getObject(static_cast<unsigned>(i));
            Group g;
            g.name = o->getValue<std::string>("name");
            g.text = o->getValue<std::string>("text");
            g.line = o->getValue<int>("line");
            LoadSpecs(o->getObject("slots"), g);
            g.moods = MoodsOf(o);
            // the look's rhythm and neighbours (mixer_looks.py)
            if (o->has("rhythm") && !o->isNull("rhythm"))
            {
                auto r = o->getObject("rhythm");
                Rhythm& rh = g.rhythm;
                rh.on = true;
                rh.preset = r->optValue<std::string>("preset", "");
                std::string pace = r->optValue<std::string>("pace", "bar"), size = r->optValue<std::string>("size", "1");
                for (int k = 0; k < 7; k++)
                    if (pace == RHYTHM_PACES[k]) rh.pace = k;
                rh.size = size == "all" ? 4 : std::max(1, std::min(3, atoi(size.c_str())));
                auto mv = r->getArray("movers");
                for (size_t j = 0; mv && j < mv->size(); j++)
                    for (int s = 0; s < kSlots; s++)
                        if (mv->getElement<std::string>(static_cast<unsigned>(j)) == SLOT_GROUPKEY[s]) rh.movers[s] = true;
                auto ac = r->getArray("accents");
                for (size_t j = 0; ac && j < ac->size(); j++)
                {
                    std::string a = ac->getElement<std::string>(static_cast<unsigned>(j));
                    if (a.rfind("drop:", 0) == 0) rh.drop = a.substr(5);
                    else if (a == "bar1:fold") rh.bar1Fold = true;
                    else if (a == "last:stutter") rh.lastStutter = true;
                }
                rh.energy = r->optValue<bool>("energy", true);
                if (auto raw = r->getObject("raw"))
                    for (auto& kv : *raw) rh.raw[kv.first] = kv.second.toString();
            }
            for (const char* key : {"near", "near_block"})
            {
                auto a = o->has(key) && !o->isNull(key) ? o->getArray(key) : nullptr;
                for (size_t j = 0; a && j < a->size(); j++)
                    (std::string(key) == "near" ? g.nearNames : g.nearBlock).push_back(a->getElement<std::string>(static_cast<unsigned>(j)));
            }
            g.search = Lower(g.name + " " + g.text);
            for (int s = 0; s < kSlots; s++)
                for (size_t k = 0; k < g.slots[s].allowed.size(); k++)
                    if (g.slots[s].allowed[k] || g.slots[s].always[k]) g.search += " " + Lower(_parts[s][k].label);
            groups.push_back(g);
        }
        // the encounters (mixer_encounters.txt): each is a group's slots (who = the source, where = the back, how = the
        // back's style, swap and colour, and any others it names), its moods and its weight
        std::vector<Encounter> encounters;
        auto ea = root->has("encounters") ? root->getArray("encounters") : nullptr;
        for (size_t i = 0; ea && i < ea->size(); i++)
        {
            auto o = ea->getObject(static_cast<unsigned>(i));
            Encounter e;
            e.g.name = o->getValue<std::string>("name");
            e.g.text = o->getValue<std::string>("text");
            e.g.line = o->getValue<int>("line");
            e.weight = o->optValue<double>("weight", 1.0);
            LoadSpecs(o->getObject("slots"), e.g);
            e.g.moods = MoodsOf(o);
            bool who = false, where = false;
            for (char a : e.g.slots[kSource].allowed) who = who || a;
            for (char a : e.g.slots[kBack].allowed) where = where || a;
            if (who && where) encounters.push_back(e);
        }
        if (root->has("encounters_file")) _encountersFile = root->getValue<std::string>("encounters_file");
        std::vector<NamedSet> sets;
        auto sa = root->getArray("sets");
        for (size_t i = 0; i < sa->size(); i++)
        {
            auto o = sa->getObject(static_cast<unsigned>(i));
            NamedSet ns;
            ns.name = o->getValue<std::string>("name");
            ns.text = o->getValue<std::string>("text");
            ns.line = o->getValue<int>("line");
            auto names = o->getArray("groups");
            for (size_t j = 0; j < names->size(); j++) ns.groups.push_back(names->getElement<std::string>(static_cast<unsigned>(j)));
            if (!o->isNull("auto"))
            {
                ns.hasAuto = true;
                ns.autoSeconds = o->getValue<double>("auto");
            }
            if (o->has("auto_drops") && !o->isNull("auto_drops"))
            {
                ns.hasAuto = true;
                ns.autoDrops = o->getValue<int>("auto_drops");
            }
            if (o->has("auto_bars") && !o->isNull("auto_bars"))
            {
                ns.hasAuto = true;
                ns.autoBars = o->getValue<int>("auto_bars");
            }
            ns.moods = MoodsOf(o);
            sets.push_back(ns);
        }
        std::vector<std::string> problems;
        auto pa = root->getArray("problems");
        for (size_t i = 0; i < pa->size(); i++) problems.push_back(pa->getElement<std::string>(static_cast<unsigned>(i)));
        _groups = groups;
        _sets = sets;
        if (encounters.size() != _encounters.size())
            poco_information(_logger, Poco::format("encounters: %z in %s", encounters.size(), _encountersFile));
        _encounters = encounters;
        _groupOn.assign(_groups.size(), 0);
        _shownGroup = _targetGroup = _recalledSet = -1;
        for (size_t g = 0; g < _groups.size(); g++)
        {
            if (wasOn.count(Lower(_groups[g].name))) _groupOn[g] = 1;
            if (_groups[g].name == shown) _shownGroup = static_cast<int>(g);
            if (_groups[g].name == target) _targetGroup = static_cast<int>(g);
        }
        for (size_t i = 0; i < _sets.size(); i++)
            if (_sets[i].name == recalled) _recalledSet = static_cast<int>(i);
        if (problems != _groupProblems)
        {
            for (auto& p : problems) poco_warning_f1(_logger, "groups: %s", p);
        }
        _groupProblems = problems;
        _groupsLoaded = true;
        // the look editor follows the file (its look by name; the line may have moved)
        if (_led.open)
        {
            int eg = GroupIndex(_led.editing);
            if (eg >= 0)
            {
                _led.origText = _groups[eg].text;
                _led.origLine = _groups[eg].line;
            }
        }
        poco_information(_logger, Poco::format("groups: %z groups, %z named sets", _groups.size(), _sets.size()));
    }
    catch (const std::exception& e)
    {
        poco_error_f1(_logger, "mixer.py --groups-json: %s", std::string(e.what()));
    }
}

void MixerLab::LoadSpecs(Poco::JSON::Object::Ptr slots, Group& g) const
{
    // a group's slots as mixer.py --groups-json gives them: per slot, the parts allowed (and, folds and posts, always on)
    for (int s = 0; s < kSlots; s++)
    {
        Spec& sp = g.slots[s];
        sp.allowed.assign(_parts[s].size(), 0);
        sp.always.assign(_parts[s].size(), 0);
        if (!slots || !slots->has(SLOT_JSON[s])) continue;
        auto so = slots->getObject(SLOT_JSON[s]);
        sp.given = true;
        sp.any = so->optValue<bool>("any", false);
        sp.raw = so->optValue<std::string>("raw", "");
        for (const char* list : {"allowed", "always"})
        {
            auto names = so->getArray(list);
            for (size_t j = 0; names && j < names->size(); j++)
            {
                std::string n = names->getElement<std::string>(static_cast<unsigned>(j));
                for (size_t k = 0; k < _parts[s].size(); k++)
                    if (_parts[s][k].name == n) (std::string(list) == "allowed" ? sp.allowed : sp.always)[k] = 1;
            }
        }
    }
}

void MixerLab::CheckFiles()
{
    double now = Now();
    if (now - _lastFileCheck < 1.0)
    {
        return;
    }
    _lastFileCheck = now;
    std::string stamp = MTime(_groupsFile) + "/" + MTime(_setsFile) + "/" + MTime(_encountersFile) + "/" + MTime(_labDir + "/lab.json");
    if ((_on || !_groupsStamp.empty()) && stamp != _groupsStamp)
    {
        StartGroupsReload();
    }
    if ((_plLoaded || _plOn) && !_plJob.valid() && PlaylistsStamp() != _plStamp)
    {
        StartPlaylistsReload(); // mixer_playlists.txt (or the sets, groups or presets it names) changed
    }
    // while in the lab: pick up new parts (a rebuild in the background, then one preset load)
    if (_on && !_labJob.valid() && static_cast<int>(now) % 3 == 0)
    {
        if (!_manifestStamp.empty() && MTime(_labDir + "/lab.json") != _manifestStamp) LoadManifest();
        if (LabStale()) RebuildLab(false);
    }
}

bool MixerLab::AppendLine(const std::string& file, const std::string& text)
{
    BackupFile(file); // every write of the groups, sets and playlists files keeps a copy first ("backups" next to it)
    std::string old = ReadFile(file);
    std::ofstream f(file, std::ios::app);
    if (!f) return false;
    if (!old.empty() && old.back() != '\n') f << "\n";
    f << text << "\n";
    return static_cast<bool>(f);
}

bool MixerLab::RewriteLine(const std::string& file, int line, const std::string& oldText, const std::string& newText)
{
    std::string text = ReadFile(file);
    std::vector<std::string> lines;
    std::string l;
    std::istringstream in(text);
    while (std::getline(in, l)) lines.push_back(l);
    if (line < 1 || line > static_cast<int>(lines.size()))
    {
        return false;
    }
    std::string was = lines[line - 1];
    if (!was.empty() && was.back() == '\r') was.pop_back();
    if (was != oldText)
    {
        return false; // the file changed since it was read
    }
    lines[line - 1] = newText;
    BackupFile(file);
    std::string tmp = file + ".tmp";
    {
        std::ofstream f(tmp);
        for (auto& x : lines) f << x << "\n";
    }
    return rename(tmp.c_str(), file.c_str()) == 0;
}

// ------------------------------------------------------------------------------------------ the lab

void MixerLab::Start()
{
    // Warm up the lab at start (a setting, off by default). Not when started with --presetPath (the test rig does that).
    bool rig = false;
    for (auto& a : Poco::Util::Application::instance().argv()) rig = rig || a.rfind("--presetPath", 0) == 0;
    if (_config->getBool("warmLab", false) && !rig && EnsureParts())
    {
        WarmUp();
    }
    if (_config->getBool("labOnStart", false))
    {
        EnterLab();
    }
    if (_config->getBool("walk", false)) WalkToggle(true, "the setting, at start"); // the walk between looks (off by default)
}

double MixerLab::Now() const
{
    return static_cast<double>(SDL_GetTicks64() - _startTicks) * 0.001;
}

void MixerLab::Push() const
{
    projectm_bc_set_external(0, _on ? 1.0 + VeilNow() : 0.0);                            // bcx1: the lab is on (+ the float veil)
    projectm_bc_set_external(1, _c.sel[kSource]);
    projectm_bc_set_external(2, _c.sel[kMotion]);
    projectm_bc_set_external(3, _c.sel[kLook]);
    projectm_bc_set_external(7, _c.sel[kPalette]);                                       // the palette (0 = original)
    projectm_bc_set_external(4, static_cast<double>(_c.on[kGeom] & 0xFFFFFFull));         // folds 1-24
    projectm_bc_set_external(5, static_cast<double>(_c.on[kPost] & 0xFFFFFFull));         // posts 1-24
    projectm_bc_set_external(8, static_cast<double>(_c.on[kGeom] >> 24 & 0xFFFFFFull));   // folds 25-48
    projectm_bc_set_external(9, static_cast<double>(_c.on[kPost] >> 24 & 0xFFFFFFull));   // posts 25-48
    // the BACK layer (mixer_parts/backdrop.py packs them into q13 and q16 with the look and the palette)
    projectm_bc_set_external(11, _c.sel[kBack]);                                         // bcx12: the back (0 = none)
    projectm_bc_set_external(12, _c.sel[kBackStyle]);                                    // bcx13: its style
    projectm_bc_set_external(13, _c.sel[kBackPal]);                                      // bcx14: its colour
    projectm_bc_set_external(14, _c.sel[kBackSwap]);                                     // bcx15: the swap
    projectm_bc_set_external(15, BackAmount());                                          // bcx16: how much of it (0-7)
}

int MixerLab::BackAmount() const
{
    // the intensity ramp brings the back in as a chapter builds: 0.35 (a chapter's start) is about a third, 1 and up all
    if (!_config->getBool("backRamp", true)) return 7;
    return static_cast<int>(std::lround(std::min(1.0, std::max(0.0, Intensity())) * 7.0));
}

bool MixerLab::LabHas(int lab, const Combo& c) const
{
    if (lab < 0 || lab >= static_cast<int>(_labs.size())) return false;
    const Lab& l = _labs[lab];
    for (int s = 0; s < kSlots; s++)
    {
        if (IsPick(s))
        {
            if (c.sel[s] >= static_cast<int>(l.has[s].size()) || !l.has[s][c.sel[s]]) return false;
        }
        else
        {
            for (size_t i = 0; i < l.has[s].size() && i < 48; i++)
                if ((c.on[s] >> i & 1ull) && !l.has[s][i]) return false;
        }
    }
    return true;
}

int MixerLab::LabFor(const Combo& c) const
{
    if (LabHas(_loadedLab, c)) return _loadedLab;
    for (size_t i = 0; i < _labs.size(); i++)
        if (LabHas(static_cast<int>(i), c)) return static_cast<int>(i);
    return -1;
}

void MixerLab::FitToLab(int slot, int index)
{
    if (LabFor(_c) >= 0 || _labs.empty()) return;
    // Two parts that never share a lab preset (the texture budget split them): keep the source and the part just
    // changed, and drop what that lab preset does not hold.
    for (size_t i = 0; i < _labs.size(); i++)
    {
        const Lab& l = _labs[i];
        if (!l.has[kSource][_c.sel[kSource]] || (slot >= 0 && !l.has[slot][index])) continue;
        std::vector<std::string> dropped;
        for (int s = 0; s < kSlots; s++)
        {
            if (IsPick(s))
            {
                if (!l.has[s][_c.sel[s]])
                {
                    dropped.push_back(Label(s, _c.sel[s]));
                    for (size_t k = 0; k < l.has[s].size(); k++)
                        if (l.has[s][k]) { _c.sel[s] = static_cast<int>(k); break; }
                }
            }
            else
            {
                for (size_t k = 0; k < l.has[s].size() && k < 48; k++)
                    if ((_c.on[s] >> k & 1ull) && !l.has[s][k]) { _c.on[s] &= ~(1ull << k); dropped.push_back(Label(s, static_cast<int>(k))); }
            }
        }
        Toast("TEXTURES", "can't with " + Join(dropped, ", ") + ": dropped");
        return;
    }
}

void MixerLab::LoadLab(int lab, bool smooth)
{
    if (lab < 0 || lab >= static_cast<int>(_labs.size())) return;
    std::string text = ReadFile(_labDir + "/" + _labs[lab].file);
    if (text.empty())
    {
        Note("Mixer Lab: " + _labs[lab].file + " is missing");
        return;
    }
    auto t0 = std::chrono::steady_clock::now();
    projectm_load_preset_data(_projectM, text.c_str(), smooth);
    double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
    poco_information_f3(_logger, "lab: loaded %s (%z bytes) in %.0f ms", _labs[lab].file, text.size(), ms);
    _framesToTime = 3; // the driver may finish compiling at the first draw: time the next frames too
    _labLoadedAt = Now();
    _labDrawnAt = _labLoadedAt;
    _loadedLab = lab;
    _loadedFile = _labs[lab].file;
    _loadedStamp = MTime(_labDir + "/" + _loadedFile);
}

void MixerLab::EnterLab()
{
    if (!_on) _tearTarget = TearAmount(); // a lab start: Tears and Cuts set since the last one applies now
    if (!EnsureParts())
    {
        Note("Mixer Lab: mixer.py did not answer (see the log)");
        return;
    }
    if (_groupsStamp.empty()) StartGroupsReload();
    if (_plStamp.empty() && !_plJob.valid()) StartPlaylistsReload();
    _on = true;
    FitToLab(-1, -1);
    Push();
    projectm_set_preset_locked(_projectM, true);
    LoadLab(LabFor(_c), true);
    _lastAuto = Now();
    poco_information(_logger, "Mixer Lab on");
    Toast("MIXER LAB", Label(kSource, _c.sel[kSource]) + " / " + Label(kMotion, _c.sel[kMotion]) + " / " + Label(kLook, _c.sel[kLook]));
    Poco::NotificationCenter::defaultCenter().postNotification(new UpdateWindowTitleNotification);
}

void MixerLab::LeaveLab(bool backToPreset)
{
    _on = false;
    _loadedLab = -1;
    Push();
    projectm_set_preset_locked(_projectM, Poco::Util::Application::instance().config().getBool("projectM.presetLocked", false));
    poco_information(_logger, "Mixer Lab off");
    if (backToPreset)
    {
        // back to the preset that was playing before the lab (the lab loads its presets past the playlist, so the
        // playlist is still on it). It used to play the next one, so Tab out of the lab looked like a preset change.
        projectm_playlist_set_position(_playlist, projectm_playlist_get_position(_playlist), false);
    }
    Poco::NotificationCenter::defaultCenter().postNotification(new UpdateWindowTitleNotification);
}

void MixerLab::ToggleLab()
{
    if (_on)
    {
        LeaveLab(true);
        Toast("PLAYLIST", "back to where you were");
    }
    else
    {
        EnterLab();
    }
}

// ------------------------------------------------------------------------------------------ picking

std::vector<int> MixerLab::ActiveGroups() const
{
    std::vector<int> a;
    for (size_t g = 0; g < _groupOn.size(); g++)
        if (_groupOn[g]) a.push_back(static_cast<int>(g));
    return a;
}

std::vector<char> MixerLab::Allowed(int slot) const
{
    std::vector<char> all(_parts[slot].size(), 1), u(_parts[slot].size(), 0);
    bool given = false;
    for (int g : ActiveGroups())
    {
        const Spec& sp = _groups[g].slots[slot];
        if (!sp.given) continue;
        given = true;
        for (size_t i = 0; i < u.size(); i++) u[i] = u[i] || sp.allowed[i] || sp.always[i];
    }
    if (!given || std::find(u.begin(), u.end(), 1) == u.end()) return all;
    return u;
}

void MixerLab::RequiresFix(Combo& c, int slot, int index, bool turnedOn) const
{
    for (int s : {kGeom, kPost})
    {
        for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
        {
            if (!(c.on[s] >> i & 1ull)) continue;
            for (auto& r : _parts[s][i].requires)
            {
                if (r.first == kSource || r.first == kMotion || r.first == kLook || r.second >= 48) continue;
                if (c.on[r.first] >> r.second & 1ull) continue;
                if (!turnedOn && slot == r.first && index == r.second)
                    c.on[s] &= ~(1ull << i); // the thing it needs was just turned off: this goes off too
                else
                    c.on[r.first] |= 1ull << r.second;
            }
        }
    }
}

double MixerLab::CostOf(const Combo& c) const
{
    // What the combination adds to a frame on the GPU, in ms (each part measured alone over a cheap reference with
    // mactest/perf.sh at 1400x875, mixer_costs.py), summed; it ranks the heaviest combinations measured on 2 Dec first.
    double sum = 0.0;
    // a look that reads the picture many times makes every fold dearer (its reads stop sharing the texture cache)
    const double foldK = 1.0 + (c.sel[kLook] >= 0 && c.sel[kLook] < static_cast<int>(_parts[kLook].size()) ? _parts[kLook][c.sel[kLook]].foldMult : 0.0);
    for (int s = 0; s < kSlots; s++)
    {
        if (s > kBack && IsBackSlot(s) && c.sel[kBack] <= 0) continue; // no back: its style, swap and colour cost nothing
        if (IsPick(s))
        {
            if (c.sel[s] >= 0 && c.sel[s] < static_cast<int>(_parts[s].size())) sum += _parts[s][c.sel[s]].cost;
        }
        else
        {
            for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
                if (c.on[s] >> i & 1ull) sum += _parts[s][i].cost * (s == kGeom ? foldK : 1.0);
        }
    }
    return sum;
}

double MixerLab::CostBudget() const
{
    // bogCouture.costBudget: below 0 (the default) = lab.json's (mixer_costs.py BUDGET), 0 = no budget, else that many ms
    double b = _config->getDouble("costBudget", -1.0);
    return b < 0.0 ? _labCostBudget : b;
}

bool MixerLab::OverBudget(const Combo& c) const
{
    double b = CostBudget();
    return b > 0.0 && CostOf(c) > b + 1e-6;
}

bool MixerLab::FitBudget(Combo& c, const Group* g, bool keepBack, std::string* dropped) const
{
    // Slims a combination that is over the budget, the cheapest loss first: the optional posts (heaviest first), then
    // the back (where none is allowed), then the optional folds. What the look always wants (+) and the source, motion,
    // look and palette stay. True when it fits (or there is no budget).
    if (!OverBudget(c)) return true;
    auto alwaysOn = [&](int s, size_t i) {
        return g && g->slots[s].given && i < g->slots[s].always.size() && g->slots[s].always[i];
    };
    std::vector<std::string> gone;
    auto dropHeaviest = [&](int s) {
        while (OverBudget(c))
        {
            int best = -1;
            for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
                if ((c.on[s] >> i & 1ull) && !alwaysOn(s, i) && _rollRow[s] && (best < 0 || _parts[s][i].cost > _parts[s][best].cost))
                    best = static_cast<int>(i);
            if (best < 0 || _parts[s][best].cost <= 0.05) return;
            c.on[s] &= ~(1ull << best);
            RequiresFix(c, s, best, false);
            gone.push_back(_parts[s][best].name);
        }
    };
    dropHeaviest(kPost);
    if (OverBudget(c) && !keepBack && c.sel[kBack] > 0 && _rollRow[kBack])
    {
        bool noneOk = !g || !g->slots[kBack].given || (!g->slots[kBack].allowed.empty() && g->slots[kBack].allowed[0]);
        if (noneOk)
        {
            gone.push_back("the back " + _parts[kBack][c.sel[kBack]].name);
            c.sel[kBack] = 0;
        }
    }
    dropHeaviest(kGeom);
    if (dropped) *dropped = Join(gone, ", ");
    return !OverBudget(c);
}

MixerLab::Combo MixerLab::PickOnce(const std::vector<int>& active, int& from, double intensity)
{
    // The set rule (mixer.py pick() does the same): choose one active group; every slot it specifies is drawn from it;
    // a slot it leaves out from the union of the other active groups that specify it. Random rows: only the rows that
    // are on are drawn at all (a locked row keeps its part), and a row that is on but that no group specifies (or every
    // row, with no group active) is drawn from all its parts: the back from every back, none included (BackNoneShare).
    // With no back, its style, swap and colour stay as they are.
    Combo c = _c;
    from = active.empty() ? -1 : active[_rng() % active.size()];
    for (int s = 0; s < kSlots; s++)
    {
        if (!_rollRow[s]) continue;                                  // locked
        if (s > kBack && IsBackSlot(s) && c.sel[kBack] <= 0) continue; // no back: nothing to style
        size_t n = _parts[s].size();
        std::vector<char> allowed(n, 0), always(n, 0);
        bool grouped = true;
        if (from < 0)
        {
            allowed.assign(n, 1);
            grouped = false;
        }
        else if (_groups[from].slots[s].given)
        {
            allowed = _groups[from].slots[s].allowed;
            always = _groups[from].slots[s].always;
        }
        else
        {
            bool any = false;
            for (int o : active)
            {
                const Spec& sp = _groups[o].slots[s];
                if (o == from || !sp.given) continue;
                any = true;
                for (size_t i = 0; i < n; i++)
                {
                    allowed[i] = allowed[i] || sp.allowed[i];
                    always[i] = always[i] || sp.always[i];
                }
            }
            if (!any)
            {
                allowed.assign(n, 1); // no group in the set names this row: any of its parts
                grouped = false;
            }
        }
        DrawSlot(c, s, allowed, always, grouped, intensity);
    }
    RequiresFix(c, -1, -1, true);
    return c;
}

void MixerLab::DrawSlot(Combo& c, int s, const std::vector<char>& allowed, const std::vector<char>& always, bool grouped, double intensity)
{
    // one slot of a pick: one of the allowed (source, motion, look, palette, the back's four), or folds / posts: the
    // always-on ones, and each optional one by chance (PickOnce; the encounters use it for the slots they give)
    std::uniform_real_distribution<double> u01(0.0, 1.0);
    size_t n = std::min(_parts[s].size(), std::min(allowed.size(), always.size()));
    if (s == kBack)
    {
        // the back: none (0) about randomBackNoneShare of the time when none is allowed, else one of the others
        std::vector<int> pool;
        for (size_t i = 1; i < n; i++) if (allowed[i]) pool.push_back(static_cast<int>(i));
        bool none = n > 0 && allowed[0];
        double share = std::max(0.0, std::min(1.0, _config->getDouble("randomBackNoneShare", 0.4)));
        if (none && (pool.empty() || u01(_rng) < share)) c.sel[s] = 0;
        else if (!pool.empty()) c.sel[s] = pool[_rng() % pool.size()];
    }
    else if (IsPick(s))
    {
        std::vector<int> pool;
        for (size_t i = 0; i < n; i++) if (allowed[i]) pool.push_back(static_cast<int>(i));
        if (!pool.empty()) c.sel[s] = pool[_rng() % pool.size()];
    }
    else
    {
        int maybe = 0;
        for (size_t i = 0; i < n; i++) if (allowed[i] && !always[i]) maybe++;
        double p = maybe == 0 ? 0.0 : std::min(grouped ? 0.5 : 0.25, 1.0 / maybe);
        // the intensity (1 = as before): the chance of each optional one scaled by it, and at most so many of them
        // (0.35, the start of a chapter: at most one; 1: two; 1.5: four). Those the group always wants (+) stay on.
        p = std::min(0.9, p * std::max(0.0, intensity));
        int cap = intensity < 0.2 ? 0 : intensity < 0.6 ? 1 : intensity < 1.05 ? 2 : intensity < 1.3 ? 3 : 4;
        std::vector<int> order;
        for (size_t i = 0; i < n && i < 48; i++) order.push_back(static_cast<int>(i));
        std::shuffle(order.begin(), order.end(), _rng);
        c.on[s] = 0;
        int optional = 0;
        for (int i : order)
        {
            if (always[i]) c.on[s] |= 1ull << i;
            else if (allowed[i] && optional < cap && u01(_rng) < p)
            {
                c.on[s] |= 1ull << i;
                optional++;
            }
        }
    }
}

void MixerLab::Pick(bool forAuto, bool quiet, bool bridge)
{
    // the phone's pool (MixerLabRemote.inc): while it is on, R and auto-cycle draw from it (playlists and chapters not)
    if (_poolOn && !_inPoolPick && !quiet && !bridge)
    {
        RemotePoolPick(_pool, forAuto);
        return;
    }
    // cast and encounters: a callback that is due comes first; else about one pick in three (encounterShare) is an
    // encounter. Not the first pick of a chapter (the bridge). Otherwise the pick as always, with the back as it was
    // before any encounter.
    if (!bridge && !_pickNoEncounter && EncountersOn() && _ready)
    {
        _picksSeen++;
        bool due = false;
        std::string outgoing = _c.sel[kSource] < static_cast<int>(_parts[kSource].size()) ? _parts[kSource][_c.sel[kSource]].name : "";
        for (auto& cb : _callbacks) due = due || (cb.second <= Now() && cb.first != outgoing);
        if (due && PickEncounter(2, forAuto, quiet)) return;
        double share = std::max(0.0, std::min(1.0, _config->getDouble("encounterShare", 0.33)));
        if (std::uniform_real_distribution<double>(0.0, 1.0)(_rng) < share && PickEncounter(0, forAuto, quiet)) return;
    }
    EndEncounter(true);
    std::vector<int> active = ActiveGroups();
    if (forAuto && !quiet && !_config->getBool("autoUsesSet", true)) active.clear();
    // Candidates by the set rule, then one of them by freshness (the night's memory): a source shown in the last
    // noRepeatMinutes counts for less the more recently it was on, a group a little the same way, and a whole
    // combination already shown tonight hardly at all. Never the same combination twice in a row, and one a lab
    // preset holds. bridge (a chapter's first pick): keep the source, or else the palette, of the look going out.
    const bool memory = _config->getBool("noRepeat", true);
    const double cool = std::max(1.0, _config->getDouble("noRepeatMinutes", 20.0)) * 60.0;
    const double intensity = Intensity();
    const bool smartPicks = SmartOn() && _config->getBool("scorePicks", true); // smart auto-cycle: weights from the parts' scores
    struct Cand
    {
        Combo c;
        int from;
        double w;
        bool fits;
    };
    std::vector<Cand> cands;
    std::set<std::string> keys;
    int from = -1;
    for (int tries = 0; tries < 48 && cands.size() < 16; tries++)
    {
        Combo c = PickOnce(active, from, intensity);
        bool fits = FitBudget(c, from >= 0 ? &_groups[from] : nullptr, false);
        if (LabFor(c) < 0 || Banned(c)) continue;
        if (c == _c) continue;
        std::string key = ComboKey(c);
        bool sameTwice = c.sel[kBack] > 0 && c.sel[kBack] < static_cast<int>(_parts[kBack].size()) &&
                         _parts[kBack][c.sel[kBack]].name == _parts[kSource][c.sel[kSource]].name; // the front behind itself
        if (!keys.insert(key).second) continue;
        double w = 1.0;
        if (memory)
        {
            w *= Freshness("s:" + _parts[kSource][c.sel[kSource]].name, cool);
            if (c.sel[kBack] > 0 && c.sel[kBack] < static_cast<int>(_parts[kBack].size()))
                w *= std::sqrt(Freshness("b:" + _parts[kBack][c.sel[kBack]].name, cool)); // the back rests too, a little less
            if (from >= 0) w *= std::sqrt(Freshness("g:" + _groups[from].name, cool * 0.5));
            if (_combosSeen.count(key)) w *= SmartSeenFactor(key, cool); // 0.002, unless smart auto-cycle knows it as a good one
        }
        if (smartPicks) w *= ScorePrior(c);
        if (_sm.picking && _loadedLab >= 0 && LabFor(c) != _loadedLab) w *= 0.1; // a smart skip: a load (maybe a compile) is rare
        if (sameTwice) w *= 0.05;
        cands.push_back({c, from, w, fits});
    }
    if (cands.empty() && std::none_of(std::begin(_rollRow), std::end(_rollRow), [](bool b) { return b; }))
    {
        // every row locked: nothing for a random pick to change
        if (!forAuto && !quiet) Toast("RANDOM", "every row is locked (" + KeyName("random_row_toggle") + ", or Mixer > Random Rows)");
        else poco_information(_logger, "pick: every row is locked, nothing changed");
        return;
    }
    Combo best = _c;
    int bestFrom = -1;
    std::string bridged;
    if (!cands.empty())
    {
        if (bridge)
        {
            std::vector<Cand> keep;
            for (auto& k : cands)
                if (k.c.sel[kSource] == _c.sel[kSource]) keep.push_back(k);
            if (!keep.empty())
            {
                cands = keep;
                bridged = "kept the source";
            }
            else
            {
                for (auto& k : cands) k.c.sel[kPalette] = _c.sel[kPalette];
                bridged = "kept the palette";
            }
        }
        if (_rollRow[kBack])
        {
            // the back's none share holds whatever the memory did to the weights (a back that was on rests; none never does)
            double wn = 0, wb = 0, share = std::max(0.0, std::min(1.0, _config->getDouble("randomBackNoneShare", 0.4)));
            for (auto& k : cands) (k.c.sel[kBack] == 0 ? wn : wb) += k.w;
            if (wn > 0 && wb > 0)
                for (auto& k : cands) k.w *= k.c.sel[kBack] == 0 ? share / wn : (1.0 - share) / wb;
        }
        // the cost budget: a combination over it even slimmed comes up only when the look has nothing lighter
        for (auto& k : cands)
            if (!k.fits) k.w *= 1e-4;
        double sum = 0;
        for (auto& k : cands) sum += k.w;
        double r = std::uniform_real_distribution<double>(0.0, sum)(_rng);
        size_t i = 0;
        for (; i + 1 < cands.size() && r > cands[i].w; i++) r -= cands[i].w;
        best = cands[i].c;
        bestFrom = cands[i].from;
    }
    else if (bridge)
    {
        // nothing new in the set (one combination): it stays, which keeps everything
        bridged = "kept the look";
    }
    _c = best;
    if (forAuto && !quiet && _sm.why.empty()) _sm.why = "a pick";
    if (!cands.empty()) _fromGroup = bestFrom >= 0 ? _groups[bestFrom].name : "";
    for (int s = 0; s < kSlots; s++) _scrollTo[s] = true;
    Push();
    Remember();
    std::string tag = bestFrom >= 0 ? "  (" + GroupTag(bestFrom) + ")" : "";
    std::string what = Label(kSource, _c.sel[kSource]) + " / " + Label(kMotion, _c.sel[kMotion]) + " / " + Label(kLook, _c.sel[kLook]) +
                       (_c.sel[kPalette] > 0 ? " / " + Label(kPalette, _c.sel[kPalette]) : "") +
                       (_c.sel[kBack] > 0 ? "  over " + Label(kBack, _c.sel[kBack]) + " (" + Label(kBackStyle, _c.sel[kBackStyle]) + ")" : "") + tag;
    char ibuf[64];
    snprintf(ibuf, sizeof(ibuf), " [intensity %.2f, %zu fresh choices, cost %.1f/%.1f ms", intensity, cands.size(), CostOf(_c), CostBudget());
    std::string ib = std::string(ibuf) + (LockedText().empty() ? "" : ", locked: " + LockedText()) + "]";
    if (!bridged.empty()) what += " (bridge: " + bridged + ")";
    if (quiet) poco_information(_logger, "playlist pick: " + what + ib);
    else if (forAuto) poco_information(_logger, Poco::format("auto: %s (bar %d/16, beat %d)%s", what, _tempo.barInPhrase + 1, _tempo.beatInBar + 1, ib)); // no toast
    else
    {
        poco_information(_logger, "pick: " + what + ib);
        Toast("PICK", what);
    }
}

// ------------------------------------------------------------------------------------------ cast and encounters

bool MixerLab::EncountersOn() const
{
    return _config->getBool("encounters", true) && !_encounters.empty();
}

std::vector<int> MixerLab::ContextMoods() const
{
    // the moods an encounter must suit now: the chapter's (when chapters drive the look), else the named set's (its own
    // mood= or its groups'), else those of the groups that are on. None: any encounter.
    if (_chapterApplied && _chapterMood >= 0 && _config->getBool("moodDrives", false)) return {_chapterMood};
    int ns = NamedSetNow();
    if (ns >= 0) return _sets[ns].moods;
    std::vector<int> m;
    for (int g : ActiveGroups())
        for (int x : _groups[g].moods)
            if (std::find(m.begin(), m.end(), x) == m.end()) m.push_back(x);
    return m;
}

std::string MixerLab::EncounterText() const
{
    return _encOn ? (_encCallback ? "callback: " : "") + _encName : "";
}

void MixerLab::EndEncounter(bool restoreBack)
{
    // the next pick that is not an encounter: the back goes back to what it was before the encounter(s), so a set that
    // names no back slots plays exactly as it did
    if (restoreBack && _encRestore)
        for (int k = 0; k < 4; k++) _c.sel[kBack + k] = _encSaved[k];
    if (restoreBack) _encRestore = false;
    _encOn = false;
    _encCallback = false;
}

bool MixerLab::PickEncounter(int mode, bool forAuto, bool quiet)
{
    // mode 0: one of the director's share of picks; 1: the encounter key; 2: a callback that is due; 3: the callback key.
    // Candidates: each encounter that suits the mood (ContextMoods), drawn a few times (the set fills the slots the
    // encounter leaves out, as for a group), then one by weight and freshness, as Pick does: an encounter rests like a
    // combination, a cast member (the source) rests castRestMinutes except for its callback, the back a little.
    if (!_ready || _encounters.empty() || _parts[kSource].empty() || _parts[kBack].size() < 2) return false;
    const bool memory = _config->getBool("noRepeat", true);
    const double cool = std::max(1.0, _config->getDouble("noRepeatMinutes", 20.0)) * 60.0;
    const double castRest = std::max(0.0, _config->getDouble("castRestMinutes", 20.0)) * 60.0;
    const double intensity = Intensity();
    const double now = Now();
    const bool callback = mode >= 2;
    std::uniform_real_distribution<double> u01(0.0, 1.0);
    std::vector<int> active = ActiveGroups();
    if (forAuto && !quiet && !_config->getBool("autoUsesSet", true)) active.clear();
    const std::vector<int> moods = ContextMoods();
    auto fits = [&](const Encounter& e) {
        if (moods.empty() || e.g.moods.empty()) return true;
        for (int m : e.g.moods)
            if (std::find(moods.begin(), moods.end(), m) != moods.end()) return true;
        return false;
    };
    auto indexOf = [&](int slot, const std::string& n) {
        for (size_t i = 0; i < _parts[slot].size(); i++)
            if (_parts[slot][i].name == n) return static_cast<int>(i);
        return -1;
    };
    auto nameOf = [&](int slot, int i) { return i >= 0 && i < static_cast<int>(_parts[slot].size()) ? _parts[slot][i].name : std::string(); };
    const std::string outgoing = nameOf(kSource, _c.sel[kSource]);

    // a callback: the cast member waiting longest (the key: the next one waiting, else the last one seen in an encounter),
    // and the places it has been tonight
    std::string cast;
    std::set<std::string> beenTo;
    if (callback)
    {
        int best = -1;
        for (size_t i = 0; i < _callbacks.size(); i++)
            if (_callbacks[i].first != outgoing && (best < 0 || _callbacks[i].second < _callbacks[best].second)) best = static_cast<int>(i);
        if (best >= 0 && (mode == 3 || _callbacks[best].second <= now)) cast = _callbacks[best].first;
        if (cast.empty() && mode == 3)
        {
            double last = -1;
            for (auto& v : _castVisits)
                if (v.first != outgoing && !v.second.empty() && v.second.back().at > last)
                {
                    last = v.second.back().at;
                    cast = v.first;
                }
        }
        if (cast.empty()) return false;
        for (auto& v : _castVisits[cast]) beenTo.insert(v.place);
    }
    const int castIdx = callback ? indexOf(kSource, cast) : -1;
    if (callback && castIdx < 0)
    {
        _callbacks.erase(std::remove_if(_callbacks.begin(), _callbacks.end(), [&](auto& c) { return c.first == cast; }), _callbacks.end());
        return false;
    }
    // a hand-over now and then: the front going out stays on, behind, as this encounter's place
    int hand = -1;
    if (!callback && u01(_rng) < std::max(0.0, std::min(1.0, _config->getDouble("handoverShare", 0.2))))
        hand = indexOf(kBack, outgoing);

    struct Cand
    {
        Combo c;
        int e;
        double w, fresh;
    };
    std::vector<Cand> cands;
    std::set<std::string> keys;
    std::vector<char> readable(_parts[kLook].size(), 0), setLooks = Allowed(kLook);
    for (const char* n : {"clean", "crt", "nightvis", "hologram", "teletext"})
        if (indexOf(kLook, n) >= 0) readable[indexOf(kLook, n)] = 1;
    std::vector<int> places; // a callback's last resort: every place in the file it has not been
    for (auto& e : _encounters)
        for (size_t i = 0; i < e.g.slots[kBack].allowed.size(); i++)
            if (e.g.slots[kBack].allowed[i] && !beenTo.count(_parts[kBack][i].name) &&
                std::find(places.begin(), places.end(), static_cast<int>(i)) == places.end())
                places.push_back(static_cast<int>(i));
    // pass 0: the encounters that suit the mood (with the cast member, for a callback); for a callback only, 1: any
    // encounter with the cast member; 2: the cast member put into a mood-suiting encounter, in a place new to it
    for (int pass = 0; pass < 3 && cands.empty(); pass++)
    {
        if (pass > 0 && !callback) break;
        for (size_t ei = 0; ei < _encounters.size(); ei++)
        {
            const Encounter& e = _encounters[ei];
            if (e.weight <= 0) continue;
            bool fit = fits(e);
            if (pass != 1 && !fit) continue;
            if (pass == 1 && fit) continue;
            if (callback && pass < 2 && !(castIdx < static_cast<int>(e.g.slots[kSource].allowed.size()) && e.g.slots[kSource].allowed[castIdx])) continue;
            for (int t = 0; t < 4; t++)
            {
                int from = -1;
                Combo c = PickOnce(active, from, intensity * 0.6); // fewer folds and posts than a plain pick: the two must read
                for (int s = 0; s < kSlots; s++)
                    if (e.g.slots[s].given) DrawSlot(c, s, e.g.slots[s].allowed, e.g.slots[s].always, true, intensity * 0.6);
                // a look that keeps who and where legible, unless the encounter names its own (the LED and knit looks
                // turned most pairings to mush on the rig, 29 Nov): one of the set's readable looks, else clean
                if (!e.g.slots[kLook].given && _rollRow[kLook] && !readable[c.sel[kLook]]) // (a locked look stays)
                {
                    std::vector<int> ok;
                    for (size_t i = 0; i < readable.size(); i++)
                        if (readable[i] && setLooks[i]) ok.push_back(static_cast<int>(i));
                    c.sel[kLook] = ok.empty() ? std::max(0, indexOf(kLook, "clean")) : ok[_rng() % ok.size()];
                }
                if (callback) c.sel[kSource] = castIdx;
                if (pass == 2)
                {
                    if (places.empty()) break;
                    c.sel[kBack] = places[_rng() % places.size()];
                }
                if (hand > 0) c.sel[kBack] = hand;
                RequiresFix(c, -1, -1, true);
                std::string src = nameOf(kSource, c.sel[kSource]), back = nameOf(kBack, c.sel[kBack]);
                if (c.sel[kBack] <= 0 || back == src) continue;          // a place behind, and never the front behind itself
                if (callback && beenTo.count(back)) continue;             // a callback: somewhere new
                if (!FitBudget(c, &e.g, true)) continue;                  // over the cost budget even without its posts and folds
                if (LabFor(c) < 0 || c == _c || Banned(c)) continue;
                std::string key = ComboKey(c);
                if (!keys.insert(key).second) continue;
                double f = 1.0;
                if (memory)
                {
                    f *= Freshness("e:" + e.g.name, cool * 1.5);
                    if (!callback && castRest > 0) f *= Freshness("s:" + src, castRest);
                    f *= std::sqrt(Freshness("b:" + back, cool));
                    if (_combosSeen.count(key)) f *= 0.002;
                }
                cands.push_back({c, static_cast<int>(ei), e.weight * f, f});
            }
        }
    }
    std::string moodWords;
    for (int m : moods) moodWords += std::string(moodWords.empty() ? "" : ",") + BogCouture::MoodName(m);
    if (cands.empty())
    {
        poco_information(_logger, std::string(callback ? "callback: " : "encounter: ") + "none fits" +
                                      (callback ? " for " + cast + " (it has been everywhere it can go, or the lab cannot hold it)" : "") +
                                      (moodWords.empty() ? "" : " (mood " + moodWords + ")"));
        if (mode == 2) // a callback that cannot happen is dropped, so it never blocks the picks
            _callbacks.erase(std::remove_if(_callbacks.begin(), _callbacks.end(), [&](auto& c) { return c.first == cast; }), _callbacks.end());
        return false;
    }
    double fresh = 0, sum = 0;
    for (auto& k : cands)
    {
        fresh = std::max(fresh, k.fresh);
        sum += k.w;
    }
    if (mode == 0 && fresh < 0.02)
    {
        poco_information(_logger, "encounter: every one that fits is resting (a plain pick instead)");
        return false;
    }
    double r = std::uniform_real_distribution<double>(0.0, sum)(_rng);
    size_t i = 0;
    for (; i + 1 < cands.size() && r > cands[i].w; i++) r -= cands[i].w;
    const Cand& pk = cands[i];
    const Encounter& e = _encounters[pk.e];

    if (!_encRestore)
    {
        for (int k = 0; k < 4; k++) _encSaved[k] = _c.sel[kBack + k];
        _encRestore = true;
    }
    _c = pk.c;
    _fromGroup.clear();
    _encOn = true;
    _encCallback = callback;
    _encName = e.g.name;
    // what the HUD calls it: the encounter's name; a callback dropped into another encounter's place (the last resort)
    // is named after who and where, and a hand-over says so
    const bool borrowed = callback && !(castIdx < static_cast<int>(e.g.slots[kSource].allowed.size()) && e.g.slots[kSource].allowed[castIdx] &&
                                        e.g.slots[kBack].allowed[_c.sel[kBack]]);
    if (borrowed) _encName = Label(kSource, _c.sel[kSource]) + " in " + Label(kBack, _c.sel[kBack]);
    if (hand > 0) _encName += " (hand-over)";
    for (int s = 0; s < kSlots; s++) _scrollTo[s] = true;
    Push();
    Remember();
    _seenAt["e:" + e.g.name] = now;
    const std::string src = nameOf(kSource, _c.sel[kSource]), place = nameOf(kBack, _c.sel[kBack]);
    std::string was;
    if (callback && !_castVisits[src].empty())
    {
        const Visit& v = _castVisits[src].back();
        was = Poco::format("; last seen in %s, %s, %s ago", Label(kBack, indexOf(kBack, v.place)), v.encounter, Clock(now - v.at));
    }
    _castVisits[src].push_back({place, _encName, now});
    _encountersSeen++;
    if (callback)
    {
        _callbacksSeen++;
        _callbacks.erase(std::remove_if(_callbacks.begin(), _callbacks.end(), [&](auto& c) { return c.first == src; }), _callbacks.end());
    }
    else if (std::none_of(_callbacks.begin(), _callbacks.end(), [&](auto& c) { return c.first == src; }))
    {
        double lo = std::max(0.5, _config->getDouble("callbackMinMinutes", 10.0)), hi = std::max(lo, _config->getDouble("callbackMaxMinutes", 25.0));
        _callbacks.push_back({src, now + std::uniform_real_distribution<double>(lo, hi)(_rng) * 60.0});
    }
    std::string what = Label(kSource, _c.sel[kSource]) + " / " + Label(kMotion, _c.sel[kMotion]) + " / " + Label(kLook, _c.sel[kLook]) +
                       (_c.sel[kPalette] > 0 ? " / " + Label(kPalette, _c.sel[kPalette]) : "") + "  over " + Label(kBack, _c.sel[kBack]) + " (" +
                       Label(kBackStyle, _c.sel[kBackStyle]) + (_c.sel[kBackSwap] > 0 ? ", swap " + Label(kBackSwap, _c.sel[kBackSwap]) : "") +
                       (_c.sel[kBackPal] > 0 ? ", " + Label(kBackPal, _c.sel[kBackPal]) : "") + ")";
    char ib[160];
    snprintf(ib, sizeof(ib), " [cast %s, place %s, intensity %.2f, %zu fresh choices, mood %s%s]", src.c_str(), place.c_str(), intensity, cands.size(),
             moodWords.empty() ? "any" : moodWords.c_str(), hand > 0 ? ", hand-over" : "");
    std::string how = mode == 0 ? (forAuto ? (quiet ? "playlist" : "auto") : "pick") : mode == 1 ? "key" : mode == 2 ? "due" : "key";
    poco_information(_logger, std::string(callback ? "callback (" : "encounter (") + how + "): " + _encName + ": " + what + was + ib +
                                  (forAuto && !quiet ? Poco::format(" (bar %d/16, beat %d)", _tempo.barInPhrase + 1, _tempo.beatInBar + 1) : std::string()));
    if (!forAuto && !quiet)
    {
        if (callback) Toast("CALLBACK", _encName + (borrowed ? "" : "   (" + Label(kSource, _c.sel[kSource]) + " again, now " + Label(kBack, _c.sel[kBack]) + ")"));
        else Toast("ENCOUNTER", _encName);
    }
    return true;
}

void MixerLab::EncounterAction(const std::string& action)
{
    if (_encounters.empty())
    {
        Toast("ENCOUNTER", _groupsLoaded ? "none in mixer_encounters.txt" : "reading mixer_encounters.txt ...");
        if (!_groupsLoaded) StartGroupsReload();
        return;
    }
    if (action == "encounter_now")
    {
        if (!PickEncounter(1, false, false)) Toast("ENCOUNTER", "none suits the mood now (mixer_encounters.txt)");
    }
    else if (action == "callback_now")
    {
        if (!PickEncounter(3, false, false))
            Toast("CALLBACK", _castVisits.empty() ? "nobody to call back yet (an encounter first: " + KeyName("encounter_now") + ")"
                                                   : "nowhere new for them to go");
    }
}

// ------------------------------------------------------------------------------------------ the night's memory, intensity

std::string MixerLab::ComboKey(const Combo& c) const
{
    std::string k;
    for (int s = 0; s < kSlots; s++)
    {
        if (IsPick(s)) k += (s < kSlots && c.sel[s] < static_cast<int>(_parts[s].size()) ? _parts[s][c.sel[s]].name : "?") + "|";
        else
        {
            for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
                if (c.on[s] >> i & 1ull) k += _parts[s][i].name + ",";
            k += "|";
        }
    }
    return k;
}

double MixerLab::Freshness(const std::string& key, double cooldown) const
{
    // 1 for something not shown tonight (or longer ago than the cooldown); rising from 0.03 just after it was on
    auto i = _seenAt.find(key);
    if (i == _seenAt.end()) return 1.0;
    double a = std::min(1.0, std::max(0.0, Now() - i->second) / cooldown);
    return 0.03 + 0.97 * a * a;
}

void MixerLab::Remember()
{
    if (_c.sel[kSource] < 0 || _c.sel[kSource] >= static_cast<int>(_parts[kSource].size())) return;
    double now = Now();
    _seenSource = _parts[kSource][_c.sel[kSource]].name;
    _seenGroup = _fromGroup;
    _seenAt["s:" + _seenSource] = now;
    if (_c.sel[kBack] > 0 && _c.sel[kBack] < static_cast<int>(_parts[kBack].size())) _seenAt["b:" + _parts[kBack][_c.sel[kBack]].name] = now;
    if (!_seenGroup.empty()) _seenAt["g:" + _seenGroup] = now;
    _combosSeen.insert(ComboKey(_c));
}

void MixerLab::ClearMemory()
{
    _seenAt.clear();
    _combosSeen.clear();
    _castVisits.clear();
    _callbacks.clear();
    _memorySince = Now();
    if (_on) Remember();
    poco_information(_logger, "memory: cleared (every source, group, set, preset and combination is fresh again)");
}

double MixerLab::Intensity() const
{
    // the ramp: from 0.35 at the start of a chapter (the set changing) to 1 after rampMinutes; the more / less keys
    // move it from there (0 .. 1.5)
    double base = 1.0;
    if (_config->getBool("intensityRamp", true))
    {
        double ramp = std::max(0.1, _config->getDouble("rampMinutes", 4.0)) * 60.0;
        base = 0.35 + 0.65 * std::min(1.0, std::max(0.0, Now() - _chapterStart) / ramp);
    }
    return std::max(0.0, std::min(1.5, base + _intensityOffset));
}

void MixerLab::NewChapterRamp()
{
    _chapterStart = Now();
}

void MixerLab::MoreLess(int dir)
{
    _intensityOffset = std::max(-1.0, std::min(0.75, _intensityOffset + 0.25 * dir));
    std::string what;
    if (_on && _ready)
    {
        // one fold or post on (more) or off (less) at once, from what the set allows
        std::vector<std::pair<int, int>> pool;
        std::vector<int> active = ActiveGroups();
        int g = -1;
        for (size_t k = 0; k < _groups.size(); k++)
            if (_groups[k].name == _fromGroup) g = static_cast<int>(k);
        for (int s : {kGeom, kPost})
        {
            std::vector<char> allowed = Allowed(s);
            for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
            {
                bool on = _c.on[s] >> i & 1ull;
                bool always = g >= 0 && _groups[g].slots[s].given && i < _groups[g].slots[s].always.size() && _groups[g].slots[s].always[i];
                if (dir > 0 && !on && allowed[i]) pool.push_back({s, static_cast<int>(i)});
                if (dir < 0 && on && !always) pool.push_back({s, static_cast<int>(i)});
            }
        }
        if (!pool.empty())
        {
            auto pk = pool[_rng() % pool.size()];
            if (dir > 0) _c.on[pk.first] |= 1ull << pk.second;
            else _c.on[pk.first] &= ~(1ull << pk.second);
            RequiresFix(_c, pk.first, pk.second, dir > 0);
            Push();
            Remember();
            what = std::string(dir > 0 ? "+ " : "- ") + Label(pk.first, pk.second) + "   ";
        }
        else what = dir > 0 ? "(the set allows no more)   " : "(nothing more to take off)   ";
    }
    char b[96];
    snprintf(b, sizeof(b), "intensity %.2f", Intensity());
    int rl = -1;
    if (RhythmInForce(rl) && rl != -2)
    {
        // a look with a rhythm: its pace and rows a step up or down too
        _rhythmPush = std::max(-2, std::min(2, _rhythmPush + dir));
        snprintf(b, sizeof(b), "intensity %.2f, rhythm %+d", Intensity(), _rhythmPush);
    }
    Toast(dir > 0 ? "MORE" : "LESS", what + b);
    poco_information(_logger, std::string("intensity: ") + (dir > 0 ? "more" : "less") + ", " + what + b);
}

void MixerLab::SetPart(int slot, int index)
{
    if (index < 0 || index >= static_cast<int>(_parts[slot].size())) return;
    _c.sel[slot] = index;
    _lastSlot = slot;
    _lastIndex = index;
    _fromGroup.clear();
    _scrollTo[slot] = true;
    if (slot == kSource) _encOn = false;              // by hand: no longer the encounter (its place stays until the next pick)
    if (IsBackSlot(slot)) EndEncounter(false), _encRestore = false; // the back by hand: it is yours, and stays
    FitToLab(slot, index);
    Push();
    Toast(SLOT_TOAST[slot], Label(slot, index) + "   " + std::to_string(index + 1) + "/" + std::to_string(_parts[slot].size()));
}

void MixerLab::TogglePart(int slot, int index)
{
    if (index < 0 || index >= static_cast<int>(_parts[slot].size()) || index >= 48) return;
    _c.on[slot] ^= 1ull << index;
    bool on = (_c.on[slot] >> index & 1ull) != 0;
    Combo before = _c;
    RequiresFix(_c, slot, index, on);
    _lastSlot = slot;
    _lastIndex = index;
    _fromGroup.clear();
    _cursor = slot == kGeom ? index : static_cast<int>(_parts[kGeom].size()) + index;
    FitToLab(slot, index);
    Push();
    std::string extra;
    for (int s : {kGeom, kPost})
        for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
            if ((before.on[s] ^ _c.on[s]) >> i & 1ull && !(s == slot && static_cast<int>(i) == index))
                extra += std::string("  (") + ((_c.on[s] >> i & 1ull) ? "+ " : "- ") + Label(s, static_cast<int>(i)) + ")";
    Toast(SLOT_TOAST[slot], Label(slot, index) + (on ? "  on" : "  off") + extra);
}

void MixerLab::Step(int slot, int dir, bool jump)
{
    int n = static_cast<int>(_parts[slot].size());
    if (n == 0) return;
    auto allowed = Allowed(slot);
    auto next = [&](int j, int d) {
        for (int k = 1; k <= n; k++)
        {
            int m = Wrap(j + d * k, n);
            if (allowed[m]) return m;
        }
        return j;
    };
    int i = _c.sel[slot], j = next(i, dir);
    if (jump)
    {
        auto fam = [&](int k) { return _parts[slot][k].family; };
        auto same = [&](int a, int b) { return !fam(a).empty() && fam(a) == fam(b); };
        bool families = false; // is this part one of a family (two or more parts from one preset)?
        for (int b = 0; b < n && !families; b++)
            if (b != i && allowed[b] && same(i, b)) families = true;
        if (!families)
        {
            for (int k = 1; k < 5; k++) j = next(j, dir); // no families: 5 at a time
        }
        else if (dir > 0)
        {
            for (int k = 0; k < n && j != i && same(j, i); k++) j = next(j, +1); // the first part after this family
        }
        else
        {
            for (int k = 0; k < n; k++) // the first of this family, or of the one before when already there
            {
                int p = next(j, -1);
                if (p == i || !same(p, j)) break;
                j = p;
            }
        }
    }
    SetPart(slot, j);
}

void MixerLab::MoveCursor(int dir)
{
    int ng = static_cast<int>(_parts[kGeom].size()), np = static_cast<int>(_parts[kPost].size()), n = ng + np;
    if (n == 0) return;
    auto ag = Allowed(kGeom), ap = Allowed(kPost);
    for (int k = 1; k <= n; k++)
    {
        int m = Wrap(_cursor + dir * k, n);
        if (m < ng ? ag[m] : ap[m - ng])
        {
            _cursor = m;
            break;
        }
    }
    int slot = _cursor < ng ? kGeom : kPost, i = _cursor < ng ? _cursor : _cursor - ng;
    _scrollTo[slot] = true;
    Toast(slot == kGeom ? "FOLD >" : "POST >", Label(slot, i) + ((_c.on[slot] >> i & 1ull) ? "  on" : "  off") + "   " +
                                                 KeyName("switch_flip") + " flips");
}

double MixerLab::AutoPeriod() const
{
    int ns = NamedSetNow();
    if (ns >= 0 && _sets[ns].hasAuto && _sets[ns].autoSeconds > 0) return std::max(1.0, _sets[ns].autoSeconds);
    return std::max(1.0, _config->getDouble("autoSeconds", 8.0));
}

int MixerLab::NamedSetNow() const
{
    std::set<std::string> on;
    for (int g : ActiveGroups()) on.insert(Lower(_groups[g].name));
    if (on.empty()) return -1;
    auto matches = [&](int i) {
        std::set<std::string> want;
        for (auto& n : _sets[i].groups) want.insert(Lower(n));
        return want == on;
    };
    if (_recalledSet >= 0 && _recalledSet < static_cast<int>(_sets.size()) && matches(_recalledSet)) return _recalledSet;
    for (size_t i = 0; i < _sets.size(); i++)
        if (matches(static_cast<int>(i))) return static_cast<int>(i);
    return -1;
}

// ------------------------------------------------------------------------------------------ groups and sets

std::string MixerLab::GroupTag(int g) const
{
    return std::to_string(g + 1) + " " + _groups[g].name;
}

std::string MixerLab::SetText() const
{
    std::vector<std::string> v;
    for (int g : ActiveGroups()) v.push_back(GroupTag(g));
    return v.empty() ? "everything" : Join(v, " + ");
}

void MixerLab::ToggleGroup(int g)
{
    if (g < 0 || g >= static_cast<int>(_groups.size())) return;
    _groupOn[g] = !_groupOn[g];
    _targetGroup = g;
    NewChapterRamp();
    _shownGroup = _groupOn[g] ? g : _shownGroup;
    int ns = NamedSetNow();
    Toast("SET", SetText() + (ns >= 0 ? "   = " + _sets[ns].name : ""));
}

void MixerLab::SoloGroup(int dir)
{
    if (_groups.empty())
    {
        Toast("SET", "no groups yet (G saves one)");
        return;
    }
    auto a = ActiveGroups();
    int cur = a.size() == 1 ? a[0] : (_targetGroup >= 0 ? _targetGroup : (dir > 0 ? -1 : 0));
    int g = Wrap(cur + dir, _groups.size());
    _groupOn.assign(_groups.size(), 0);
    _groupOn[g] = 1;
    _targetGroup = _shownGroup = g;
    NewChapterRamp();
    Toast("SOLO", GroupTag(g));
}

void MixerLab::ClearSet()
{
    _groupOn.assign(_groups.size(), 0);
    _recalledSet = -1;
    NewChapterRamp();
    Toast("SET", "everything");
}

void MixerLab::RecallSet(int dir)
{
    if (_sets.empty())
    {
        Toast("SETS", "none yet (" + KeyName("set_save") + " saves the groups that are on)");
        return;
    }
    int cur = NamedSetNow() >= 0 ? NamedSetNow() : (_recalledSet >= 0 ? _recalledSet : (dir > 0 ? -1 : 0));
    _recalledSet = Wrap(cur + dir, _sets.size());
    const NamedSet& ns = _sets[_recalledSet];
    _groupOn.assign(_groups.size(), 0);
    for (auto& n : ns.groups)
        for (size_t g = 0; g < _groups.size(); g++)
            if (Lower(_groups[g].name) == Lower(n)) _groupOn[g] = 1;
    std::string autoText;
    if (ns.hasAuto)
    {
        _autoCycle = ns.autoSeconds > 0 || ns.autoDrops > 0 || ns.autoBars > 0;
        _autoDrops = ns.autoDrops;
        _autoBars = ns.autoBars;
        _lastAuto = Now();
        _autoDropCount = 0;
        autoText = _autoCycle ? "   auto " + AutoText() : "   auto off";
    }
    NewChapterRamp();
    Toast("SET", ns.name + ":  " + SetText() + autoText);
}

std::string MixerLab::SaveSetAsNamed()
{
    auto a = ActiveGroups();
    if (a.empty())
    {
        Toast("SETS", "turn some groups on first (Shift 1-9)");
        return "";
    }
    std::vector<std::string> names;
    for (int g : a) names.push_back(_groups[g].name);
    std::string name;
    for (int k = static_cast<int>(_sets.size()) + 1;; k++)
    {
        name = "Set " + std::to_string(k);
        bool taken = false;
        for (auto& s : _sets) taken = taken || Lower(s.name) == Lower(name);
        if (!taken) break;
    }
    std::string autoValue = !_autoCycle ? std::string("off") : _autoDrops == 1 ? std::string("drop")
                          : _autoDrops > 1 ? std::to_string(_autoDrops) + "drops"
                          : _autoBars == 16 ? std::string("phrase")
                          : _autoBars > 0 ? std::to_string(_autoBars) + "bars" : Fmt(AutoPeriod());
    std::string line = name + ": " + Join(names, " + ") + "  auto=" + autoValue;
    if (AppendLine(_setsFile, line))
    {
        Toast("SET SAVED", name + " = " + Join(names, " + "));
        // the app's own list knows it at once (the file is read again in the background)
        NamedSet ns;
        ns.name = name;
        ns.groups = names;
        ns.hasAuto = true;
        ns.autoSeconds = _autoCycle && _autoDrops == 0 && _autoBars == 0 ? AutoPeriod() : 0.0;
        ns.autoDrops = _autoCycle ? _autoDrops : 0;
        ns.autoBars = _autoCycle ? _autoBars : 0;
        _sets.push_back(ns);
        _recalledSet = static_cast<int>(_sets.size()) - 1;
        StartGroupsReload();
        return name;
    }
    Note("Could not write " + _setsFile);
    return "";
}

void MixerLab::SaveComboAsGroup()
{
    std::string base = _parts[kSource].empty() ? "group" : _parts[kSource][_c.sel[kSource]].name + " " +
                                                                _parts[kMotion][_c.sel[kMotion]].name + " " + _parts[kLook][_c.sel[kLook]].name;
    std::string name = base;
    for (int k = 2;; k++)
    {
        bool taken = false;
        for (auto& g : _groups) taken = taken || Lower(g.name) == Lower(name);
        if (!taken) break;
        name = base + " " + std::to_string(k);
    }
    std::string line = name + ":";
    for (int s : GROUP_LINE_ORDER)
    {
        if (IsBackSlot(s) && _c.sel[kBack] == 0) continue; // no back: the group line as it always was
        std::vector<std::string> v;
        if (IsPick(s)) v.push_back(_parts[s][_c.sel[s]].name);
        else
            for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
                if (_c.on[s] >> i & 1ull) v.push_back("+" + _parts[s][i].name);
        line += std::string(" ") + SLOT_GROUPKEY[s] + "=" + Join(v, ",");
    }
    if (AppendLine(_groupsFile, line))
    {
        Toast("GROUP SAVED", std::to_string(_groups.size() + 1) + " " + name + "   (rename it in the panel)");
        StartGroupsReload();
    }
    else
    {
        Note("Could not write " + _groupsFile);
    }
}

void MixerLab::AddPartToGroup()
{
    int g = _targetGroup;
    if (g < 0 && !_fromGroup.empty())
        for (size_t i = 0; i < _groups.size(); i++)
            if (_groups[i].name == _fromGroup) g = static_cast<int>(i);
    if (g < 0 && ActiveGroups().size() == 1) g = ActiveGroups()[0];
    if (g < 0 || g >= static_cast<int>(_groups.size()))
    {
        Toast("GROUP", "pick a group first ([ ] or Shift 1-9)");
        return;
    }
    if (_lastSlot < 0 || _lastIndex < 0 || _lastIndex >= static_cast<int>(_parts[_lastSlot].size()))
    {
        Toast("GROUP", "change a part first, then " + KeyName("group_add") + " adds it");
        return;
    }
    Group& gr = _groups[g];
    const Spec& sp = gr.slots[_lastSlot];
    std::string pname = _parts[_lastSlot][_lastIndex].name;
    if (sp.given && (sp.any || sp.allowed[_lastIndex]))
    {
        Toast("GROUP", GroupTag(g) + " has " + Label(_lastSlot, _lastIndex) + " already");
        return;
    }
    std::string line = gr.name + ":";
    for (int s : GROUP_LINE_ORDER)
    {
        const Spec& x = gr.slots[s];
        std::string raw = x.raw;
        if (s == _lastSlot) raw = x.given && !raw.empty() ? raw + "," + pname : pname;
        else if (!x.given) continue;
        line += std::string(" ") + SLOT_GROUPKEY[s] + "=" + raw;
    }
    if (RewriteLine(_groupsFile, gr.line, gr.text, line))
    {
        Toast("GROUP", GroupTag(g) + "  + " + Label(_lastSlot, _lastIndex));
        StartGroupsReload();
    }
    else
    {
        Toast("GROUP", "mixer_groups.txt changed; try again");
        StartGroupsReload();
    }
}

void MixerLab::BeginEdit(int group)
{
    _edit = Edit();
    _edit.active = true;
    _edit.group = group;
    std::string name = group >= 0 ? _groups[group].name : "New group " + std::to_string(_groups.size() + 1);
    snprintf(_edit.name, sizeof(_edit.name), "%s", name.c_str());
    for (int s = 0; s < kSlots; s++)
    {
        _edit.tick[s].assign(_parts[s].size(), 0);
        if (group < 0) continue;
        const Spec& sp = _groups[group].slots[s];
        if (!sp.given) continue;
        _edit.mode[s] = sp.any ? 1 : 2;
        if (!sp.any)
            for (size_t i = 0; i < _parts[s].size(); i++) _edit.tick[s][i] = sp.always[i] ? 2 : (sp.allowed[i] ? 1 : 0);
    }
}

void MixerLab::BeginRenameSet(int set)
{
    _edit = Edit();
    _edit.active = true;
    _edit.set = set;
    snprintf(_edit.name, sizeof(_edit.name), "%s", _sets[set].name.c_str());
}

void MixerLab::SaveEdit()
{
    std::string name = Trim(_edit.name);
    if (name.empty() || name.find(':') != std::string::npos || name.find('#') != std::string::npos ||
        (_edit.set >= 0 && name.find('+') != std::string::npos))
    {
        Toast("NAME", "needs a name without : or #", true);
        return;
    }
    if (_edit.set >= 0)
    {
        const NamedSet& ns = _sets[_edit.set];
        std::string rest = ns.text.substr(ns.text.find(':'));
        if (RewriteLine(_setsFile, ns.line, ns.text, name + rest)) Toast("SET", "renamed " + name);
        else Toast("SET", "mixer_sets.txt changed; try again", true);
        _edit = Edit();
        StartGroupsReload();
        return;
    }
    for (size_t g = 0; g < _groups.size(); g++)
    {
        if (static_cast<int>(g) != _edit.group && Lower(_groups[g].name) == Lower(name))
        {
            Toast("NAME", "there is a group called " + name + " already", true);
            return;
        }
    }
    std::string line = name + ":";
    for (int s : GROUP_LINE_ORDER)
    {
        if (_edit.group >= 0 && !_edit.touched[s])
        {
            const Spec& sp = _groups[_edit.group].slots[s];
            if (sp.given) line += std::string(" ") + SLOT_GROUPKEY[s] + "=" + sp.raw;
            continue;
        }
        if (_edit.mode[s] == 0) continue;
        std::vector<std::string> v;
        if (_edit.mode[s] == 1) v.push_back("*");
        else
            for (size_t i = 0; i < _parts[s].size(); i++)
                if (_edit.tick[s][i]) v.push_back((_edit.tick[s][i] == 2 && !IsPick(s) ? "+" : "") + _parts[s][i].name);
        if (v.empty() && IsPick(s)) continue;
        line += std::string(" ") + SLOT_GROUPKEY[s] + "=" + Join(v, ",");
    }
    bool ok = _edit.group >= 0 ? RewriteLine(_groupsFile, _groups[_edit.group].line, _groups[_edit.group].text, line)
                               : AppendLine(_groupsFile, line);
    if (ok) Toast("GROUP SAVED", name);
    else Toast("GROUP", "mixer_groups.txt changed; try again", true);
    _edit = Edit();
    StartGroupsReload();
}

// ------------------------------------------------------------------------------------------ every frame

void MixerLab::BeforeRender()
{
    double now = Now();
    _sm.frame++; // smart auto-cycle: SmartTick tells a frame without the lab from a long frame by this
    if (_on && _ready) projectm_bc_set_external(15, BackAmount()); // the ramp brings the back in as the chapter builds
    if (_labJob.valid() && _labJob.wait_for(std::chrono::seconds(0)) == std::future_status::ready)
    {
        auto r = _labJob.get();
        const double asked = _labJobTear;
        _labJobTear = -1.0; // before a remake below sets the next one's
        if (r.first != 0)
        {
            poco_error_f1(_logger, "mixer.py --lab-all failed:\n%s", r.second);
            Note("Mixer Lab: mixer.py --lab-all failed (see the log)");
        }
        else
        {
            size_t before = _parts[kSource].size();
            LabMade(asked);
            if (_on) Toast("LAB", "made again: " + std::to_string(_parts[kSource].size()) + " sources" +
                                      (before != _parts[kSource].size() ? " (was " + std::to_string(before) + ")" : "") +
                                      ", tears and cuts " + TearName(_labTear));
            if (TearStale()) RebuildLab(false); // the lab started again with another amount while it was made
        }
        StartGroupsReload(); // the group wildcards may match new parts
    }
    if (_groupsJob.valid() && _groupsJob.wait_for(std::chrono::seconds(0)) == std::future_status::ready)
    {
        auto r = _groupsJob.get();
        if (r.first == 0) ApplyGroupsJson(r.second);
        else
        {
            poco_error_f1(_logger, "mixer.py --groups-json failed:\n%s", r.second);
            if (!_plPending.empty()) Toast("PLAYLIST", "mixer.py could not read the groups (see the log)", true);
            _plPending.clear();
        }
        if (_groupsReloadAgain)
        {
            _groupsReloadAgain = false;
            StartGroupsReload();
        }
    }
    if (_plJob.valid() && _plJob.wait_for(std::chrono::seconds(0)) == std::future_status::ready)
    {
        auto r = _plJob.get();
        if (r.first == 0) ApplyPlaylistsJson(r.second);
        else
        {
            poco_error_f1(_logger, "mixer.py --playlists-json failed:\n%s", r.second);
            Toast("PLAYLIST", "mixer.py could not read the playlists (see the log)", true);
            _plPending.clear();
        }
        if (_plReloadAgain)
        {
            _plReloadAgain = false;
            StartPlaylistsReload();
        }
    }
    int autoDropsCfg = std::max(0, _config->getInt("autoDrops", 0)); // a change in the settings window wins over Shift+C
    if (autoDropsCfg != _autoDropsCfgSeen)
    {
        _autoDropsCfgSeen = autoDropsCfg;
        _autoDrops = autoDropsCfg;
        if (_autoDrops > 0) _autoBars = 0;
    }
    int autoBarsCfg = std::max(0, _config->getInt("autoBars", 0));
    if (autoBarsCfg != _autoBarsCfgSeen)
    {
        _autoBarsCfgSeen = autoBarsCfg;
        _autoBars = autoBarsCfg;
        if (_autoBars > 0) _autoDrops = 0;
    }
    ReadTempo();
    ReadMood();
    CheckFiles();
    PollControl();
    RemoteTick(); // the phone remote's commands, between frames like the control file's (MixerLabRemote.inc)
    if (!_plPending.empty() && PlaylistsReady())
    {
        std::string a = _plPending;
        _plPending.clear();
        PlaylistAction(a);
    }

    // a drop on the last frame (ReadDrops): the playlist moves on first; auto-cycle counts it if it did not
    bool drop = _dropNow;
    _dropNow = false;
    bool plMoved = _frozen ? false : PlTick(); // the look held: the playlist waits too
    // looks: history (PREVIOUS), play times (throwbacks, thumbnails), the bans file, the drop's bar (the rhythm's energy)
    double tickDt = now - _lastTickAt;
    _thumbLoadsThisFrame = 0;
    if (drop) _dropBar = _barStarts;
    {
        // the tracker's drops count only when they put bar 1 on themselves (a real drop after a breakdown, not a fill)
        static int trackerDrops = 0;
        if (_tempo.drops != trackerDrops)
        {
            trackerDrops = _tempo.drops;
            if (_tempo.anchored) _dropBar = _barStarts;
        }
    }
    HistoryTick();
    WalkStatsTick(tickDt);
    if (_on && static_cast<long>(now * 2) != static_cast<long>(_lastTickAt * 2)) LoadBans();

    if (_on && _ready)
    {
        // the night's memory: what is on screen stays "just seen" while it stays
        static double lastSeen = 0;
        if (now - lastSeen >= 1.0)
        {
            lastSeen = now;
            if (!_seenSource.empty()) _seenAt["s:" + _seenSource] = now;
            if (!_seenGroup.empty()) _seenAt["g:" + _seenGroup] = now;
            int ns = NamedSetNow();
            if (ns >= 0) _seenAt["set:" + _sets[ns].name] = now;
        }
        // the walk between looks, then the look's rhythm (it wins over auto-cycle while a look with one plays)
        int rhythmLook = -1;
        const double smartMovedAt = _sm.movedAt;
        SmartTick(plMoved); // smart auto-cycle (bogCouture.scoreDrives; off: it does nothing)
        const bool smartMoved = _sm.movedAt != smartMovedAt; // it picked anew this frame: auto-cycle waits a frame
        WalkTick(drop && !plMoved);
        const bool rhythmed = RhythmInForce(rhythmLook) != nullptr;
        if (!plMoved) RhythmTick(drop);
        if (_frozen || _calm)
        {
            // the look held (the hold key), or a breakdown's calm look (moodDrives): no auto-cycle
        }
        else if (smartMoved)
        {
            // smart auto-cycle moved on this frame (its own pick): not a second pick on top of it
        }
        else if (rhythmed)
        {
            _lastAuto = now; // the look's rhythm moves it (README: LOOKS AND RHYTHM, which wins)
        }
        else if (_autoCycle && _autoDrops > 0)
        {
            if (drop && !plMoved && ++_autoDropCount >= _autoDrops)
            {
                if (SmartHolding())
                {
                    // smart auto-cycle: inside its stay the drop changes one light row (the count stays where it is, so
                    // the first drop after the stay moves on)
                    bool light[kSlots]{};
                    SmartLightRows(light, nullptr);
                    _sm.why = "drop, inside its stay: one light row";
                    SmartStep(-1, 1, light, "auto-cycle drop: held (" + SmartText() + "), one light row");
                }
                else
                {
                    _sm.why = "auto-cycle: " + AutoText();
                    Pick(true);
                    _autoDropCount = 0;
                    _lastAuto = now;
                }
            }
        }
        else if (_autoCycle && _autoBars > 0)
        {
            // every N bars, on the phrase grid: N = 16 changes on bar 1 of every phrase, 8 on bars 1 and 9, 4 on 1, 5, 9
            // and 13 (counted from bar 1 of the phrase, which the drops set)
            if (_tempo.barStart && !plMoved && ((_tempo.bars % _autoBars) + _autoBars) % _autoBars == 0 && !SmartHolding())
            {
                _sm.why = "auto-cycle: " + AutoText();
                Pick(true);
                _lastAuto = now;
            }
        }
        else if (_autoCycle && now - _lastAuto > AutoPeriod() && !SmartHolding())
        {
            _sm.why = "auto-cycle: " + AutoText();
            Pick(true);
            _lastAuto = now;
        }
        int want = LabFor(_c);
        if (want < 0)
        {
            FitToLab(-1, -1);
            want = LabFor(_c);
        }
        if (want >= 0 && want != _loadedLab)
        {
            Push();
            LoadLab(want, false); // a hard cut: the new lab preset starts from the last frame, so trails carry on
        }
    }
    _lastTickAt = now;
    projectm_bc_set_external(6, _dropPulse ? 1.0 : 0.0);
    projectm_bc_set_external(0, _on ? 1.0 + VeilNow() : 0.0); // bcx1: the float rhythm's veil rides on the lab's on flag
    projectm_bc_set_external(10, _config->getBool("phraseAccents", true) ? 1.0 : 0.0); // bcx11: the lab's bar-1 accent and last-bar fill
    _renderStart = std::chrono::steady_clock::now();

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
    if (_framesToTime == 3) _labDrawnAt = Now(); // the first frame after a lab load is drawn: smart's settle starts now
    ReadDrops();
    // a look's thumbnail: the frame just drawn, before the HUD goes on it
    if (!_thumbWant.empty() && _thumbAt >= 0 && Now() >= _thumbAt && _on && _ready && Now() - _labLoadedAt > 1.5) CaptureThumb();
    ScoreTick(); // smart auto-cycle: a small copy of the picture, 20 times a second (nothing with the switch off)
    DrawGate(); // the beat gate: black between the beats (after the thumbnail, which wants the picture)
    // BOG_TEMPO_DEBUG=1 (tests): q5-q8 of the preset on screen once a second, for a test preset that copies bt_* there
    static const bool debugQ = getenv("BOG_TEMPO_DEBUG") != nullptr;
    if (debugQ && Now() - _debugQAt >= 1.0)
    {
        _debugQAt = Now();
        poco_information(_logger, Poco::format("tempo debug: q5 %.3f q6 %.3f q7 %.3f q8 %.3f q9 %.3f q10 %.0f q23 %.3f",
                                               projectm_bc_get_q(_projectM, 5), projectm_bc_get_q(_projectM, 6), projectm_bc_get_q(_projectM, 7),
                                               projectm_bc_get_q(_projectM, 8), projectm_bc_get_q(_projectM, 9), projectm_bc_get_q(_projectM, 10),
                                               projectm_bc_get_q(_projectM, 23)));
    }
    // the lab's bar-1 accent (LAB_FRAME in mixer.py): say in the log whether the capped flash took it
    if (_on && _tempo.phraseStart)
    {
        _accentQ10 = projectm_bc_get_q(_projectM, 10);
        _accentCheck = Now() + 0.2;
    }
    if (_accentCheck > 0 && Now() >= _accentCheck)
    {
        _accentCheck = 0;
        double q10 = projectm_bc_get_q(_projectM, 10), q23 = projectm_bc_get_q(_projectM, 23);
        std::string how = !_config->getBool("phraseAccents", true) ? "off"
                          : q10 - _accentQ10 >= 0.5 ? "fired on bar 1"
                          : q23 > 0.15 ? "joined the kick's flash on bar 1" : "not taken (no beat heard)";
        poco_information(_logger, Poco::format("phrase accent: %s (capped flashes +%.0f, surge %.2f)", how, q10 - _accentQ10, q23));
    }
    if (_framesToTime > 0)
    {
        double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - _renderStart).count();
        poco_information_f2(_logger, "lab: frame %d after the load took %.0f ms", 4 - _framesToTime, ms);
        _framesToTime--;
    }
    if (_dropPulse)
    {
        _dropPulse = false;
        Toast("DROP", "");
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
    _currentPresetPath = presetPath;
    if (_on)
    {
        LeaveLab(false); // N, P, Backspace, the menu, the mouse wheel... all leave the lab for the playlist
    }
    if (_plOn && !_plSwitching)
    {
        // N, P and the rest work during a playlist too: what they pick plays until this entry's time is up
        poco_information_f1(_logger, "playlist: the preset was changed by hand (%s); the entry carries on", s);
    }
}

// ------------------------------------------------------------------------------------------ the beat clock

void MixerLab::ReadTempo()
{
    auto& tr = BogCouture::AppTempo();
    double low = std::max(60.0, std::min(200.0, _config->getDouble("tempoLow", 120.0)));
    if (low != _tempoLowSeen)
    {
        _tempoLowSeen = low;
        tr.SetRange(low);
    }
    double off = std::max(-500.0, std::min(500.0, _config->getDouble("tempoOffsetMs", 0.0)));
    if (off != _tempoOffsetSeen)
    {
        // the setting is where the nudge keys start from (a change in the settings window puts it back there)
        tr.Nudge((off - (_tempoOffsetSeen < -1e8 ? 0.0 : _tempoOffsetSeen)) * 0.001);
        _tempoOffsetSeen = off;
    }
    _tempo = tr.Read(BogCouture::TempoClock());
    for (auto& line : tr.TakeLog()) poco_information(_logger, line);
    if (_tempo.barStart) _barStarts++;
    if (_tempo.phraseStart)
    {
        char b[96];
        snprintf(b, sizeof(b), "phrase starts (bar 1) at %.3f s, %.1f BPM%s", Now(), _tempo.bpm, _tempo.locked ? "" : ", counting on");
        poco_information(_logger, b);
    }
    // every preset sees the same clock (our libprojectM patch: per-frame variables and shader defines bt_*)
    const BogCouture::TempoState& t = _tempo;
    double lock = !t.everLocked ? 0.0 : t.locked ? std::max(0.5, t.confidence) : 0.25; // 0: no tempo yet; 0.25: counting on
    double v[12] = {t.bpm, t.phase, static_cast<double>(t.beatInBar + 1), static_cast<double>(t.barInPhrase + 1), t.barPos, t.phrasePos,
                    t.beats, static_cast<double>(t.bars), lock, t.beatStart ? 1.0 : 0.0, t.barStart ? 1.0 : 0.0, t.phraseStart ? 1.0 : 0.0};
    for (int i = 0; i < 12; i++) projectm_bc_set_tempo(i, v[i]);
}

std::string MixerLab::TempoText() const
{
    const auto& t = _tempo;
    char b[96];
    if (!t.everLocked) snprintf(b, sizeof(b), "--- BPM");
    else snprintf(b, sizeof(b), "%.1f BPM%s", t.bpm, t.manual ? " tapped" : !t.locked ? " (counting on)" : "");
    std::string s = b;
    snprintf(b, sizeof(b), "   bar %d/16", t.barInPhrase + 1);
    return s + b;
}

float MixerLab::DrawBeatDots(ImDrawList* dl, float x, float y, float size, float alpha) const
{
    // four dots, the beat in the bar lit (bar 1 of the phrase: the first one a little bigger)
    float r = size * 0.22f, step = size * 0.62f;
    for (int i = 0; i < 4; i++)
    {
        bool lit = i == _tempo.beatInBar;
        float rr = (i == 0 && _tempo.barInPhrase == 0) ? r * 1.3f : r;
        ImVec2 c(x + r * 1.3f + i * step, y + size * 0.55f);
        if (lit)
        {
            float fade = static_cast<float>(1.0 - 0.6 * _tempo.phase);
            dl->AddCircleFilled(c, rr, ImGui::GetColorU32(Alpha(ACCENT, alpha * fade)));
        }
        else
        {
            dl->AddCircle(c, rr, ImGui::GetColorU32(Alpha(DIM, alpha * 0.8f)), 0, std::max(1.0f, size * 0.06f));
        }
    }
    return r * 2.6f + 3 * step;
}

void MixerLab::TempoAction(const std::string& action)
{
    auto& tr = BogCouture::AppTempo();
    double now = BogCouture::TempoClock();
    std::string what;
    if (action == "tempo_tap")
    {
        int n = tr.Tap(now);
        what = n < 4 ? "tap " + std::to_string(n) + "/4" : "tapped";
    }
    else if (action == "tempo_auto") { tr.Auto(); what = "from the audio"; }
    else if (action == "bar_one") { tr.BarOne(now); what = "bar 1 now"; }
    else if (action == "beat_one") { tr.BeatOne(now); what = "beat 1 now"; }
    else if (action == "nudge_earlier") { tr.Nudge(+0.010); what = "nudge earlier"; }
    else if (action == "nudge_later") { tr.Nudge(-0.010); what = "nudge later"; }
    else if (action == "beat_back") { tr.ShiftBeat(-1); what = "count back a beat"; }
    else if (action == "beat_on") { tr.ShiftBeat(+1); what = "count on a beat"; }
    else if (action == "tempo_halve") { tr.Halve(); what = "halved"; }
    else if (action == "tempo_double") { tr.Double(); what = "doubled"; }
    for (auto& line : tr.TakeLog()) poco_information(_logger, line);
    char b[48] = "";
    if (action.rfind("nudge", 0) == 0) snprintf(b, sizeof(b), "   (%+.0f ms)", _tempo.offsetMs + (action == "nudge_earlier" ? 10 : -10));
    Toast("TEMPO", what + b); // DrawToast adds the live tempo, bar and beat dots to a TEMPO toast
    poco_information_f1(_logger, "tempo key: %s", action);
}

// ------------------------------------------------------------------------------------------ the beat gate

bool MixerLab::GateOn() const
{
    // bogCouture.gate, read as it goes (the keys, the phone and the settings file all set it)
    try
    {
        return _config->getBool("gate", false);
    }
    catch (Poco::Exception&)
    {
        return false; // neither true nor false: off
    }
}

double MixerLab::GateLength() const
{
    // bogCouture.gateLength: the part of each beat that shows the picture
    double v = 0.4;
    try
    {
        v = _config->getDouble("gateLength", 0.4);
    }
    catch (Poco::Exception&)
    {
    }
    if (!(v > 0.0)) v = 0.4; // 0, less, or not a number: the default
    return std::max(0.05, std::min(1.0, v));
}

std::string MixerLab::GateLengthName() const
{
    // short, medium or long; any other length as its number
    double v = GateLength();
    for (size_t i = 0; i < sizeof(GATE_LENGTHS) / sizeof(GATE_LENGTHS[0]); i++)
        if (std::fabs(v - GATE_LENGTHS[i]) < 0.005) return GATE_LENGTH_NAMES[i];
    return Fmt(v);
}

std::string MixerLab::GateText() const
{
    // the HUD's line while the gate is on: GATE 0.4 (and that it is open, while no beat is heard)
    return Fmt(GateLength()) + (_tempo.locked ? "" : "  open: no beat") + "   (" + KeyName("gate") + ")";
}

bool MixerLab::GateShut() const
{
    // black now: the gate is on, the beat is being heard, and this beat's picture has had its time. Without a tempo
    // lock the gate stays open: a lost beat must never black the show out.
    return GateOn() && _tempo.locked && _tempo.phase >= GateLength();
}

void MixerLab::SetGate(bool on, double length)
{
    // the gate on or off (for this run only: it starts off every time), and its length (kept in the settings file)
    length = std::max(0.05, std::min(1.0, length > 0.0 ? length : 0.4));
    const bool wasOn = GateOn();
    const bool lengthChanged = std::fabs(length - GateLength()) > 1e-6;
    bool saved = true;
    if (on != wasOn)
    {
        _config->setBool("gate", on);
    }
    if (lengthChanged)
    {
        _config->setString("gateLength", Fmt(length));
        saved = SaveSetting("gateLength", Fmt(length)) && saved;
    }
    const std::string name = GateLengthName();
    std::string line = "Gate off", toast = "off";
    if (on)
    {
        line = "Gate on, " + name + " (the picture for " + Fmt(GateLength()) + " of each beat)";
        toast = "on, " + name;
        if (!_tempo.locked)
        {
            line += "; no beat is heard now, so the picture stays";
            toast += "   (no beat heard: the picture stays)";
        }
    }
    else if (lengthChanged)
    {
        line = "Gate off; its length is now " + name + " (" + Fmt(GateLength()) + " of each beat)";
        toast = name + "   (the gate is off)";
    }
    poco_information(_logger, line + (saved ? "" : " (not saved: no settings file)"));
    Toast("GATE", toast);
}

void MixerLab::GateAction(const std::string& action)
{
    if (action == "gate")
    {
        SetGate(!GateOn(), GateLength());
        return;
    }
    // gate_length: round short, medium, long (from a length of its own: the next one longer)
    const double now = GateLength();
    const size_t n = sizeof(GATE_LENGTHS) / sizeof(GATE_LENGTHS[0]);
    double next = GATE_LENGTHS[0];
    for (size_t i = n; i-- > 0;)
        if (GATE_LENGTHS[i] > now + 0.005) next = GATE_LENGTHS[i];
    SetGate(GateOn(), next);
}

void MixerLab::DrawGate()
{
    // The beat gate (AfterRender): while it is shut, the picture just drawn is cleared to black, a hard cut. Framebuffer
    // 0 is the window's back buffer, and at this point it holds the finished picture at either render size: projectM
    // drew straight into it, or into RenderLoop's smaller framebuffer, which EndScaledFrame has already scaled up into
    // it. projectM's own buffers (the feedback picture) are not touched, so the visual moves on behind the gate; the
    // HUD, the panels and the toasts are drawn after this, on the black. glClear takes no notice of the viewport, only
    // of the scissor box and the colour mask, so those are opened for it and put back, with the clear colour.
    if (!GateShut()) return;
    GLint prevDraw = 0;
    GLfloat prevClear[4] = {0.0f, 0.0f, 0.0f, 0.0f};
    GLboolean prevMask[4] = {GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE};
    glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING, &prevDraw);
    glGetFloatv(GL_COLOR_CLEAR_VALUE, prevClear);
    glGetBooleanv(GL_COLOR_WRITEMASK, prevMask);
    const GLboolean prevScissor = glIsEnabled(GL_SCISSOR_TEST);
    if (prevDraw != 0) glBindFramebuffer(GL_DRAW_FRAMEBUFFER, 0);
    if (prevScissor) glDisable(GL_SCISSOR_TEST);
    glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);
    glClearColor(0.0f, 0.0f, 0.0f, 1.0f);
    glClear(GL_COLOR_BUFFER_BIT);
    glClearColor(prevClear[0], prevClear[1], prevClear[2], prevClear[3]);
    glColorMask(prevMask[0], prevMask[1], prevMask[2], prevMask[3]);
    if (prevScissor) glEnable(GL_SCISSOR_TEST);
    if (prevDraw != 0) glBindFramebuffer(GL_DRAW_FRAMEBUFFER, static_cast<GLuint>(prevDraw));
}

// ------------------------------------------------------------------------------------------ mood and chapters

void MixerLab::OpenMoodLog()
{
    // next to the app's own log (~/Library/Logs; the test rig's settings folder with BOG_SETTINGS_DIR), kept across
    // starts: each start adds a "session" line. Past 5 MB the old one is kept as .1.
    if (_moodLog.is_open()) return;
    std::string dir;
    auto& app = Poco::Util::Application::instance();
    std::string main = app.config().getString("logging.channels.file.path", "");
    if (BogCouture::SettingsDirOverridden() || main.empty()) dir = BogCouture::SupportDir();
    else dir = main.substr(0, main.find_last_of('/') + 1);
    _moodLogPath = dir + app.config().getString("application.baseName", "Bog Couture") + " mood.log";
    struct stat st{};
    if (stat(_moodLogPath.c_str(), &st) == 0 && st.st_size > 5 * 1024 * 1024) rename(_moodLogPath.c_str(), (_moodLogPath + ".1").c_str());
    _moodLog.open(_moodLogPath, std::ios::app);
    char b[220];
    snprintf(b, sizeof(b), "==== session: mood drives chapters %s; window %.0f s, a new mood holds %.0f s, chapters %.1f-%.1f min, no repeats %s (%.0f min)",
             _config->getBool("moodDrives", false) ? "ON" : "off (log only)", _config->getDouble("moodWindow", 40.0),
             _config->getDouble("moodHoldSeconds", 40.0), _config->getDouble("chapterMinMinutes", 4.5), _config->getDouble("chapterMaxMinutes", 10.0),
             _config->getBool("noRepeat", true) ? "on" : "off", _config->getDouble("noRepeatMinutes", 20.0));
    MoodLog(b);
    poco_information(_logger, "mood: logging to " + _moodLogPath);
}

void MixerLab::MoodLog(const std::string& line)
{
    if (!_moodLog.is_open()) return;
    time_t t = time(nullptr);
    char ts[32];
    strftime(ts, sizeof(ts), "%Y-%m-%d %H:%M:%S", localtime(&t));
    _moodLog << ts << "  " << line << "\n";
    _moodLog.flush();
}

std::string MixerLab::MoodText(bool full) const
{
    using namespace BogCouture;
    const MoodRead& r = _mood;
    std::string s;
    char b[160];
    if (!r.warm) s = "listening...";
    else
    {
        if (r.rising >= 0) snprintf(b, sizeof(b), "%s, %s rising", MoodName(r.mood), MoodName(r.rising));
        else snprintf(b, sizeof(b), "%s %.0f%%", MoodName(r.mood), r.confidence * 100);
        s = b;
    }
    if (r.breakdown) s += "  breakdown";
    int cm = _director.ChapterMood();
    const bool drives = _config->getBool("moodDrives", false);
    if (drives && _chapterApplied && _chapterMood >= 0 && !_chapterName.empty())
    {
        // the chapter on screen: "dark · Oxblood 1:20" (its mood, when the read is another: "dark 80% · chaotic: Oxblood 1:20")
        double t = Now() - _chapterAppliedAt;
        std::string name = (_chapterMood == (r.warm ? r.mood : -1) ? std::string() : std::string(MoodName(_chapterMood)) + ": ") + ChapterShortName();
        if (r.warm && r.rising < 0 && _chapterMood == r.mood && !full) s = MoodName(r.mood);
        snprintf(b, sizeof(b), " \xC2\xB7 %s %d:%02d", name.c_str(), static_cast<int>(t) / 60, static_cast<int>(t) % 60);
        s += b;
        if (_director.Pending()) s += std::string(" -> ") + MoodName(_director.PendingMood());
        else if (full && _director.Candidate() >= 0)
        {
            snprintf(b, sizeof(b), " (%s for %.0f s)", MoodName(_director.Candidate()), Now() - _director.CandidateSince());
            s += b;
        }
    }
    else if (cm >= 0)
    {
        double t = Now() - _director.ChapterStart();
        snprintf(b, sizeof(b), "   chapter %s %d:%02d", MoodName(cm), static_cast<int>(t) / 60, static_cast<int>(t) % 60);
        s += b;
        if (_director.Pending()) s += std::string(" -> ") + MoodName(_director.PendingMood());
        else if (full && _director.Candidate() >= 0)
        {
            snprintf(b, sizeof(b), " (%s for %.0f s)", MoodName(_director.Candidate()), Now() - _director.CandidateSince());
            s += b;
        }
    }
    if (_frozen) s += "   HELD";
    if (!drives) s += "   (log only)";
    else if (_plOn) s += "   (the playlist wins)";
    else if (!_chapterApplied) s += _on ? "   (a chapter on the next bar)" : "   (chapters in the lab)";
    return s;
}

void MixerLab::ReadMood()
{
    using namespace BogCouture;
    auto& md = AppMood();
    double win = std::max(20.0, std::min(120.0, _config->getDouble("moodWindow", 40.0)));
    if (win != _moodWindowSeen)
    {
        _moodWindowSeen = win;
        md.SetWindow(win);
    }
    _director.config.holdSeconds = std::max(5.0, _config->getDouble("moodHoldSeconds", 40.0));
    _director.config.sparseHold = std::max(_director.config.holdSeconds, 90.0);
    _director.config.minChapter = std::max(0.0, _config->getDouble("chapterMinMinutes", 4.5)) * 60.0;
    _director.config.maxChapter = std::max(0.0, _config->getDouble("chapterMaxMinutes", 10.0)) * 60.0;
    _mood = md.Update(TempoClock(), _tempo);
    OpenMoodLog();
    for (auto& line : md.TakeLog())
    {
        poco_information(_logger, "mood: " + line);
        MoodLog(line);
    }
    const bool drives = _config->getBool("moodDrives", false);
    if (!_drivesInit)
    {
        _drivesInit = true;
        _drivesSeen = drives;
        if (drives) MoodDrivesChanged(true, true, "the setting, at start");
    }
    else if (drives != _drivesSeen) MoodDrivesChanged(drives, false, "a setting changed");
    bool next = _chapterNext;
    _chapterNext = false;
    // moodDrives is on and what is on screen is not its chapter (it was just turned on, or the last chapter came while
    // a playlist was playing or outside the lab): a chapter for the mood now, on the next bar, as the next-chapter key
    // does. The director's chapter (and the shortest-chapter time) starts again from it, so log-only time never counts.
    if (drives && _wantChapter && !next && _mood.warm && _on && _ready && !_plOn && !_frozen && !_walkOn)
    {
        next = true;
        _catchUp = true;
        _wantChapter = false;
    }
    DirectorEvent ev = _director.Tick(Now(), _mood, _tempo, next);
    if (ev.kind == DirectorEvent::kSwitch)
    {
        if (_catchUp)
        {
            ev.why = "mood drives chapters came on";
            ev.byHand = false;
            _catchUp = false;
        }
        std::string line = std::string("CHAPTER ") + MoodName(ev.mood) + " (from " + MoodName(ev.from) + "): " + ev.why + "; landed on " + ev.landed;
        bool act = _on && _ready && (drives || ev.byHand) && !_plOn && !_walkOn;
        if (act && _frozen)
        {
            _missedChapter = ev.mood;
            _chapterApplied = false;
            line += "  [the look is held: it comes when it is let go]";
        }
        else if (act) ApplyChapter(ev.mood, ev.why, ev.byHand);
        else
        {
            _chapterApplied = false;
            if (drives) _wantChapter = true; // it comes when the playlist stops, or in the lab
            line += !drives ? "  [log only]" : !_on ? "  [not in the lab: it comes in the lab]" : _plOn ? "  [the playlist is playing: it comes when it stops]"
                    : _walkOn ? "  [the walk is on: it picks the looks]" : "  [the lab is not ready]";
        }
        if (!_chapterName.empty() && act && !_frozen) line += "  -> " + _chapterName;
        poco_information(_logger, "mood: " + line);
        MoodLog(line);
    }
    else if (ev.kind == DirectorEvent::kCalmOn || ev.kind == DirectorEvent::kCalmOff)
    {
        bool on = ev.kind == DirectorEvent::kCalmOn;
        bool act = drives && _on && _ready && !_frozen && !_plOn;
        std::string line = std::string(on ? "calm: a breakdown inside the " : "calm over: the drop, back to the ") + MoodName(ev.mood) + " chapter" +
                           (act ? "" : "  [log only]");
        if (act || (!on && _calm)) ApplyCalm(on);
        MoodLog(line);
        poco_information(_logger, "mood: " + line);
    }
    if (_mood.changeover) _logChangeovers++;
    // every 10 s: the read, in full
    if (_mood.warm && Now() - _moodLogAt >= 10.0)
    {
        _moodLogAt = Now();
        const MoodFeatures& f = _mood.f;
        char b[600];
        snprintf(b, sizeof(b),
                 "read %-7s %3.0f%%%s  [dark %.2f bright %.2f sparse %.2f chaotic %.2f driving %.2f]  level %+.1f dB  bass %.1f top %.1f  "
                 "kicks %.1f snares %.1f hats %.1f /s  noise %.2f  tempo %.1f (held %.0f%%)  irregular %.2f%s  chapter %s %d:%02d%s",
                 MoodName(_mood.mood), _mood.confidence * 100,
                 _mood.rising >= 0 ? (std::string(" (") + MoodName(_mood.rising) + " rising)").c_str() : "", _mood.scores[0], _mood.scores[1], _mood.scores[2], _mood.scores[3], _mood.scores[4],
                 f.loudRel, f.bass, f.high, f.kicks, f.snares, f.hats, f.noise, f.bpm, f.lockFrac * 100, f.irregular,
                 _mood.breakdown ? "  BREAKDOWN" : "", MoodName(_director.ChapterMood()),
                 _director.ChapterMood() < 0 ? 0 : static_cast<int>(Now() - _director.ChapterStart()) / 60,
                 _director.ChapterMood() < 0 ? 0 : static_cast<int>(Now() - _director.ChapterStart()) % 60,
                 _frozen ? "  (look held)" : "");
        MoodLog(b);
    }
}

void MixerLab::ApplyChapter(int mood, const std::string& why, bool byHand)
{
    using namespace BogCouture;
    // the sets tagged with the mood (their own mood= or their groups'), else the groups tagged with it, else any named
    // set, by freshness (a set played lately comes back less); not the one playing, if there is another
    const double cool = std::max(1.0, _config->getDouble("noRepeatMinutes", 20.0)) * 60.0;
    const bool memory = _config->getBool("noRepeat", true);
    int cur = NamedSetNow();
    struct C
    {
        int set, group;
        double w;
    };
    std::vector<C> pool;
    auto has = [&](const std::vector<int>& v) { return std::find(v.begin(), v.end(), mood) != v.end(); };
    for (size_t i = 0; i < _sets.size(); i++)
        if (has(_sets[i].moods)) pool.push_back({static_cast<int>(i), -1, memory ? Freshness("set:" + _sets[i].name, cool) : 1.0});
    std::string from = "sets tagged " + std::string(MoodName(mood));
    if (pool.empty())
    {
        for (size_t g = 0; g < _groups.size(); g++)
            if (has(_groups[g].moods)) pool.push_back({-1, static_cast<int>(g), memory ? Freshness("chg:" + _groups[g].name, cool) : 1.0});
        from = "groups tagged " + std::string(MoodName(mood));
    }
    if (pool.empty())
    {
        for (size_t i = 0; i < _sets.size(); i++) pool.push_back({static_cast<int>(i), -1, memory ? Freshness("set:" + _sets[i].name, cool) : 1.0});
        from = "any named set (none tagged " + std::string(MoodName(mood)) + ")";
    }
    if (pool.size() > 1)
    {
        std::vector<C> others;
        for (auto& p : pool)
            if (!(p.set >= 0 && p.set == cur) && !(p.group >= 0 && ActiveGroups() == std::vector<int>{p.group})) others.push_back(p);
        if (!others.empty()) pool = others;
    }
    _chapterMood = mood;
    if (pool.empty())
    {
        _chapterName = "(no named sets: a fresh look from the set on)";
        NewChapterRamp();
        Pick(true, false, true);
    }
    else
    {
        double sum = 0;
        for (auto& p : pool) sum += p.w;
        double r = std::uniform_real_distribution<double>(0.0, sum)(_rng);
        size_t i = 0;
        for (; i + 1 < pool.size() && r > pool[i].w; i++) r -= pool[i].w;
        const C& pk = pool[i];
        _groupOn.assign(_groups.size(), 0);
        if (pk.set >= 0)
        {
            const NamedSet& ns = _sets[pk.set];
            for (auto& n : ns.groups)
                for (size_t g = 0; g < _groups.size(); g++)
                    if (Lower(_groups[g].name) == Lower(n)) _groupOn[g] = 1;
            _recalledSet = pk.set;
            if (ns.hasAuto)
            {
                _autoCycle = ns.autoSeconds > 0 || ns.autoDrops > 0 || ns.autoBars > 0;
                _autoDrops = ns.autoDrops;
                _autoBars = ns.autoBars;
            }
            _chapterName = "set " + ns.name;
            _seenAt["set:" + ns.name] = Now();
        }
        else
        {
            _groupOn[pk.group] = 1;
            _recalledSet = -1;
            _chapterName = "group " + _groups[pk.group].name;
            _seenAt["chg:" + _groups[pk.group].name] = Now();
        }
        _lastAuto = Now();
        _autoDropCount = 0;
        NewChapterRamp();
        Pick(true, false, true); // the first pick keeps the source or the palette of the look going out
    }
    _calm = false;
    _chapterApplied = true;
    _chapterAppliedAt = Now();
    _wantChapter = false;
    poco_information(_logger, "chapter: " + std::string(MoodName(mood)) + " -> " + _chapterName + " (from " + from + "; " + why + ")");
    if (byHand || _chapterToast) Toast("CHAPTER", std::string(MoodName(mood)) + ": " + ChapterShortName());
    _chapterToast = false;
}

std::string MixerLab::ChapterShortName() const
{
    // "set Oxblood" -> "Oxblood", "group 2 Beasts" -> "2 Beasts"
    if (_chapterName.rfind("set ", 0) == 0) return _chapterName.substr(4);
    if (_chapterName.rfind("group ", 0) == 0) return _chapterName.substr(6);
    return _chapterName;
}

void MixerLab::MoodDrivesChanged(bool on, bool start, const std::string& from)
{
    // moodDrives changed (the menu, the settings window, a test's "set", or the setting at start). On: a chapter for
    // the mood now (ReadMood, on the next bar), with a toast; if a playlist is playing it wins, and the toast says so.
    _drivesSeen = on;
    if (on)
    {
        _wantChapter = true;
        _chapterToast = true;
        if (_plOn) Toast("MOOD", "a playlist is playing, it wins (" + KeyName("playlist") + " to stop it)");
        else if (!_on && !start) Toast("MOOD", "chapters play in the Mixer Lab (" + KeyName("lab") + ")");
        else if (!_mood.warm && !start) Toast("MOOD", "chapters on: the first when the mood is heard (about " +
                                                     std::to_string(static_cast<int>(_config->getDouble("moodWindow", 40.0))) + " s of music)");
        else if (!start) Toast("MOOD", std::string("chapters on: ") + BogCouture::MoodName(_mood.mood) + (_tempo.locked ? ", on the next bar" : ""));
    }
    else
    {
        _wantChapter = false;
        _chapterToast = false;
        if (!start) Toast("MOOD", "chapters off: the mood is only logged");
    }
    OpenMoodLog();
    MoodLog(std::string("mood drives chapters: ") + (on ? "ON" : "off (log only)") + " (" + from + ")" +
            (on && _plOn ? "; a playlist is playing: it wins, the chapter comes when it stops" : ""));
    poco_information(_logger, std::string("mood: mood drives chapters ") + (on ? "ON" : "off") + " (" + from + ")");
}

bool MixerLab::SavedMoodDrives() const
{
    // what the settings file says (bogCouture.moodDrives), or the default (off) without one
    std::string file = Poco::Util::Application::instance().config().getString("app.UserConfigurationFile", "");
    std::ifstream f(file);
    std::string line;
    bool v = false;
    while (std::getline(f, line))
    {
        size_t a = line.find_first_not_of(" \t");
        if (a == std::string::npos || line.compare(a, 21, "bogCouture.moodDrives") != 0) continue;
        size_t eq = line.find_first_of("=:", a + 21);
        if (eq == std::string::npos || line.find_first_not_of(" \t", a + 21) != eq) continue;
        std::string val = Lower(line.substr(eq + 1));
        val.erase(0, val.find_first_not_of(" \t"));
        v = val.rfind("true", 0) == 0 || val.rfind("1", 0) == 0 || val.rfind("yes", 0) == 0 || val.rfind("on", 0) == 0;
    }
    return v;
}

bool MixerLab::SaveMoodDrives(bool on)
{
    // writes only the line bogCouture.moodDrives in the settings file (the rest of it as it was), and the same into the
    // settings window's copy, so its Save Settings keeps it
    return SaveSetting("moodDrives", on ? "true" : "false");
}

bool MixerLab::SaveSetting(const std::string& key, const std::string& value)
{
    // one line, bogCouture.<key>, in the settings file (the rest of it as it was), and the same into the settings
    // window's copy, so its Save Settings keeps it. The test rig's runs write their own folder's file (BOG_SETTINGS_DIR).
    std::string file = Poco::Util::Application::instance().config().getString("app.UserConfigurationFile", "");
    if (file.empty()) return false;
    const std::string name = "bogCouture." + key;
    std::vector<std::string> lines;
    {
        std::ifstream f(file);
        std::string line;
        while (std::getline(f, line)) lines.push_back(line);
    }
    std::string want = name + " = " + value;
    bool done = false;
    for (auto& line : lines)
    {
        size_t a = line.find_first_not_of(" \t");
        if (a == std::string::npos || line.compare(a, name.size(), name) != 0) continue;
        size_t eq = line.find_first_of("=:", a + name.size());
        if (eq == std::string::npos || line.find_first_not_of(" \t", a + name.size()) != eq) continue;
        line = want;
        done = true;
    }
    if (!done) lines.push_back(want);
    std::string tmp = file + ".tmp";
    {
        std::ofstream o(tmp);
        if (!o) return false;
        for (auto& line : lines) o << line << "\n";
        if (!o) return false;
    }
    if (rename(tmp.c_str(), file.c_str()) != 0) return false;
    ProjectMSDLApplication::instance().UserConfiguration()->setString(name, value);
    poco_information(_logger, "settings: " + want + " saved in " + file);
    return true;
}

// ------------------------------------------------------------------------------------------ random rows

std::string MixerLab::LockedText() const
{
    std::vector<std::string> v;
    for (int s = 0; s < kSlots; s++)
        if (!_rollRow[s]) v.push_back(SLOT_TITLE[s]);
    return Join(v, ", ");
}

void MixerLab::SetRow(int slot, bool rolls, bool toast)
{
    // a row on (random picks change it) or locked (it keeps its part); saved in the settings file at once
    if (slot < 0 || slot >= kSlots) return;
    _rollRow[slot] = rolls;
    _rowCursor = slot;
    std::vector<std::string> locked;
    for (int s = 0; s < kSlots; s++)
        if (!_rollRow[s]) locked.push_back(SLOT_GROUPKEY[s]);
    std::string value = Join(locked, " ");
    _config->setString("randomLocked", value);
    bool saved = SaveSetting("randomLocked", value);
    poco_information(_logger, std::string("random rows: ") + SLOT_TITLE[slot] + (rolls ? " on" : " locked") + "; locked now: " +
                                  (LockedText().empty() ? "none" : LockedText()) + (saved ? "" : " (not saved: no settings file)"));
    if (toast) Toast("RANDOM", std::string(SLOT_TITLE[slot]) + (rolls ? " on" : " locked"));
}

void MixerLab::AllRowsOn()
{
    for (int s = 0; s < kSlots; s++) _rollRow[s] = true;
    _config->setString("randomLocked", "");
    SaveSetting("randomLocked", "");
    poco_information(_logger, "random rows: all on");
    Toast("RANDOM", "every row on");
}

void MixerLab::ApplyCalm(bool on)
{
    // a breakdown inside a chapter (moodDrives): the look loses its optional folds and posts and auto-cycle waits;
    // on the drop, a new pick from the chapter
    if (on == _calm) return;
    _calm = on;
    if (!_on || !_ready) return;
    if (on)
    {
        int g = -1;
        for (size_t k = 0; k < _groups.size(); k++)
            if (_groups[k].name == _fromGroup) g = static_cast<int>(k);
        for (int s : {kGeom, kPost})
            for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
            {
                bool always = g >= 0 && _groups[g].slots[s].given && i < _groups[g].slots[s].always.size() && _groups[g].slots[s].always[i];
                if (!always) _c.on[s] &= ~(1ull << i);
            }
        RequiresFix(_c, -1, -1, true);
        Push();
    }
    else
    {
        Pick(true);
        _lastAuto = Now();
    }
}

void MixerLab::MoodAction(const std::string& action)
{
    if (action == "intensity_more") { MoreLess(+1); return; }
    if (action == "intensity_less") { MoreLess(-1); return; }
    if (action == "look_hold")
    {
        _holdDownAt = Now();
        _holdHeld = true;
        _frozen = !_frozen;
        if (_frozen) ScoreMark(0.9, 3.0, "held");
        if (!_frozen && _missedChapter >= 0 && _on)
        {
            int m = _missedChapter;
            _missedChapter = -1;
            ApplyChapter(m, "came while the look was held", false);
        }
        Toast("HOLD", _frozen ? "the look is held (" + KeyName("look_hold") + " again, or let go if held down)" : "let go");
        poco_information(_logger, std::string("hold: ") + (_frozen ? "the look is held" : "let go"));
        return;
    }
    if (action == "chapter_next")
    {
        if (!_on)
        {
            Toast("CHAPTER", "in the lab only (" + KeyName("lab") + ")");
            return;
        }
        _chapterNext = true;
        _frozen = false;
        Toast("CHAPTER", std::string("next: ") + BogCouture::MoodName(_mood.warm ? _mood.mood : _director.ChapterMood()) + (_tempo.locked ? ", on the next bar" : ""));
        return;
    }
    if (action == "mood_show")
    {
        Toast("MOOD", MoodText(true));
        return;
    }
    if (action == "memory_reset")
    {
        ClearMemory();
        Toast("MEMORY", "cleared: every source and combination is fresh again");
        MoodLog("memory cleared by hand");
        return;
    }
}

// ------------------------------------------------------------------------------------------ drops and playlists

void MixerLab::ReadDrops()
{
    // q24 is the drop count of the shared engine (FRAME in build_presets.py, in every pack and lab preset): it steps up
    // by one on the frame of each drop. A new preset starts it again from 0, so only a step of exactly one counts.
    double q = projectm_bc_get_q(_projectM, 24);
    if (std::fabs(q - _lastQ24 - 1.0) < 0.01)
    {
        _drops++;
        _dropNow = true;
        double unixTime = std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count();
        std::string where = _on && _loadedLab >= 0 && _loadedLab < static_cast<int>(_labs.size()) ? "lab " + _labs[_loadedLab].file : _currentPreset;
        char b[512];
        snprintf(b, sizeof(b), "drop %ld at %.3f s (unix %.3f), in %s", _drops, Now(), unixTime, where.c_str());
        poco_information(_logger, b);
    }
    _lastQ24 = q;
}

std::string MixerLab::AutoText() const
{
    if (_autoDrops == 1) return "every drop";
    if (_autoDrops > 1) return "every " + std::to_string(_autoDrops) + " drops";
    if (_autoBars == 16) return "every phrase";
    if (_autoBars > 16 && _autoBars % 16 == 0) return "every " + std::to_string(_autoBars / 16) + " phrases";
    if (_autoBars == 1) return "every bar";
    if (_autoBars > 1) return "every " + std::to_string(_autoBars) + " bars";
    return "every " + Fmt(AutoPeriod()) + " s";
}

void MixerLab::CycleAutoMode()
{
    // every few seconds -> every drop -> every 2 drops -> every 4 drops -> every 8 bars -> every phrase -> every few
    // seconds; it also turns auto-cycle on
    if (_autoBars == 16) _autoBars = 0;
    else if (_autoBars > 0) _autoBars = 16;
    else if (_autoDrops >= 4) _autoDrops = 0, _autoBars = 8;
    else _autoDrops = _autoDrops == 0 ? 1 : _autoDrops == 1 ? 2 : 4;
    _autoCycle = true;
    _autoDropCount = 0;
    _lastAuto = Now();
    Toast("AUTO", "on, " + AutoText() + "   (" + KeyName("auto_mode") + " changes it)");
}

std::string MixerLab::PlaylistsStamp() const
{
    std::string presets = Poco::Util::Application::instance().config().getString("projectM.presetPath", "");
    return MTime(_playlistsFile) + "/" + MTime(_groupsFile) + "/" + MTime(_setsFile) + "/" + MTime(presets);
}

void MixerLab::StartPlaylistsReload()
{
    if (_plJob.valid())
    {
        _plReloadAgain = true;
        return;
    }
    _plStamp = PlaylistsStamp();
    std::string presets = Poco::Util::Application::instance().config().getString("projectM.presetPath", "");
    std::string cmd = Shell(_python) + " " + Shell(_mixer) + " --playlists-json" + (presets.empty() ? "" : " --presets " + Shell(presets));
    _plJob = std::async(std::launch::async, [cmd]() { return Run(cmd); });
}

void MixerLab::ApplyPlaylistsJson(const std::string& json)
{
    std::string listName = _plList < static_cast<int>(_playlists.size()) ? _playlists[_plList].name : "";
    try
    {
        auto str = [](const Poco::JSON::Object::Ptr& o, const char* k) {
            return o->has(k) && !o->isNull(k) ? o->getValue<std::string>(k) : std::string();
        };
        auto num = [](const Poco::JSON::Object::Ptr& o, const char* k) {
            return o && o->has(k) && !o->isNull(k) ? o->getValue<double>(k) : 0.0;
        };
        auto strings = [](const Poco::JSON::Object::Ptr& o, const char* k) {
            std::vector<std::string> v;
            auto a = o->getArray(k);
            for (size_t i = 0; a && i < a->size(); i++) v.push_back(a->getElement<std::string>(static_cast<unsigned>(i)));
            return v;
        };
        Poco::JSON::Parser parser;
        auto root = parser.parse(json).extract<Poco::JSON::Object::Ptr>();
        std::vector<Playlist> lists;
        auto pa = root->getArray("playlists");
        for (size_t i = 0; i < pa->size(); i++)
        {
            auto o = pa->getObject(static_cast<unsigned>(i));
            Playlist pl;
            pl.name = str(o, "name");
            pl.text = str(o, "text");
            pl.line = o->getValue<int>("line");
            pl.endLine = o->getValue<int>("end_line");
            pl.indent = str(o, "indent");
            pl.ruleText = str(o, "rule_text");
            auto then = o->getObject("then");
            pl.thenKind = str(then, "kind");
            pl.thenName = str(then, "name");
            auto ea = o->getArray("entries");
            for (size_t j = 0; j < ea->size(); j++)
            {
                auto x = ea->getObject(static_cast<unsigned>(j));
                PlEntry e;
                e.line = x->getValue<int>("line");
                e.text = str(x, "text");
                e.body = str(x, "body");
                e.what = str(x, "what");
                e.kind = str(x, "kind");
                e.label = str(x, "label");
                e.set = str(x, "set");
                e.ruleText = str(x, "rule_text");
                e.problem = str(x, "problem");
                e.ownRule = x->optValue<bool>("own_rule", false);
                e.ruleCol = x->optValue<int>("rule_col", -1);
                auto rule = x->getObject("rule");
                e.seconds = num(rule, "seconds");
                e.drops = static_cast<int>(num(rule, "drops"));
                e.bars = static_cast<int>(num(rule, "bars"));
                e.onPhrase = rule && rule->has("phrase") && !rule->isNull("phrase") && rule->getValue<bool>("phrase");
                e.hasAuto = x->optValue<bool>("has_auto", false);
                e.autoSeconds = num(x, "auto");
                e.autoDrops = static_cast<int>(num(x, "auto_drops"));
                e.autoBars = static_cast<int>(num(x, "auto_bars"));
                e.groups = strings(x, "groups");
                e.presets = strings(x, "presets");
                e.presetNames = strings(x, "preset_names");
                pl.entries.push_back(e);
            }
            lists.push_back(pl);
        }
        std::vector<std::string> problems = strings(root, "problems");
        _playlists = lists;

        // the same playlist (by name) and, in it, the entry playing (by what it says, nearest where it was)
        int li = -1;
        for (size_t i = 0; i < _playlists.size(); i++)
            if (Lower(_playlists[i].name) == Lower(listName)) li = static_cast<int>(i);
        if (li < 0)
        {
            li = _playlists.empty() ? 0 : std::min(_plList, static_cast<int>(_playlists.size()) - 1);
            if (!listName.empty() && _plStarted) _plGap = true; // its playlist was renamed or taken out
        }
        _plList = std::max(0, li);
        int n = _playlists.empty() ? 0 : static_cast<int>(_playlists[_plList].entries.size());
        if (_plStarted && !_plGap && n > 0)
        {
            auto& es = _playlists[_plList].entries;
            int at = -1;
            if (_plIndex < n && es[_plIndex].what == _plCur.what) at = _plIndex;
            for (int d = 1; at < 0 && d < n + _plIndex; d++)
            {
                if (_plIndex - d >= 0 && _plIndex - d < n && es[_plIndex - d].what == _plCur.what) at = _plIndex - d;
                else if (_plIndex + d < n && es[_plIndex + d].what == _plCur.what) at = _plIndex + d;
            }
            if (at >= 0)
            {
                // its rule may have changed (Shift+M, or by hand): keep counting from when it started
                const PlEntry& e = es[at];
                _plIndex = at;
                _plCur.line = e.line;
                _plCur.text = e.text;
                _plCur.body = e.body;
                _plCur.ruleCol = e.ruleCol;
                _plCur.ownRule = e.ownRule;
                _plCur.seconds = e.seconds;
                _plCur.drops = e.drops;
                _plCur.bars = e.bars;
                _plCur.onPhrase = e.onPhrase;
                _plCur.ruleText = e.ruleText;
            }
            else
            {
                _plGap = true;
            }
        }
        _plIndex = std::max(0, std::min(_plIndex, _plStarted ? n : std::max(0, n - 1)));
        if (_plSel >= n) _plSel = -1;
        // the same problems again (only their line numbers moved, after an edit above them) are not said again
        auto unnumbered = [](const std::vector<std::string>& v) {
            std::vector<std::string> out;
            for (auto s : v)
            {
                for (size_t at = s.find("line "); at != std::string::npos; at = s.find("line ", at + 5))
                {
                    size_t e = at + 5;
                    while (e < s.size() && isdigit(static_cast<unsigned char>(s[e]))) e++;
                    s.erase(at + 5, e - at - 5);
                }
                out.push_back(s);
            }
            return out;
        };
        if (unnumbered(problems) != unnumbered(_plProblems))
        {
            for (auto& p : problems) poco_warning_f1(_logger, "playlists: %s", p);
            if (!problems.empty())
            {
                Toast("PLAYLIST", problems[0] + (problems.size() > 1 ? "   (+" + std::to_string(problems.size() - 1) + " more: the panel and the log)" : ""), true);
            }
        }
        _plProblems = problems;
        _plLoaded = true;
        std::vector<std::string> names;
        for (auto& pl : _playlists) names.push_back(pl.name + " (" + std::to_string(pl.entries.size()) + ")");
        poco_information_f1(_logger, "playlists: %s", names.empty() ? std::string("none") : Join(names, ", "));
    }
    catch (const std::exception& e)
    {
        poco_error_f1(_logger, "mixer.py --playlists-json: %s", std::string(e.what()));
        Toast("PLAYLIST", "could not read what mixer.py said about the playlists (see the log)", true);
        _plPending.clear();
    }
}

bool MixerLab::EditFile(const std::string& file, std::vector<LineOp> ops)
{
    // Several line edits at once, each checked against what the line said when it was read (a file edited by hand in
    // the meantime is left alone), written whole and renamed into place.
    std::vector<std::string> lines;
    {
        std::istringstream in(ReadFile(file));
        std::string l;
        while (std::getline(in, l)) lines.push_back(l);
    }
    for (auto& op : ops)
    {
        if (op.op == 2 && (op.line == 0 || op.line > static_cast<int>(lines.size()))) continue;
        if (op.line < 1 || op.line > static_cast<int>(lines.size())) return false;
        std::string was = lines[op.line - 1];
        if (!was.empty() && was.back() == '\r') was.pop_back();
        if (was != op.oldText) return false;
    }
    std::sort(ops.begin(), ops.end(), [](const LineOp& a, const LineOp& b) { return a.line > b.line; });
    BackupFile(file);
    for (auto& op : ops)
    {
        int at = std::min(op.line, static_cast<int>(lines.size()));
        if (op.op == 0) lines[op.line - 1] = op.newText;
        else if (op.op == 1) lines.erase(lines.begin() + (op.line - 1));
        else lines.insert(lines.begin() + at, op.newText);
    }
    std::string tmp = file + ".tmp";
    {
        std::ofstream f(tmp);
        for (auto& x : lines) f << x << "\n";
        if (!f) return false;
    }
    return rename(tmp.c_str(), file.c_str()) == 0;
}

bool MixerLab::PlaylistsReady() const
{
    return _plLoaded && _groupsLoaded;
}

std::string MixerLab::PlTag(int index) const
{
    int n = _playlists.empty() ? 0 : static_cast<int>(_playlists[_plList].entries.size());
    return std::to_string(index + 1) + "/" + std::to_string(n);
}

bool MixerLab::PlCurrentIs(int index) const
{
    return _plStarted && !_plGap && index == _plIndex;
}

int MixerLab::PlSel() const
{
    int n = _playlists.empty() ? 0 : static_cast<int>(_playlists[_plList].entries.size());
    if (_plSel >= 0 && _plSel < n) return _plSel;
    if (_plGap || _plIndex >= n) return -1;
    return _plIndex;
}

std::string MixerLab::PlLeft() const
{
    if (!_plStarted) return "";
    std::string s;
    if (_plCur.drops > 0)
    {
        long left = std::max(0L, _plCur.drops - (_drops - _plDropsAt));
        s = std::to_string(left) + (left == 1 ? " drop left" : " drops left");
    }
    if (_plCur.bars > 0)
    {
        int unit = PlBarUnit(_plCur.bars);
        long left = std::max(0L, _plCur.bars / unit - _plUnitsSeen);
        std::string what = unit == 16 ? (left == 1 ? " phrase" : " phrases") : (left == 1 ? " bar" : " bars");
        if (unit != 16 && unit > 1) left *= unit; // in bars
        s += (s.empty() ? "" : " or ") + std::to_string(left) + what + " left";
    }
    if (_plWaitPhrase) return "on the next bar 1";
    if (_plCur.seconds > 0)
    {
        s += (s.empty() ? "" : " or ") + Clock(_plCur.seconds - (Now() - _plStartAt)) + " left" + (_plCur.onPhrase ? ", then on bar 1" : "");
    }
    return s.empty() ? "until next" : s;
}

void MixerLab::PlaylistAction(const std::string& action)
{
    if (!PlaylistsReady())
    {
        // the files are read in the background (mixer.py, a fraction of a second): the key is done when they are
        _plPending = action;
        if (!_plLoaded && !_plJob.valid()) StartPlaylistsReload();
        if (!_groupsLoaded && !_groupsJob.valid()) StartGroupsReload();
        Toast("PLAYLIST", "reading the playlists ...");
        return;
    }
    int n = _playlists.empty() ? 0 : static_cast<int>(_playlists[_plList].entries.size());
    if (action == "playlist")
    {
        if (_plOn) PlStop("off");
        else
        {
            _plAnnounce = true;
            PlStart(_plIndex, +1, "on");
        }
    }
    else if (action == "playlist_next" || action == "playlist_prev")
    {
        int dir = action == "playlist_next" ? +1 : -1;
        if (!_plOn) _plAnnounce = true; // they turn it on
        if (!_plStarted) PlStart(dir > 0 ? 0 : n - 1, dir, "key");
        else PlAdvance(dir, "key");
    }
    else if (action == "playlist_restart")
    {
        if (!_plOn) _plAnnounce = true;
        if (_plGap && _plStarted)
        {
            PlEntry e = _plCur; // taken out of the list: it plays again, and stays out
            if (PlPlay(e, _plIndex, "restart")) _plGap = true;
        }
        else PlStart(_plIndex, +1, "restart");
    }
    else if (action == "playlist_pick_prev") PlPick(-1);
    else if (action == "playlist_pick_next") PlPick(+1);
    else if (action == "playlist_add") PlAddCurrent();
    else if (action == "playlist_rule") PlCycleRule();
    else if (action == "playlist_up") PlMove(-1);
    else if (action == "playlist_down") PlMove(+1);
    else if (action == "playlist_remove") PlRemove();
}

void MixerLab::PlStart(int index, int dir, const std::string& why)
{
    if (_playlists.empty())
    {
        Toast("PLAYLIST", "none yet: write one in mixer_playlists.txt, or " + KeyName("playlist_add") + " starts one with the set on screen", true);
        PlStop("");
        return;
    }
    const Playlist& pl = _playlists[_plList];
    int n = static_cast<int>(pl.entries.size());
    if (n == 0)
    {
        Toast("PLAYLIST", pl.name + " has no entries yet (" + KeyName("playlist_add") + " adds the set on screen)", true);
        PlStop("");
        return;
    }
    std::vector<std::string> skipped;
    for (int k = 0; k < n; k++)
    {
        int raw = index + (dir < 0 ? -k : k);
        if (k > 0 && raw == n && dir > 0 && pl.thenKind != "loop")
        {
            // skipped past the last entry: the playlist's end rule, as if the last one had finished (a chain of
            // playlists with nothing to play in any of them stops)
            if (++_plDepth > static_cast<int>(_playlists.size()) + 1)
            {
                _plDepth = 0;
                Toast("PLAYLIST", "nothing in these playlists can play (the panel and the log say why)", true);
                PlStop("");
                return;
            }
            _plIndex = n - 1;
            _plGap = false;
            _plStarted = true;
            PlAdvance(+1, why + ", skipped " + Join(skipped, ", "));
            _plDepth = 0;
            return;
        }
        int i = Wrap(raw, n);
        PlEntry e = _playlists[_plList].entries[i]; // a copy: playing it may read files
        if (PlPlay(e, i, why))
        {
            if (!skipped.empty()) _toastValue += "   (skipped " + Join(skipped, ", ") + ")";
            return;
        }
        skipped.push_back(e.label);
    }
    Toast("PLAYLIST", "nothing in " + pl.name + " can play (the panel and the log say why)", true);
    PlStop("");
}

bool MixerLab::PlPlay(const PlEntry& e, int index, const std::string& why)
{
    const Playlist& pl = _playlists[_plList];
    std::string tag = std::to_string(index + 1) + "/" + std::to_string(pl.entries.size());
    auto skip = [&](const std::string& reason) {
        poco_warning(_logger, "playlist: " + pl.name + " " + tag + " " + e.label + ": skipped (" + reason + ")");
        return false;
    };
    if (e.kind == "unknown") return skip(e.problem.empty() ? "no set or preset of that name" : e.problem);
    std::string label, name;
    if (e.kind == "set" || e.kind == "groups")
    {
        if (!EnsureParts()) return skip("the Mixer Lab is not ready (see the log)");
        std::vector<char> on(_groups.size(), 0);
        std::vector<std::string> missing;
        for (auto& g : e.groups)
        {
            bool found = false;
            for (size_t k = 0; k < _groups.size(); k++)
                if (Lower(_groups[k].name) == Lower(g)) on[k] = 1, found = true;
            if (!found) missing.push_back(g);
        }
        if (std::find(on.begin(), on.end(), 1) == on.end()) return skip("none of its groups are in mixer_groups.txt");
        if (!missing.empty()) poco_warning(_logger, "playlist: " + e.label + ": no group " + Join(missing, ", "));
        _groupOn = on;
        _recalledSet = -1;
        for (size_t k = 0; k < _sets.size() && e.kind == "set"; k++)
            if (Lower(_sets[k].name) == Lower(e.set)) _recalledSet = static_cast<int>(k);
        if (e.hasAuto)
        {
            _autoCycle = e.autoSeconds > 0 || e.autoDrops > 0 || e.autoBars > 0;
            _autoDrops = e.autoDrops;
            _autoBars = e.autoBars;
        }
        _lastAuto = Now();
        _autoDropCount = 0;
        _plLockedByUs = false;
        NewChapterRamp();
        Pick(true, true); // a combination from the set, now
        if (!_on) EnterLab(); // from a preset: one load, with the app's transition
        else Push();          // in the lab: at once (a source in another lab preset loads it with the next frame)
        if (!_on) return skip("the Mixer Lab did not start");
        label = "SET " + tag;
        name = e.label;
    }
    else if (e.kind == "preset")
    {
        if (e.presets.empty()) return skip("no preset of that name");
        // one of the matches, by freshness (the night's memory: a preset shown lately comes back less)
        size_t pick = 0;
        {
            const double cool = std::max(1.0, _config->getDouble("noRepeatMinutes", 20.0)) * 60.0;
            std::vector<double> w;
            double sum = 0;
            for (auto& p : e.presets) sum += w.emplace_back(_config->getBool("noRepeat", true) ? Freshness("p:" + p, cool) : 1.0);
            double r = std::uniform_real_distribution<double>(0.0, sum)(_rng);
            for (; pick + 1 < w.size() && r > w[pick]; pick++) r -= w[pick];
        }
        std::string file = e.presets[pick];
        _seenAt["p:" + file] = Now();
        name = pick < e.presetNames.size() ? e.presetNames[pick] : file;
        int at = -1;
        uint32_t size = projectm_playlist_size(_playlist);
        std::string want = "/" + file;
        for (uint32_t i = 0; i < size && at < 0; i++)
        {
            char* item = projectm_playlist_item(_playlist, i);
            std::string s = item ? item : "";
            projectm_playlist_free_string(item);
            if ((s.size() >= want.size() && s.compare(s.size() - want.size(), want.size(), want) == 0) || BaseName(s) == BaseName(file))
                at = static_cast<int>(i);
        }
        if (at < 0) return skip(file + " is not in projectM's playlist (projectM.presetPath)");
        if (_on) LeaveLab(false);
        _plSwitching = true;
        projectm_playlist_set_position(_playlist, static_cast<uint32_t>(at), false); // with the app's own transition
        _plSwitching = false;
        projectm_set_preset_locked(_projectM, true); // the timer, shuffle and hard cuts leave it alone while it plays
        _plLockedByUs = true;
        label = "PRESET " + tag;
    }
    else return skip("unknown kind " + e.kind);

    _plCur = e;
    _plCur.label = name;
    _plIndex = index;
    _plGap = false;
    _plStarted = true;
    _plOn = true;
    _plSel = -1;
    _plStartAt = Now();
    _plDropsAt = _drops;
    _plBarsAt = _barStarts;
    _plUnitsSeen = 0;
    _plWaitPhrase = false;
    std::string value = name + "  \xC2\xB7 " + (e.ruleText.empty() ? std::string("until next") : e.ruleText);
    if (_plAnnounce) value += "   " + pl.name;
    _plAnnounce = false;
    Toast(label, value);
    char b[64];
    snprintf(b, sizeof(b), " at %.3f s", Now());
    poco_information(_logger, "playlist: " + pl.name + " " + tag + " " + e.kind + " " + name + " (" + e.ruleText + "), " + why + b);
    return true;
}

void MixerLab::PlAdvance(int dir, const std::string& why)
{
    int n = _playlists.empty() ? 0 : static_cast<int>(_playlists[_plList].entries.size());
    if (n == 0 || !_plStarted)
    {
        PlStart(dir > 0 ? 0 : std::max(0, n - 1), dir, why);
        return;
    }
    const Playlist& pl = _playlists[_plList];
    int next = _plGap ? (dir > 0 ? _plIndex : _plIndex - 1) : _plIndex + dir;
    if (next >= n)
    {
        if (pl.thenKind == "stop")
        {
            PlStop("the end of " + pl.name);
            return;
        }
        if (pl.thenKind == "playlist")
        {
            for (size_t i = 0; i < _playlists.size(); i++)
            {
                if (Lower(_playlists[i].name) != Lower(pl.thenName)) continue;
                _plList = static_cast<int>(i);
                _plStarted = false;
                _plGap = false;
                _plAnnounce = true;
                PlStart(0, +1, why + ", then " + _playlists[i].name);
                return;
            }
        }
        next = 0; // then loop: from the top
    }
    if (next < 0) next = n - 1;
    PlStart(next, dir, why);
}

void MixerLab::PlStop(const std::string& why)
{
    const bool wasOn = _plOn;
    _plOn = false;
    if (_plLockedByUs && !_on)
    {
        projectm_set_preset_locked(_projectM, Poco::Util::Application::instance().config().getBool("projectM.presetLocked", false));
    }
    _plLockedByUs = false;
    // nothing of the playlist is left to block the chapters: with moodDrives on, the playlist's look was not a chapter,
    // so one for the mood comes on the next bar (in the lab)
    const bool drives = _config->getBool("moodDrives", false) && wasOn;
    if (drives)
    {
        _chapterApplied = false;
        _wantChapter = true;
        _chapterToast = true;
    }
    if (!why.empty())
    {
        Toast("PLAYLIST", why == "off" ? (drives ? "off   (the mood's chapter comes next)" : "off   (what is on screen stays)") : "stopped: " + why);
        poco_information(_logger, "playlist: " + why);
    }
}

bool MixerLab::PlTick()
{
    if (!_plOn || !_plStarted) return false;
    long d = _drops - _plDropsAt;
    double t = Now() - _plStartAt;
    std::string why;
    // bar rules count the phrase grid's boundaries since the entry started ("2 phrases": the second bar 1 after it
    // started; an entry that starts on bar 1 itself plays two whole phrases)
    if (_plCur.bars > 0 && _tempo.barStart)
    {
        int unit = PlBarUnit(_plCur.bars);
        if (((_tempo.bars % unit) + unit) % unit == 0) _plUnitsSeen++;
    }
    if (_plCur.drops > 0 && d >= _plCur.drops) why = "after " + std::to_string(d) + (d == 1 ? " drop" : " drops");
    else if (_plCur.bars > 0 && _plUnitsSeen >= _plCur.bars / PlBarUnit(_plCur.bars))
        why = "after " + std::to_string(_barStarts - _plBarsAt) + " bars, on bar " + std::to_string(_tempo.barInPhrase + 1);
    else if (_plCur.seconds > 0 && t >= _plCur.seconds)
    {
        if (_plCur.onPhrase && !_tempo.phraseStart)
        {
            if (!_plWaitPhrase) poco_information(_logger, "playlist: time is up; moving on at the next bar 1");
            _plWaitPhrase = true;
        }
        else why = "after " + Clock(t) + (_plCur.onPhrase ? ", on bar 1" : "");
    }
    if (why.empty()) return false;
    char b[96];
    snprintf(b, sizeof(b), "playlist: moving on %s, at %.3f s", why.c_str(), Now());
    poco_information(_logger, b);
    PlAdvance(+1, why);
    return true;
}

void MixerLab::PlPick(int dir)
{
    if (_playlists.empty())
    {
        Toast("PLAYLIST", "none yet: write one in mixer_playlists.txt, or " + KeyName("playlist_add") + " starts one", true);
        return;
    }
    PlPickIndex(Wrap(_plList + dir, _playlists.size()));
}

void MixerLab::PlPickIndex(int list)
{
    if (list < 0 || list >= static_cast<int>(_playlists.size())) return;
    _plList = list;
    _plStarted = false;
    _plGap = false;
    _plIndex = 0;
    _plSel = -1;
    const Playlist& pl = _playlists[_plList];
    if (_plOn)
    {
        _plAnnounce = true;
        PlStart(0, +1, "picked");
    }
    else
    {
        Toast("PLAYLIST", pl.name + "   " + std::to_string(pl.entries.size()) + (pl.entries.size() == 1 ? " entry" : " entries") +
                              "   (" + KeyName("playlist") + " plays it)");
    }
}

void MixerLab::PlAddCurrent()
{
    std::string what;
    if (_on)
    {
        if (ActiveGroups().empty())
        {
            Toast("PLAYLIST", "turn some groups on first (Shift 1-9), or pick a named set (" + KeyName("set_prev") + " " + KeyName("set_next") + ")");
            return;
        }
        int ns = NamedSetNow();
        what = ns >= 0 ? _sets[ns].name : SaveSetAsNamed(); // not a named set yet: saved as one first
        if (what.empty()) return;
    }
    else
    {
        if (_currentPreset.empty() || _currentPreset == "-")
        {
            Toast("PLAYLIST", "nothing to add: no preset or set on screen");
            return;
        }
        what = _currentPreset;
    }
    if (_playlists.empty())
    {
        if (!AppendLine(_playlistsFile, "\nPlaylist 1:\n    " + what))
        {
            Note("Could not write " + _playlistsFile);
            return;
        }
        Toast("PLAYLIST", "+ " + what + "   (a new playlist, Playlist 1: rename it in mixer_playlists.txt)");
        StartPlaylistsReload();
        return;
    }
    Playlist& pl = _playlists[_plList];
    std::string anchor = pl.entries.empty() ? pl.text : pl.entries.back().text;
    std::string line = pl.indent + what;
    if (!EditFile(_playlistsFile, {{pl.endLine, anchor, 2, line}}))
    {
        Toast("PLAYLIST", "mixer_playlists.txt changed; try again", true);
        StartPlaylistsReload();
        return;
    }
    // the app's own copy follows at once (the file is read again in the background)
    int at = pl.endLine + 1;
    for (auto& p : _playlists)
    {
        if (p.line >= at) p.line++;
        if (p.endLine >= at) p.endLine++;
        for (auto& x : p.entries) if (x.line >= at) x.line++;
    }
    PlEntry e;
    e.line = at;
    e.text = line;
    e.body = line;
    e.what = e.label = what;
    e.kind = _on ? "set" : "preset";
    e.set = _on ? what : "";
    if (_on)
        for (int g : ActiveGroups()) e.groups.push_back(_groups[g].name);
    else
    {
        e.presets.push_back(BaseName(_currentPresetPath));
        e.presetNames.push_back(what);
    }
    e.ruleText = pl.ruleText;
    pl.entries.push_back(e);
    pl.endLine = at;
    Toast("PLAYLIST", "+ " + what + "   " + pl.name + " " + PlTag(static_cast<int>(pl.entries.size()) - 1));
    StartPlaylistsReload();
}

void MixerLab::PlRemove()
{
    int i = PlSel();
    if (_playlists.empty() || i < 0)
    {
        Toast("PLAYLIST", "nothing to take out (click an entry in the panel)");
        return;
    }
    Playlist& pl = _playlists[_plList];
    PlEntry e = pl.entries[i];
    if (!EditFile(_playlistsFile, {{e.line, e.text, 1, ""}}))
    {
        Toast("PLAYLIST", "mixer_playlists.txt changed; try again", true);
        StartPlaylistsReload();
        return;
    }
    bool current = PlCurrentIs(i);
    pl.entries.erase(pl.entries.begin() + i);
    for (auto& p : _playlists)
    {
        if (p.line > e.line) p.line--;
        if (p.endLine >= e.line) p.endLine = std::max(p.line, p.endLine - 1);
        for (auto& x : p.entries) if (x.line > e.line) x.line--;
    }
    if (current) _plGap = true;                    // it keeps playing; _plIndex is now the entry that came after it
    else if (_plStarted && i < _plIndex) _plIndex--;
    _plSel = -1;
    Toast("PLAYLIST", "- " + e.label + "   (out of " + pl.name + (current ? "; it plays on, " + KeyName("playlist_add") + " puts it back)" : ")"));
    StartPlaylistsReload();
}

void MixerLab::PlMove(int dir)
{
    int i = PlSel();
    if (_playlists.empty() || i < 0)
    {
        Toast("PLAYLIST", "nothing to move (click an entry in the panel)");
        return;
    }
    Playlist& pl = _playlists[_plList];
    int j = i + dir, n = static_cast<int>(pl.entries.size());
    if (j < 0 || j >= n)
    {
        Toast("PLAYLIST", pl.entries[i].label + " is " + (dir < 0 ? "first" : "last") + " already");
        return;
    }
    PlEntry& a = pl.entries[i];
    PlEntry& b = pl.entries[j];
    if (!EditFile(_playlistsFile, {{a.line, a.text, 0, b.text}, {b.line, b.text, 0, a.text}}))
    {
        Toast("PLAYLIST", "mixer_playlists.txt changed; try again", true);
        StartPlaylistsReload();
        return;
    }
    std::swap(a, b);
    std::swap(a.line, b.line);
    if (_plStarted && !_plGap)
    {
        if (_plIndex == i) _plIndex = j;
        else if (_plIndex == j) _plIndex = i;
    }
    if (_plSel >= 0) _plSel = j;
    Toast("PLAYLIST", "moved " + pl.entries[j].label + " to " + PlTag(j));
    StartPlaylistsReload();
}

void MixerLab::PlCycleRule()
{
    int i = PlSel();
    if (_playlists.empty() || i < 0)
    {
        Toast("PLAYLIST", "no entry to set the rule of (click one in the panel)");
        return;
    }
    struct R
    {
        const char* text;
        double seconds;
        int drops;
        int bars;
    };
    static const R rules[] = {{"until next", 0, 0, 0}, {"1 drop", 0, 1, 0}, {"2 drops", 0, 2, 0}, {"4 drops", 0, 4, 0},
                              {"8 drops", 0, 8, 0},    {"8 bars", 0, 0, 8}, {"1 phrase", 0, 0, 16}, {"2 phrases", 0, 0, 32},
                              {"4 phrases", 0, 0, 64}, {"30 s", 30, 0, 0},  {"1 min", 60, 0, 0},    {"2 min", 120, 0, 0},
                              {"4 min", 240, 0, 0}};
    const int count = sizeof(rules) / sizeof(rules[0]);
    Playlist& pl = _playlists[_plList];
    PlEntry& e = pl.entries[i];
    int at = -1;
    for (int k = 0; k < count && e.ownRule; k++)
        if (Lower(e.ruleText) == rules[k].text) at = k;
    const R& r = rules[(at + 1) % count];
    // the line again with the new rule, lined up with the other entries' rules
    size_t col = 0;
    for (auto& x : pl.entries)
        if (x.ownRule && x.ruleCol > 0) col = std::max(col, static_cast<size_t>(x.ruleCol));
    std::string body = e.body;
    while (!body.empty() && (body.back() == ' ' || body.back() == '\t')) body.pop_back();
    if (col < body.size() + 3) col = body.size() + 4;
    std::string comment;
    auto hash = e.text.find('#');
    if (hash != std::string::npos) comment = "   " + e.text.substr(hash);
    std::string line = body + std::string(col - body.size(), ' ') + r.text + comment;
    if (!EditFile(_playlistsFile, {{e.line, e.text, 0, line}}))
    {
        Toast("PLAYLIST", "mixer_playlists.txt changed; try again", true);
        StartPlaylistsReload();
        return;
    }
    e.text = line;
    e.ruleText = r.text;
    e.ownRule = true;
    e.ruleCol = static_cast<int>(col);
    e.seconds = r.seconds;
    e.drops = r.drops;
    e.bars = r.bars;
    e.onPhrase = false;
    bool current = PlCurrentIs(i);
    if (current)
    {
        // counted from now, so going round the rules never moves on by surprise
        _plCur.text = line;
        _plCur.ruleText = r.text;
        _plCur.ownRule = true;
        _plCur.ruleCol = e.ruleCol;
        _plCur.seconds = r.seconds;
        _plCur.drops = r.drops;
        _plCur.bars = r.bars;
        _plCur.onPhrase = false;
        _plStartAt = Now();
        _plDropsAt = _drops;
        _plBarsAt = _barStarts;
        _plUnitsSeen = 0;
        _plWaitPhrase = false;
    }
    Toast("RULE", e.label + "  \xC2\xB7 " + r.text + (current ? "   (from now)" : ""));
    StartPlaylistsReload();
}

// ------------------------------------------------------------------------------------------ text

std::string MixerLab::Label(int slot, int index) const
{
    if (index < 0 || index >= static_cast<int>(_parts[slot].size())) return "-";
    return _parts[slot][index].label;
}

std::string MixerLab::Combo2Text() const
{
    std::string g, p;
    for (size_t i = 0; i < _parts[kGeom].size() && i < 48; i++)
        if (_c.on[kGeom] >> i & 1ull) g += (g.empty() ? "" : ",") + _parts[kGeom][i].name;
    for (size_t i = 0; i < _parts[kPost].size() && i < 48; i++)
        if (_c.on[kPost] >> i & 1ull) p += (p.empty() ? "" : ",") + _parts[kPost][i].name;
    auto pick = [&](int s) { return _parts[s].empty() ? std::string("-") : _parts[s][_c.sel[s]].name; };
    return "source=" + pick(kSource) + " motion=" + pick(kMotion) + " geoms=" + g + " look=" + pick(kLook) + " posts=" + p +
           (_c.sel[kPalette] > 0 ? " palette=" + pick(kPalette) : "") +
           (_c.sel[kBack] > 0 ? " back=" + pick(kBack) + " backstyle=" + pick(kBackStyle) + " backswap=" + pick(kBackSwap) +
                                    " backpal=" + pick(kBackPal) : "");
}

void MixerLab::Note(const std::string& message)
{
    poco_information(_logger, message);
    Toast("MIXER", message, true);
}

void MixerLab::Toast(const std::string& label, const std::string& value, bool force)
{
    poco_information_f2(_logger, "toast: %s  %s", label, value); // what each key did, for checking afterwards
    _lastToastLabel = label;
    _lastToastValue = value;
    _toastSeq++;
    if ((_remoteQuiet || Now() < _remoteQuietUntil) && !_config->getBool("remoteToasts", false)) return; // the phone's doing: not on the projector
    if (!ToastsOn() && !force) return;
    _toastLabel = label;
    _toastValue = value;
    _toastAt = Now();
}

double MixerLab::ToastLife() const
{
    return std::min(30.0, std::max(0.6, _config->getDouble("toastSeconds", 1.6))); // how long a toast stays, fade included
}

bool MixerLab::ToastsOn()
{
    int cfg = _config->getBool("toasts", true) ? 1 : 0; // a change in the settings window wins over the T key
    if (cfg != _toastsCfgSeen)
    {
        _toastsCfgSeen = cfg;
        _toastsOn = cfg != 0;
    }
    return _toastsOn;
}

// ------------------------------------------------------------------------------------------ drawing

bool MixerLab::PanelShown() const
{
    return _hudOn && _on && _ready && !_config->getBool("hudCompact", false);
}

bool MixerLab::HudWanted() const
{
    return _hudOn || Now() - _toastAt < ToastLife() + 0.1 || Now() < _drawnUntil || (_led.open && _on) || _keyCard;
}

void MixerLab::DrawHud(ImFont* font)
{
    ImGuiIO& io = ImGui::GetIO();
    if (!font)
    {
        font = ImGui::GetFont();
    }
    double now = Now();
    float fbScale = io.DisplayFramebufferScale.x > 0 ? io.DisplayFramebufferScale.x : 1.0f;
    float pixelsWide = io.DisplaySize.x * fbScale;
    // Same size as the old player's HUD: 22 px text, doubled on screens over 2000 px wide.
    float size = 22.0f * static_cast<float>(_config->getDouble("hudScale", 1.0)) * (pixelsWide > 2000 ? 2.0f : 1.0f) / fbScale;
    size = std::max(6.0f, size);
    float opacity = std::min(1.0f, std::max(0.0f, static_cast<float>(_config->getDouble("hudOpacity", 0.8))));

    _panelHovered = false;
    if (_led.open && !_on) _led.open = false;
    if (_led.open) DrawEditor(font, size * 0.72f, opacity); // the look editor and browser (the panel waits under it)
    else if (_hudOn)
    {
        if (PanelShown()) DrawPanel(font, size * 0.75f, opacity);
        else DrawCompact(font, size, opacity);
    }
    if (_keyCard) DrawKeyCardOverlay(font, size * 0.72f);
    DrawToast(font, size);

    // The mouse pointer: shown while it moves (or rests on the panel), hidden 3 s after it stops, even in fullscreen.
    // projectM's own rule (shown with the menu) is left alone while the menu is open.
    if (io.MousePos.x != _lastMouseX || io.MousePos.y != _lastMouseY)
    {
        if (_lastMouseX >= 0 || _lastMouseY >= 0) _lastMouseMove = now;
        _lastMouseX = io.MousePos.x;
        _lastMouseY = io.MousePos.y;
    }
    bool menu = Poco::Util::Application::instance().getSubsystem<ProjectMGUI>().Visible();
    if (!menu)
    {
        bool show = now - _lastMouseMove < 3.0 || (_panelHovered && PanelShown()) || _edit.active || _led.open;
        ImGui::SetMouseCursor(show ? ImGuiMouseCursor_Arrow : ImGuiMouseCursor_None);
    }
    if (_hudOn || _led.open || now - _toastAt < ToastLife() + 0.1) _drawnUntil = now + 3.5; // keep drawing (nothing) until the pointer is hidden
}

void MixerLab::DrawCompact(ImFont* font, float size, float opacity)
{
    std::vector<std::string> lines;
    std::string hudLines = _config->getString("hudLines", "preset tempo source motion geoms look posts auto lock audio");
    if (_on && _c.sel[kBack] > 0 && (" " + hudLines + " ").find(" back ") == std::string::npos)
    {
        size_t at = (" " + hudLines + " ").find(" look ");
        hudLines = at == std::string::npos ? hudLines + " back" : hudLines.substr(0, at + 4) + " back" + hudLines.substr(at + 4);
    }
    std::istringstream items(hudLines);
    const bool hasMood = (" " + hudLines + " ").find(" mood ") != std::string::npos;
    bool gateLine = false; // the beat gate, while it is on: under the tempo (at the end without a tempo line)
    std::string item;
    auto& app = Poco::Util::Application::instance();
    auto bits = [&](int s) {
        std::string t;
        for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
            t += (_c.on[s] >> i & 1ull ? "[" + _parts[s][i].label + "] " : "");
        return t.empty() ? std::string("-") : t;
    };
    auto lk = [&](int s) { return _rollRow[s] ? std::string() : std::string(" [L]"); }; // a locked row
    if (_plOn && !_playlists.empty())
    {
        lines.push_back(">PLAYLIST " + _playlists[_plList].name + "  " + (_plGap ? std::string("-") : PlTag(_plIndex)) + "  " + _plCur.label +
                        "  \xC2\xB7 " + PlLeft());
    }
    while (items >> item)
    {
        if (item == "preset")
        {
            lines.push_back(_on ? ">MIXER LAB   " + SetText() : "PRESET  " + _currentPreset);
            if (_on && _encOn) lines.push_back(std::string(_encCallback ? ">CALLBACK " : ">ENCOUNTER ") + _encName); // cast and encounters
            if (_on && _walkOn)
            {
                lines.push_back(">" + WalkText());
                if (_walkCrumbs.size() > 1)
                {
                    std::vector<std::string> v(_walkCrumbs.end() - std::min<size_t>(5, _walkCrumbs.size()), _walkCrumbs.end());
                    lines.push_back("        " + Join(v, "  >  "));
                }
            }
            if (_on && !LockedText().empty()) // random rows: the ones a random pick leaves alone
                lines.push_back("LOCKED  " + LockedText() + "   (" + KeyName("random_row_next") + " / " + KeyName("random_row_toggle") + ")");
        }
        else if (item == "tempo")
        {
            lines.push_back("\x01TEMPO   " + TempoText() + "   "); // the beat dots follow it
            if (GateOn())
            {
                lines.push_back(">GATE    " + GateText());
                gateLine = true;
            }
            if (!hasMood) lines.push_back("MOOD    " + MoodText(false)); // the mood's read goes with the tempo, unless asked for on its own
        }
        else if (item == "mood") lines.push_back("MOOD    " + MoodText(false));
        else if (!_on)
        {
            if (item == "lock") lines.push_back(std::string("LOCK    ") + (projectm_get_preset_locked(_projectM) ? "on" : "off"));
            else if (item == "audio") lines.push_back("AUDIO   " + app.getSubsystem<AudioCapture>().AudioDeviceName());
            else if (item == "fps") lines.push_back("FPS     " + std::to_string(static_cast<int>(std::lround(_fps))));
        }
        else if (item == "source") lines.push_back("SOURCE  " + Label(kSource, _c.sel[kSource]) + lk(kSource) + "   (" + KeyName("source_prev") + "/" + KeyName("source_next") + ")");
        else if (item == "motion") lines.push_back("MOTION  " + Label(kMotion, _c.sel[kMotion]) + lk(kMotion) + "   (" + KeyName("motion_prev") + "/" + KeyName("motion_next") + ")");
        else if (item == "geoms") lines.push_back("FOLDS   " + bits(kGeom) + lk(kGeom) + "  (" + KeyName("geom_1") + "..)");
        else if (item == "look") lines.push_back("LOOK    " + Label(kLook, _c.sel[kLook]) + lk(kLook) + "   (" + KeyName("look_prev") + "/" + KeyName("look_next") + ")");
        else if (item == "palette") lines.push_back("PALETTE " + Label(kPalette, _c.sel[kPalette]) + lk(kPalette) + "   (" + KeyName("palette_prev") + "/" + KeyName("palette_next") + ")");
        else if (item == "posts") lines.push_back("POSTS   " + bits(kPost) + lk(kPost) + "  (" + KeyName("post_1") + "..)");
        else if (item == "back")
            lines.push_back("BACK    " + Label(kBack, _c.sel[kBack]) + lk(kBack) +
                            (_c.sel[kBack] > 0 ? "  \xC2\xB7 " + Label(kBackStyle, _c.sel[kBackStyle]) +
                                                     (_c.sel[kBackSwap] > 0 ? " \xC2\xB7 swap " + Label(kBackSwap, _c.sel[kBackSwap]) : "") +
                                                     (_c.sel[kBackPal] > 0 ? " \xC2\xB7 " + Label(kBackPal, _c.sel[kBackPal]) : "")
                                               : std::string()) +
                            "   (" + KeyName("back_prev") + "/" + KeyName("back_next") + ", " + KeyName("backstyle_next") + ")");
        else if (item == "auto")
        {
            int rl = -1;
            const Rhythm* rh = RhythmInForce(rl);
            if (rh && rl >= 0) lines.push_back(">RHYTHM  " + _groups[rl].name + "  " + RhythmText(*rh) + (_rhythmPush ? Poco::format("  push %+d", _rhythmPush) : std::string()));
            else lines.push_back(_autoCycle ? ">AUTO    on   (" + KeyName("auto") + ")" : "AUTO    off   (" + KeyName("auto") + ")");
            if (SmartOn() && _on && ((rh && rl >= 0) || _autoCycle)) lines.push_back("SMART   " + SmartText());
        }
        else if (item == "audio") lines.push_back("AUDIO   " + app.getSubsystem<AudioCapture>().AudioDeviceName());
        else if (item == "fps") lines.push_back("FPS     " + std::to_string(static_cast<int>(std::lround(_fps))));
        else if (item == "keys") lines.push_back("random " + KeyName("random") + "  save " + KeyName("save") + "  drop " + KeyName("drop") + "  lab " + KeyName("lab"));
    }
    if (GateOn() && !gateLine) lines.push_back(">GATE    " + GateText());
    if (lines.empty()) return;

    ImGuiIO& io = ImGui::GetIO();
    float lineHeight = size * 1.35f, pad = size * 0.7f;
    float maxWidth = 0;
    for (auto& raw : lines)
    {
        const char* text = raw.c_str() + (!raw.empty() && (raw[0] == '>' || raw[0] == '\x01') ? 1 : 0);
        maxWidth = std::max(maxWidth, font->CalcTextSizeA(size, FLT_MAX, 0.0f, text).x + (raw[0] == '\x01' ? size * 2.6f : 0.0f));
    }
    ImVec2 pos(static_cast<float>(_config->getDouble("hudX", 0.02)) * io.DisplaySize.x,
               static_cast<float>(_config->getDouble("hudY", 0.03)) * io.DisplaySize.y);
    ImVec2 end(pos.x + maxWidth + pad * 2, pos.y + lineHeight * static_cast<float>(lines.size()) + pad * 2);
    auto* drawList = ImGui::GetBackgroundDrawList(); // behind the menu and every window
    drawList->AddRectFilled(pos, end, ImGui::GetColorU32(ImVec4(0.02f, 0.02f, 0.03f, 0.78f * opacity)), pad * 0.6f);
    for (size_t i = 0; i < lines.size(); i++)
    {
        bool highlight = !lines[i].empty() && lines[i][0] == '>';
        bool dots = !lines[i].empty() && lines[i][0] == '\x01';
        const char* text = lines[i].c_str() + (highlight || dots ? 1 : 0);
        float ty = pos.y + pad + lineHeight * static_cast<float>(i) + (lineHeight - size) * 0.5f;
        drawList->AddText(font, size, ImVec2(pos.x + pad, ty), ImGui::GetColorU32(Alpha(highlight ? ACCENT : INK, opacity)), text);
        if (dots) DrawBeatDots(drawList, pos.x + pad + font->CalcTextSizeA(size, FLT_MAX, 0.0f, text).x, ty, size, opacity);
    }
}

void MixerLab::DrawToast(ImFont* font, float hudSize)
{
    double t = Now() - _toastAt;
    const double life = ToastLife();
    if (t < 0 || t > life || (_toastLabel.empty() && _toastValue.empty())) return;
    ImGuiIO& io = ImGui::GetIO();
    float a = static_cast<float>(t < 0.08 ? t / 0.08 : (t > life - 0.45 ? (life - t) / 0.45 : 1.0));
    a *= std::min(1.0f, std::max(0.0f, static_cast<float>(_config->getDouble("toastOpacity", 0.85))));
    float size = std::max(6.0f, hudSize * 0.9f * static_cast<float>(_config->getDouble("toastScale", 1.0)));
    float fx = static_cast<float>(_config->getDouble("toastX", 0.03)), fy = static_cast<float>(_config->getDouble("toastY", 0.93));

    // UPPERCASE LABEL, spaced out, in the show's yellow; then the value in off-white. A soft shadow instead of a box,
    // a short bar in front, and a hairline under it that runs out as the toast fades.
    float track = size * 0.18f;
    std::string label = _toastLabel;
    float labelW = 0;
    for (char ch : label)
    {
        char s[2] = {ch, 0};
        labelW += font->CalcTextSizeA(size * 0.78f, FLT_MAX, 0.0f, s).x + track;
    }
    float gap = label.empty() || _toastValue.empty() ? 0.0f : size * 0.9f;
    bool tempo = _toastLabel == "TEMPO";
    std::string value = tempo ? _toastValue + "   " + TempoText() + "  " : _toastValue;
    float valueW = font->CalcTextSizeA(size, FLT_MAX, 0.0f, value.c_str()).x + (tempo ? size * 2.6f : 0.0f);
    float bar = size * 0.16f, barGap = size * 0.55f;
    float w = bar + barGap + labelW + gap + valueW;
    float x = fx * io.DisplaySize.x - (fx > 0.5f ? w : 0.0f);
    float y = fy * io.DisplaySize.y - (fy > 0.5f ? size * 1.3f : 0.0f);
    float rise = static_cast<float>(t < 0.08 ? (1.0 - t / 0.08) * size * 0.25 : 0.0);
    y += rise;

    auto* dl = ImGui::GetForegroundDrawList();
    float sh = std::max(1.0f, size * 0.07f);
    auto text = [&](float px, float py, float sz, ImVec4 c, const std::string& s) {
        dl->AddText(font, sz, ImVec2(px + sh, py + sh), ImGui::GetColorU32(ImVec4(0, 0, 0, 0.55f * a)), s.c_str());
        dl->AddText(font, sz, ImVec2(px, py), ImGui::GetColorU32(Alpha(c, a)), s.c_str());
    };
    dl->AddRectFilled(ImVec2(x + sh, y + size * 0.12f + sh), ImVec2(x + bar + sh, y + size * 1.05f + sh), ImGui::GetColorU32(ImVec4(0, 0, 0, 0.5f * a)));
    dl->AddRectFilled(ImVec2(x, y + size * 0.12f), ImVec2(x + bar, y + size * 1.05f), ImGui::GetColorU32(Alpha(ACCENT, a)));
    float cx = x + bar + barGap;
    float ly = y + size * 0.16f;
    for (char ch : label)
    {
        std::string s(1, ch);
        text(cx, ly, size * 0.78f, ACCENT, s);
        cx += font->CalcTextSizeA(size * 0.78f, FLT_MAX, 0.0f, s.c_str()).x + track;
    }
    cx += gap;
    text(cx, y, size, INK, value);
    if (tempo) DrawBeatDots(dl, cx + font->CalcTextSizeA(size, FLT_MAX, 0.0f, value.c_str()).x, y, size, a);
    float run = static_cast<float>(std::max(0.0, 1.0 - t / life));
    dl->AddLine(ImVec2(x + bar + barGap, y + size * 1.22f), ImVec2(x + bar + barGap + (w - bar - barGap) * run, y + size * 1.22f),
                ImGui::GetColorU32(Alpha(ACCENT, 0.55f * a)), std::max(1.0f, size * 0.05f));
}

void MixerLab::PartTooltip(int slot, int index) const
{
    const Part& p = _parts[slot][index];
    ImGui::BeginTooltip();
    ImGui::PushTextWrapPos(ImGui::GetFontSize() * 26.0f);
    ImGui::TextColored(ACCENT, "%s", p.label.c_str());
    ImGui::SameLine();
    ImGui::TextColored(DIM, "  %s", p.name.c_str());
    if (!p.about.empty()) ImGui::TextUnformatted(p.about.c_str());
    if (!p.origin.empty()) ImGui::TextColored(DIM, "from %s", p.origin.c_str());
    if (!p.requires.empty())
    {
        std::vector<std::string> v;
        for (auto& r : p.requires) v.push_back(Label(r.first, r.second));
        ImGui::TextColored(DIM, "turns on %s with it", Join(v, ", ").c_str());
    }
    std::vector<std::string> in;
    for (size_t g = 0; g < _groups.size(); g++)
    {
        const Spec& sp = _groups[g].slots[slot];
        if (sp.given && (sp.allowed[index] || sp.always[index])) in.push_back(GroupTag(static_cast<int>(g)));
    }
    if (!in.empty()) ImGui::TextColored(TEAL, "in %s", Join(in, ", ").c_str());
    ImGui::PopTextWrapPos();
    ImGui::EndTooltip();
}

void MixerLab::DrawColumn(int slot, float width, float height, int subColumns, float rowHeight)
{
    const auto& parts = _parts[slot];
    int n = static_cast<int>(parts.size());
    int rows = std::max(1, (n + subColumns - 1) / subColumns);
    float colW = width / static_cast<float>(subColumns);
    auto allowed = Allowed(slot);
    bool setLimits = !ActiveGroups().empty() && std::find(allowed.begin(), allowed.end(), 0) != allowed.end();
    const Spec* shown = _shownGroup >= 0 && _shownGroup < static_cast<int>(_groups.size()) ? &_groups[_shownGroup].slots[slot] : nullptr;
    int cursor = slot == kGeom ? _cursor : (slot == kPost ? _cursor - static_cast<int>(_parts[kGeom].size()) : -1);
    float fs = ImGui::GetFontSize();

    ImGui::BeginChild(SLOT_JSON[slot], ImVec2(width, height), ImGuiChildFlags_None, ImGuiWindowFlags_NoNav);
    colW = std::min(colW, ImGui::GetContentRegionAvail().x / static_cast<float>(subColumns)); // less the scrollbar
    auto* dl = ImGui::GetWindowDrawList();
    for (int i = 0; i < n; i++)
    {
        ImGui::SetCursorPos(ImVec2(static_cast<float>(i / rows) * colW, static_cast<float>(i % rows) * rowHeight));
        bool on = IsPick(slot) ? _c.sel[slot] == i : (i < 48 && (_c.on[slot] >> i & 1ull));
        std::string text = slot == kPalette ? "      " + parts[i].label : parts[i].label; // room for the swatch
        if (_edit.active && _edit.set < 0)
        {
            int t = _edit.mode[slot] == 1 ? 1 : (_edit.mode[slot] == 2 ? _edit.tick[slot][i] : 0);
            text = std::string(t == 2 ? "[+] " : (t == 1 ? (_edit.mode[slot] == 1 ? "[*] " : "[x] ") : "[ ] ")) + text;
        }
        bool dim = setLimits && !allowed[i];
        ImGui::PushStyleColor(ImGuiCol_Text, on ? DARK : (dim ? Alpha(INK, 0.38f) : INK));
        ImGui::PushStyleColor(ImGuiCol_Header, ACCENT);
        ImGui::PushStyleColor(ImGuiCol_HeaderHovered, on ? ImVec4(1.0f, 0.9f, 0.5f, 1.0f) : ImVec4(1, 1, 1, 0.14f));
        ImGui::PushStyleColor(ImGuiCol_HeaderActive, ImVec4(1.0f, 0.92f, 0.6f, 1.0f));
        ImGui::PushID(i);
        if (ImGui::Selectable(text.c_str(), on, ImGuiSelectableFlags_None, ImVec2(colW - fs * 0.35f, rowHeight - fs * 0.12f)))
        {
            if (_edit.active && _edit.set < 0)
            {
                if (_edit.mode[slot] != 2)
                {
                    _edit.mode[slot] = 2;
                    std::fill(_edit.tick[slot].begin(), _edit.tick[slot].end(), 0);
                }
                int& t = _edit.tick[slot][i];
                t = IsPick(slot) ? (t ? 0 : 1) : (t + 1) % 3; // folds and posts: off, may be on, always on
                _edit.touched[slot] = true;
            }
            else if (IsPick(slot))
            {
                SetPart(slot, i);
                _scrollTo[slot] = false;
            }
            else
            {
                TogglePart(slot, i);
                _scrollTo[slot] = false;
            }
        }
        ImGui::PopID();
        ImGui::PopStyleColor(4);
        ImVec2 a = ImGui::GetItemRectMin(), b = ImGui::GetItemRectMax();
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) PartTooltip(slot, i);
        if (shown && shown->given && (shown->any || shown->allowed[i] || shown->always[i])) // the clicked group's parts
        {
            dl->AddRectFilled(ImVec2(a.x, a.y + 1), ImVec2(a.x + fs * 0.22f, b.y - 1), ImGui::GetColorU32(TEAL));
        }
        if (slot == kPalette) // the palette, drawn small
        {
            float sx = a.x + fs * 0.25f + (_edit.active && _edit.set < 0 ? ImGui::CalcTextSize("[ ] ").x : 0.0f);
            DrawSwatch(i, sx, a.y + (b.y - a.y) * 0.22f, fs * 2.3f, (b.y - a.y) * 0.56f);
        }
        if (i == cursor) // the switch cursor (E / 0)
        {
            dl->AddRect(a, b, ImGui::GetColorU32(ACCENT), fs * 0.15f, 0, std::max(1.0f, fs * 0.08f));
        }
        if (!IsPick(slot)) // the direct keys: 1-6, 7-9
        {
            std::string key = KeyName((slot == kGeom ? "geom_" : "post_") + std::to_string(i + 1));
            if (!key.empty())
            {
                float kw = ImGui::CalcTextSize(key.c_str()).x;
                dl->AddText(ImVec2(b.x - kw - fs * 0.3f, a.y + (b.y - a.y - fs) * 0.5f), ImGui::GetColorU32(on ? Alpha(DARK, 0.6f) : DIM), key.c_str());
            }
        }
        if (_scrollTo[slot] && (on || i == cursor) && (IsPick(slot) || i == cursor))
        {
            ImGui::SetScrollHereY(0.5f);
        }
    }
    _scrollTo[slot] = false;
    ImGui::EndChild();
}

void MixerLab::DrawSwatch(int index, float x, float y, float w, float h) const
{
    auto* dl = ImGui::GetWindowDrawList();
    const Part& p = _parts[kPalette][index];
    auto col = [](const std::array<float, 3>& c) { return ImGui::GetColorU32(ImVec4(c[0], c[1], c[2], 1.0f)); };
    if (p.stops.size() < 2) // original: the look's own colours
    {
        const std::array<float, 3> rgb[] = {{0.85f, 0.2f, 0.25f}, {0.95f, 0.75f, 0.2f}, {0.25f, 0.75f, 0.35f}, {0.25f, 0.45f, 0.9f}};
        for (int k = 0; k < 4; k++) dl->AddRectFilled(ImVec2(x + w * k / 4, y), ImVec2(x + w * (k + 1) / 4, y + h), col(rgb[k]));
    }
    else if (p.steps)
    {
        float n = static_cast<float>(p.stops.size());
        for (size_t k = 0; k < p.stops.size(); k++)
            dl->AddRectFilled(ImVec2(x + w * k / n, y), ImVec2(x + w * (k + 1) / n, y + h), col(p.stops[k]));
    }
    else
    {
        float n = static_cast<float>(p.stops.size() - 1);
        for (size_t k = 0; k + 1 < p.stops.size(); k++)
        {
            ImU32 c0 = col(p.stops[k]), c1 = col(p.stops[k + 1]);
            dl->AddRectFilledMultiColor(ImVec2(x + w * k / n, y), ImVec2(x + w * (k + 1) / n, y + h), c0, c1, c1, c0);
        }
    }
    dl->AddRect(ImVec2(x, y), ImVec2(x + w, y + h), ImGui::GetColorU32(ImVec4(1, 1, 1, 0.25f)));
}

void MixerLab::WarmUp()
{
    // Every lab preset, loaded once and drawn once off screen, so the driver has compiled them all (it compiles a
    // shader only when it is first drawn) and the shader cache in our libprojectM patch keeps them: every source change
    // afterwards takes a tenth of a second. Then back to the playlist's preset.
    auto t0 = std::chrono::steady_clock::now();
    for (auto& lab : _labs)
    {
        std::string text = ReadFile(_labDir + "/" + lab.file);
        if (text.empty()) continue;
        projectm_load_preset_data(_projectM, text.c_str(), false);
        projectm_opengl_render_frame(_projectM);
    }
    projectm_playlist_set_position(_playlist, projectm_playlist_get_position(_playlist), true);
    _loadedLab = -1;
    poco_information_f2(_logger, "lab: warmed up %z lab presets in %.1f s", _labs.size(),
                        std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count());
}

void MixerLab::PollControl()
{
    // BOG_CONTROL=<file>: test commands, one a line, read as they are appended (for testing without taking the keyboard
    // or the mouse from whoever is at the Mac). key <SDL key name> [shift] / keyup <name> / action <keys.txt action> /
    // mouse <x> <y> / click <x> <y> (points, in the window) / set <setting> <value> (bogCouture.<setting>, this run only).
    if (_controlFile.empty()) return;
    ImGuiIO& io = ImGui::GetIO();
    if (_releaseMouse > 0 && --_releaseMouse == 0) io.AddMouseButtonEvent(0, false);
    if (!_mouseQueue.empty() && _releaseMouse == 0)
    {
        // a click with Shift, a right click or a double click: one event a frame
        auto ev = _mouseQueue.front();
        _mouseQueue.erase(_mouseQueue.begin());
        if (ev.second == 2 || ev.second == 3) io.AddKeyEvent(ImGuiMod_Shift, ev.second == 2);
        else io.AddMouseButtonEvent(ev.first, ev.second == 1);
    }
    if (Now() - _lastControl < 0.05) return;
    _lastControl = Now();
    std::ifstream f(_controlFile);
    if (!f) return;
    f.seekg(0, std::ios::end);
    std::streamoff end = f.tellg();
    if (end < _controlPos) _controlPos = 0;
    if (end == _controlPos) return;
    f.seekg(_controlPos);
    std::string line;
    while (std::getline(f, line))
    {
        if (f.eof()) break; // half a line: next time
        _controlPos = f.tellg();
        std::istringstream in(line);
        std::string cmd, a, b;
        in >> cmd >> a >> b;
        if (cmd == "key" || cmd == "keyup")
        {
            SDL_KeyboardEvent ev{};
            ev.type = cmd == "key" ? SDL_KEYDOWN : SDL_KEYUP;
            ev.keysym.sym = SDL_GetKeyFromName(a.c_str());
            ev.keysym.scancode = SDL_GetScancodeFromKey(ev.keysym.sym);
            ev.keysym.mod = b == "shift" ? KMOD_LSHIFT : KMOD_NONE;
            if (cmd == "key") KeyDown(ev);
            else KeyUp(ev);
        }
        else if (cmd == "action") DoAction(a, false);
        else if (cmd == "play") // play <look name>: as a double click in the look browser (tests)
        {
            std::string rest = Trim(line.substr(line.find("play") + 4));
            PlayLook(rest, "the control file");
        }
        else if (cmd == "type") io.AddInputCharactersUTF8(line.substr(line.find("type") + 5).c_str()); // into the text box in use (tests)
        else if (cmd == "uidump") _uiDump = true; // the look editor's widgets: their places into the log (for clicks)
        else if (cmd == "walkdue") { _walkElapsed = _walkDwell; } // tests: the dwell is up now
        else if (cmd == "set") _config->setString(a, b); // a setting for this run (bogCouture.<a>), e.g. set moodDrives true
        else if (cmd == "savemood") SaveMoodDrives(a == "true"); // as the menu's Save as Default (writes the settings file)
        else if (cmd == "help" || cmd == "settings" || cmd == "menu")
        {
            auto& gui = Poco::Util::Application::instance().getSubsystem<ProjectMGUI>();
            gui.Visible(a != "off");
            if (cmd == "help") gui.ShowHelpWindow();
            if (cmd == "settings") gui.ShowSettingsWindow();
        }
        else if (cmd == "mouse" || cmd == "click")
        {
            io.AddMousePosEvent(static_cast<float>(atof(a.c_str())), static_cast<float>(atof(b.c_str())));
            _lastMouseMove = Now();
            std::string how;
            in >> how;
            if (cmd == "click" && how.empty())
            {
                io.AddMouseButtonEvent(0, true);
                _releaseMouse = 3; // let go a few frames later
            }
            else if (cmd == "click")
            {
                // click x y shift | right | double
                int button = how == "right" ? 1 : 0;
                if (how == "shift") _mouseQueue.push_back({0, 2});
                _mouseQueue.push_back({button, 1});
                _mouseQueue.push_back({button, 0});
                if (how == "double")
                {
                    _mouseQueue.push_back({0, 1});
                    _mouseQueue.push_back({0, 0});
                }
                if (how == "shift") _mouseQueue.push_back({0, 3});
            }
        }
        poco_information_f1(_logger, "control: %s", line);
    }
}

void MixerLab::DrawGroupsColumn(float width, float height, float rowHeight)
{
    ImGui::BeginChild("groups", ImVec2(width, height), ImGuiChildFlags_None, ImGuiWindowFlags_NoNav);
    float fs = ImGui::GetFontSize();
    int ns = NamedSetNow();
    for (size_t g = 0; g < _groups.size(); g++)
    {
        ImGui::PushID(static_cast<int>(g));
        bool on = _groupOn[g] != 0;
        ImGui::PushStyleVar(ImGuiStyleVar_FramePadding, ImVec2(fs * 0.12f, fs * 0.04f));
        ImGui::PushStyleColor(ImGuiCol_CheckMark, ACCENT);
        if (ImGui::Checkbox("##on", &on))
        {
            ToggleGroup(static_cast<int>(g));
        }
        ImGui::PopStyleColor();
        ImGui::PopStyleVar();
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
        {
            ImGui::SetTooltip("in the set or not (%s)", g < 9 ? KeyName("group_" + std::to_string(g + 1)).c_str() : "mouse only");
        }
        ImGui::SameLine(0, fs * 0.3f);
        bool shown = _shownGroup == static_cast<int>(g);
        bool from = !_fromGroup.empty() && _fromGroup == _groups[g].name;
        std::string text = std::to_string(g + 1) + " " + _groups[g].name + (from ? "  <" : "");
        ImGui::PushStyleColor(ImGuiCol_Text, shown ? DARK : (from ? ACCENT : INK));
        ImGui::PushStyleColor(ImGuiCol_Header, TEAL);
        if (ImGui::Selectable(text.c_str(), shown, ImGuiSelectableFlags_AllowDoubleClick, ImVec2(0, rowHeight - fs * 0.3f)))
        {
            if (ImGui::IsMouseDoubleClicked(ImGuiMouseButton_Left)) OpenEditor(_groups[g].name, false);
            _shownGroup = shown ? -1 : static_cast<int>(g);
            _targetGroup = static_cast<int>(g);
        }
        ImGui::PopStyleColor(2);
        if (ImGui::IsItemClicked(ImGuiMouseButton_Right)) OpenEditor(_groups[g].name, false);
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
        {
            ImGui::BeginTooltip();
            ImGui::TextColored(ACCENT, "%s", _groups[g].name.c_str());
            ImGui::TextUnformatted(_groups[g].text.c_str());
            ImGui::TextColored(DIM, "click: show its parts.  double or right click: the look editor");
            ImGui::EndTooltip();
        }
        ImGui::PopID();
    }
    if (_groups.empty())
    {
        ImGui::TextColored(DIM, "no groups yet");
    }
    if (ImGui::SmallButton("+ new look")) OpenEditor("", true);
    if (_shownGroup >= 0 && _shownGroup < static_cast<int>(_groups.size()))
    {
        ImGui::SameLine();
        if (ImGui::SmallButton("edit")) OpenEditor(_groups[_shownGroup].name, false);
    }

    // the named sets
    ImGui::Dummy(ImVec2(1, fs * 0.25f));
    ImGui::TextColored(ACCENT, "SETS");
    ImGui::SameLine();
    ImGui::TextColored(DIM, " %s %s", KeyName("set_prev").c_str(), KeyName("set_next").c_str());
    for (size_t i = 0; i < _sets.size(); i++)
    {
        ImGui::PushID(1000 + static_cast<int>(i));
        bool cur = ns == static_cast<int>(i);
        const NamedSet& st = _sets[i];
        std::string text = st.name + (!st.hasAuto ? std::string() : st.autoDrops == 1 ? std::string("  drop")
                                      : st.autoDrops > 1 ? "  " + std::to_string(st.autoDrops) + " drops"
                                      : st.autoBars == 16 ? std::string("  phrase")
                                      : st.autoBars > 0 ? "  " + std::to_string(st.autoBars) + " bars"
                                      : st.autoSeconds > 0 ? "  " + Fmt(st.autoSeconds) + "s" : std::string("  off"));
        ImGui::PushStyleColor(ImGuiCol_Text, cur ? DARK : INK);
        ImGui::PushStyleColor(ImGuiCol_Header, ACCENT);
        if (ImGui::Selectable(text.c_str(), cur, ImGuiSelectableFlags_AllowDoubleClick, ImVec2(0, rowHeight - fs * 0.3f)))
        {
            if (ImGui::IsMouseDoubleClicked(ImGuiMouseButton_Left)) BeginRenameSet(static_cast<int>(i));
            else
            {
                _recalledSet = static_cast<int>(i) - 1;
                RecallSet(+1);
            }
        }
        ImGui::PopStyleColor(2);
        if (ImGui::IsItemClicked(ImGuiMouseButton_Right)) BeginRenameSet(static_cast<int>(i));
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
        {
            ImGui::SetTooltip("%s\nclick: play this set.  double or right click: rename", _sets[i].text.c_str());
        }
        ImGui::PopID();
    }
    if (ImGui::SmallButton("+ save set")) SaveSetAsNamed();
    ImGui::EndChild();
}

void MixerLab::DrawPlaylistColumn(float width, float height, float rowHeight)
{
    ImGui::BeginChild("playlist", ImVec2(width, height), ImGuiChildFlags_None, ImGuiWindowFlags_NoNav);
    float fs = ImGui::GetFontSize();
    auto tip = [&](const std::string& text) {
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("%s", text.c_str());
    };
    auto small = [&](const std::string& text, const std::string& tipText, bool lit = false) {
        ImGui::PushStyleColor(ImGuiCol_Button, lit ? Alpha(ACCENT, 0.85f) : ImVec4(1, 1, 1, 0.08f));
        ImGui::PushStyleColor(ImGuiCol_Text, lit ? DARK : INK);
        bool hit = ImGui::SmallButton(text.c_str());
        ImGui::PopStyleColor(2);
        tip(tipText);
        return hit;
    };
    if (!_plLoaded)
    {
        ImGui::TextColored(DIM, _plJob.valid() ? "reading ..." : "not read yet");
        if (!_plJob.valid() && small("read mixer_playlists.txt", "")) StartPlaylistsReload();
        ImGui::EndChild();
        return;
    }
    if (_playlists.empty())
    {
        ImGui::TextColored(DIM, "none yet");
        ImGui::TextColored(DIM, "mixer_playlists.txt,");
        ImGui::TextColored(DIM, "next to mixer.py");
        if (small("+ this set  " + KeyName("playlist_add"), "start a playlist with the set on screen")) DoAction("playlist_add", false);
        ImGui::EndChild();
        return;
    }
    const Playlist& pl = _playlists[_plList];
    int n = static_cast<int>(pl.entries.size());

    // which playlist, and on / off
    if (small(_plOn ? "ON" : "off", std::string(_plOn ? "playing: " : "stopped: ") + KeyName("playlist") + " on / off", _plOn)) DoAction("playlist", false);
    ImGui::SameLine(0, fs * 0.4f);
    if (small("<", "the playlist before (" + KeyName("playlist_pick_prev") + ")")) DoAction("playlist_pick_prev", false);
    ImGui::SameLine(0, fs * 0.2f);
    ImGui::TextColored(_plOn ? ACCENT : INK, "%s", pl.name.c_str());
    tip(pl.text + (_playlists.size() > 1 ? "\n" + std::to_string(_plList + 1) + " of " + std::to_string(_playlists.size()) + " playlists" : ""));
    ImGui::SameLine(0, fs * 0.2f);
    if (small(">", "the playlist after (" + KeyName("playlist_pick_next") + ")")) DoAction("playlist_pick_next", false);

    // what plays and what is left of it
    if (_plStarted)
    {
        std::string now = (_plGap ? std::string("(taken out) ") : PlTag(_plIndex) + "  ") + _plCur.label;
        ImGui::TextColored(_plOn ? INK : DIM, "%s", now.c_str());
        ImGui::TextColored(_plOn ? ACCENT : DIM, "%s", (_plOn ? PlLeft() : "stopped").c_str());
    }
    else
    {
        ImGui::TextColored(DIM, "%s", (KeyName("playlist") + " plays it from 1").c_str());
        ImGui::TextUnformatted("");
    }

    // the entries
    int sel = PlSel();
    auto* dl = ImGui::GetWindowDrawList();
    for (int i = 0; i < n; i++)
    {
        const PlEntry& e = pl.entries[i];
        if (_plGap && _plStarted && i == _plIndex)
        {
            ImVec2 c = ImGui::GetCursorScreenPos();
            dl->AddLine(ImVec2(c.x, c.y), ImVec2(c.x + width * 0.8f, c.y), ImGui::GetColorU32(Alpha(ACCENT, 0.7f)), std::max(1.0f, fs * 0.08f));
        }
        ImGui::PushID(2000 + i);
        bool cur = PlCurrentIs(i);
        bool bad = e.kind == "unknown";
        std::string text = std::to_string(i + 1) + " " + (bad ? "? " : "") + e.label;
        ImGui::PushStyleColor(ImGuiCol_Text, cur ? DARK : (bad ? ImVec4(1.0f, 0.45f, 0.4f, 1.0f) : INK));
        ImGui::PushStyleColor(ImGuiCol_Header, ACCENT);
        ImGui::PushStyleColor(ImGuiCol_HeaderHovered, cur ? ImVec4(1.0f, 0.9f, 0.5f, 1.0f) : ImVec4(1, 1, 1, 0.14f));
        if (ImGui::Selectable(text.c_str(), cur, ImGuiSelectableFlags_AllowDoubleClick, ImVec2(width - fs * 0.6f, rowHeight - fs * 0.3f)))
        {
            if (ImGui::IsMouseDoubleClicked(ImGuiMouseButton_Left))
            {
                _plAnnounce = !_plOn;
                PlStart(i, +1, "picked in the panel");
            }
            else _plSel = i;
        }
        ImGui::PopStyleColor(3);
        ImVec2 a = ImGui::GetItemRectMin(), b = ImGui::GetItemRectMax();
        std::string rule = e.ruleText + (e.ownRule ? "" : "*");
        float rw = ImGui::CalcTextSize(rule.c_str()).x;
        dl->AddText(ImVec2(b.x - rw - fs * 0.3f, a.y + (b.y - a.y - fs) * 0.5f), ImGui::GetColorU32(cur ? Alpha(DARK, 0.65f) : DIM), rule.c_str());
        if (cur && _plOn) // how far through it is
        {
            double f = 0;
            if (_plCur.drops > 0) f = static_cast<double>(_drops - _plDropsAt) / _plCur.drops;
            if (_plCur.seconds > 0) f = std::max(f, (Now() - _plStartAt) / _plCur.seconds);
            f = std::min(1.0, std::max(0.0, f));
            dl->AddRectFilled(ImVec2(a.x, b.y - fs * 0.14f), ImVec2(a.x + static_cast<float>((b.x - a.x) * f), b.y), ImGui::GetColorU32(Alpha(DARK, 0.55f)));
        }
        if (i == sel) dl->AddRect(a, b, ImGui::GetColorU32(TEAL), fs * 0.15f, 0, std::max(1.0f, fs * 0.08f));
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
        {
            ImGui::BeginTooltip();
            ImGui::TextColored(ACCENT, "%s", e.label.c_str());
            std::string kind = e.kind == "set" ? "named set: " + Join(e.groups, " + ") : e.kind == "groups" ? "groups: " + Join(e.groups, " + ")
                             : e.kind == "preset" ? (e.presetNames.size() > 1 ? "one of " + std::to_string(e.presetNames.size()) + " presets, at random"
                                                                                  : std::string("pack preset"))
                                                  : std::string("not found");
            ImGui::TextUnformatted(kind.c_str());
            ImGui::TextColored(DIM, "moves on: %s%s", e.ruleText.c_str(), e.ownRule ? "" : " (the playlist's rule)");
            if (e.hasAuto)
            {
                std::string a = e.autoDrops == 1 ? std::string("every drop") : e.autoDrops > 1 ? "every " + std::to_string(e.autoDrops) + " drops"
                              : e.autoSeconds > 0 ? "every " + Fmt(e.autoSeconds) + " s" : std::string("off");
                ImGui::TextColored(DIM, "auto-cycle: %s", a.c_str());
            }
            if (!e.problem.empty()) ImGui::TextColored(ImVec4(1.0f, 0.45f, 0.4f, 1.0f), "%s", e.problem.c_str());
            ImGui::TextColored(DIM, "click: pick it for the buttons.  double click: play it");
            ImGui::EndTooltip();
        }
        ImGui::PopID();
    }
    if (_plGap && _plStarted && _plIndex >= n)
    {
        ImVec2 c = ImGui::GetCursorScreenPos();
        dl->AddLine(ImVec2(c.x, c.y), ImVec2(c.x + width * 0.8f, c.y), ImGui::GetColorU32(Alpha(ACCENT, 0.7f)), std::max(1.0f, fs * 0.08f));
    }
    if (n == 0) ImGui::TextColored(DIM, "no entries yet");
    std::string then = pl.thenKind == "stop" ? "then stop" : pl.thenKind == "playlist" ? "then " + pl.thenName : "then from the top";
    ImGui::TextColored(DIM, "%s", then.c_str());

    // editing: each button has its key
    ImGui::Dummy(ImVec2(1, fs * 0.15f));
    if (small("+ this set", "add the set on screen to the end (" + KeyName("playlist_add") + ")\nnot a named set yet: saved as one first.  Outside the lab: the preset")) DoAction("playlist_add", false);
    ImGui::SameLine(0, fs * 0.25f);
    if (small("rule", "the picked entry's rule, round (" + KeyName("playlist_rule") + ")\nuntil next, 1 2 4 8 drops, 30 s, 1 2 4 min")) DoAction("playlist_rule", false);
    if (small("up", "move the picked entry earlier (" + KeyName("playlist_up") + ")")) DoAction("playlist_up", false);
    ImGui::SameLine(0, fs * 0.25f);
    if (small("down", "move it later (" + KeyName("playlist_down") + ")")) DoAction("playlist_down", false);
    ImGui::SameLine(0, fs * 0.25f);
    if (small("out", "take it out of the playlist (" + KeyName("playlist_remove") + ")\nthe one playing plays on")) DoAction("playlist_remove", false);
    if (!_plProblems.empty())
    {
        ImGui::TextColored(ImVec4(1.0f, 0.45f, 0.4f, 1.0f), "%zu problem%s", _plProblems.size(), _plProblems.size() == 1 ? "" : "s");
        tip(Join(_plProblems, "\n"));
    }
    ImGui::EndChild();
}

void MixerLab::DrawPanel(ImFont* font, float size, float opacity)
{
    ImGuiIO& io = ImGui::GetIO();
    float W = io.DisplaySize.x, H = io.DisplaySize.y;
    float x0 = static_cast<float>(_config->getDouble("hudX", 0.02)) * W, y0 = static_cast<float>(_config->getDouble("hudY", 0.03)) * H;
    // Column widths from the labels, with sub-columns where a list is longer than the panel is tall. If the columns do
    // not fit across, the longest lists scroll instead of wrapping, then the text gets smaller (to 72%), and only then
    // are the columns narrowed.
    float pad, gap, rowH, headerH, colHeadH, stripH, maxW, maxH, gw, pw;
    float width[kSlots];
    int sub[kSlots];
    int rows = 4;
    // SWAP and BACK COLOUR (four and three short lines) are drawn under BACK STYLE, not as columns of their own
    auto stacked = [](int s) { return s == kBackSwap || s == kBackPal; };
    const int columns = kSlots - 2;
    auto total = [&]() {
        float t = gw + pw + gap + pad * 2;
        for (int s = 0; s < kSlots; s++)
            if (!stacked(s)) t += width[s] * static_cast<float>(sub[s]) + gap;
        return t;
    };
    float base = size;
    for (int pass = 0; pass < 2; pass++)
    {
        pad = size * 0.55f, gap = size * 0.75f, rowH = size * 1.32f;
        headerH = size * 1.55f, colHeadH = size * 1.45f, stripH = size * 1.9f;
        maxW = std::max(size * 20, W - x0 - W * 0.015f), maxH = std::max(size * 12, std::min(H * 0.68f, H - y0 - H * 0.015f));
        ImGui::PushFont(font, size);
        rows = std::max(4, static_cast<int>((maxH - pad * 2 - headerH - colHeadH - stripH) / rowH));
        for (int s = 0; s < kSlots; s++)
        {
            float w = ImGui::CalcTextSize((std::string("[L] ") + SLOT_TITLE[s]).c_str()).x + size * 4.5f; // room for the lock
            for (auto& p : _parts[s]) w = std::max(w, ImGui::CalcTextSize(p.label.c_str()).x + size * (IsPick(s) ? 1.2f : 2.4f) +
                                                         (s == kPalette ? size * 2.6f : 0.0f));
            if (_edit.active) w += size * 2.2f;
            width[s] = std::min(w, size * 15.0f);
            sub[s] = std::max(1, (static_cast<int>(_parts[s].size()) + rows - 1) / rows);
        }
        for (int s : {kBackSwap, kBackPal}) // their labels widen BACK STYLE's column
        {
            width[kBackStyle] = std::max(width[kBackStyle], width[s]);
            sub[s] = 1;
        }
        sub[kBackStyle] = 1;
        gw = size * 9.0f;
        for (auto& g : _groups) gw = std::max(gw, ImGui::CalcTextSize(g.name.c_str()).x + size * 4.0f);
        for (auto& st : _sets) gw = std::max(gw, ImGui::CalcTextSize(st.name.c_str()).x + size * 3.0f);
        gw = std::min(gw, size * 16.0f);
        pw = size * 11.0f; // the playlist: its entries, with their rules
        for (auto& pl : _playlists)
        {
            pw = std::max(pw, ImGui::CalcTextSize(pl.name.c_str()).x + size * 6.0f);
            for (auto& e : pl.entries)
                pw = std::max(pw, ImGui::CalcTextSize((e.label + "  " + e.ruleText).c_str()).x + size * 3.0f);
        }
        pw = std::min(pw, size * 19.0f);
        while (total() > maxW)
        {
            int big = -1;
            for (int s = 0; s < kSlots; s++)
                if (!stacked(s) && sub[s] > 1 && (big < 0 || width[s] * static_cast<float>(sub[s]) > width[big] * static_cast<float>(sub[big]))) big = s;
            if (big < 0) break;
            sub[big]--; // that list scrolls instead
        }
        if (pass == 1 || total() <= maxW)
        {
            break;
        }
        ImGui::PopFont();
        size = std::max(base * 0.72f, size * maxW / total() * 0.98f);
    }
    float shrink = total() > maxW ? (maxW - gw - pw - pad * 2 - gap * (columns + 1)) / (total() - gw - pw - pad * 2 - gap * (columns + 1)) : 1.0f;
    int tallest = 4;
    for (int s = 0; s < kSlots; s++)
    {
        width[s] *= shrink;
        if (!stacked(s) && s != kBackStyle) tallest = std::max(tallest, (static_cast<int>(_parts[s].size()) + sub[s] - 1) / sub[s]);
    }
    tallest = std::max(tallest, static_cast<int>(_parts[kBackStyle].size() + _parts[kBackSwap].size() + _parts[kBackPal].size()) + 3);
    tallest = std::max(tallest, static_cast<int>(_groups.size() + _sets.size()) + 4);
    tallest = std::max(tallest, (_playlists.empty() ? 0 : static_cast<int>(_playlists[_plList].entries.size())) + 6);
    float listH = static_cast<float>(std::min(rows, tallest)) * rowH;
    float panelW = std::min(maxW, total()), panelH = pad * 2 + headerH + colHeadH + listH + stripH;

    ImGui::SetNextWindowPos(ImVec2(x0, y0));
    ImGui::SetNextWindowSize(ImVec2(panelW, panelH));
    ImGui::SetNextWindowBgAlpha(0.82f * opacity);
    ImGui::PushStyleVar(ImGuiStyleVar_Alpha, std::min(1.0f, std::max(0.3f, opacity * 1.2f)));
    ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(pad, pad));
    ImGui::PushStyleVar(ImGuiStyleVar_WindowRounding, size * 0.35f);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowBorderSize, 0.0f);
    ImGui::PushStyleVar(ImGuiStyleVar_ItemSpacing, ImVec2(size * 0.3f, size * 0.2f));
    ImGui::PushStyleVar(ImGuiStyleVar_ScrollbarSize, size * 0.45f);
    ImGui::PushStyleVar(ImGuiStyleVar_FrameRounding, size * 0.2f);
    ImGui::PushStyleColor(ImGuiCol_WindowBg, ImVec4(0.03f, 0.03f, 0.04f, 1.0f));
    ImGui::PushStyleColor(ImGuiCol_ChildBg, ImVec4(0, 0, 0, 0));
    ImGui::PushStyleColor(ImGuiCol_Button, ImVec4(1, 1, 1, 0.08f));
    ImGui::PushStyleColor(ImGuiCol_ButtonHovered, ImVec4(1, 1, 1, 0.18f));
    ImGui::PushStyleColor(ImGuiCol_ButtonActive, Alpha(ACCENT, 0.7f));
    ImGui::PushStyleColor(ImGuiCol_FrameBg, ImVec4(1, 1, 1, 0.10f));
    ImGui::PushStyleColor(ImGuiCol_Text, INK);
    constexpr ImGuiWindowFlags flags = ImGuiWindowFlags_NoTitleBar | ImGuiWindowFlags_NoResize | ImGuiWindowFlags_NoMove |
                                       ImGuiWindowFlags_NoSavedSettings | ImGuiWindowFlags_NoNav | ImGuiWindowFlags_NoFocusOnAppearing |
                                       ImGuiWindowFlags_NoScrollbar | ImGuiWindowFlags_NoScrollWithMouse | ImGuiWindowFlags_NoCollapse;
    if (ImGui::Begin("##BogCoutureMixerPanel", nullptr, flags))
    {
        // the top line: what plays and where it came from
        ImGui::TextColored(ACCENT, "MIXER LAB");
        ImGui::SameLine(0, size * 1.2f);
        ImGui::TextColored(DIM, "SET");
        ImGui::SameLine();
        int nsNow = NamedSetNow();
        ImGui::TextUnformatted((SetText() + (nsNow >= 0 ? "  (" + _sets[nsNow].name + ")" : "")).c_str());
        if (_encOn)
        {
            ImGui::SameLine(0, size * 1.2f);
            ImGui::TextColored(DIM, "%s", _encCallback ? "CALLBACK" : "ENCOUNTER");
            ImGui::SameLine();
            ImGui::TextColored(ACCENT, "%s", _encName.c_str());
        }
        if (_walkOn)
        {
            ImGui::SameLine(0, size * 1.2f);
            ImGui::TextColored(ACCENT, "%s", WalkText().c_str());
        }
        else if (!_encOn && !_fromGroup.empty())
        {
            ImGui::SameLine(0, size * 1.2f);
            ImGui::TextColored(DIM, "from");
            ImGui::SameLine();
            ImGui::TextColored(ACCENT, "%s", _fromGroup.c_str());
        }
        std::string hint = KeyName("hud") + " hide (hold: peek)   " + KeyName("lab") + " leave";
        float hw = ImGui::CalcTextSize(hint.c_str()).x;
        // the beat: tempo, bar of the phrase, the beat in the bar (dots)
        std::string tempoText = TempoText();
        if (GateOn()) tempoText += "   GATE " + Fmt(GateLength()); // the beat gate, while it is on
        float tw = ImGui::CalcTextSize(tempoText.c_str()).x + size * 2.8f;
        // the mood's read, just before it (dim: in the log only, unless "Mood Drives Chapters" is on). Where the line is
        // short of room: only the mood, or nothing (the tooltip on the tempo has it too)
        float used = ImGui::GetItemRectMax().x - ImGui::GetWindowPos().x + size;
        float room = panelW - pad - hw - size * 1.5f - tw - size * 1.5f - used;
        std::string moodText = "mood " + MoodText(false);
        if (ImGui::CalcTextSize(moodText.c_str()).x > room && _chapterApplied && _config->getBool("moodDrives", false) && !_chapterName.empty())
            moodText = std::string("mood ") + BogCouture::MoodName(_mood.warm ? _mood.mood : -1) + " \xC2\xB7 " + ChapterShortName(); // without the clock
        if (ImGui::CalcTextSize(moodText.c_str()).x > room) moodText = std::string("mood ") + BogCouture::MoodName(_mood.warm ? _mood.mood : -1);
        float mw = ImGui::CalcTextSize(moodText.c_str()).x;
        if (mw <= room)
        {
            ImGui::SameLine(panelW - pad - hw - size * 1.5f - tw - size * 1.5f - mw);
            ImGui::TextColored(_config->getBool("moodDrives", false) ? INK : DIM, "%s", moodText.c_str());
        }
        if (mw <= room && ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
            ImGui::SetTooltip("what the music sounds like over the last %.0f s, and the chapter it makes\n%s\n%s / %s fewer / more folds and posts, %s hold the look, %s next chapter",
                              _config->getDouble("moodWindow", 40.0), MoodText(true).c_str(), KeyName("intensity_less").c_str(),
                              KeyName("intensity_more").c_str(), KeyName("look_hold").c_str(), KeyName("chapter_next").c_str());
        ImGui::SameLine(std::max(ImGui::GetCursorPosX() + size * 1.5f, panelW - pad - hw - size * 1.5f - tw));
        {
            ImVec2 at = ImGui::GetCursorScreenPos();
            ImGui::TextColored(_tempo.locked ? INK : DIM, "%s", tempoText.c_str());
            DrawBeatDots(ImGui::GetWindowDrawList(), at.x + ImGui::CalcTextSize(tempoText.c_str()).x + size * 0.3f, at.y, size,
                         std::min(1.0f, opacity * 1.2f));
            if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
                ImGui::SetTooltip("the beat the app hears (bar of the 16-bar phrase; the drops put bar 1 on themselves)\nmood: %s\n%s tap (4 taps), %s bar 1 now, %s / %s nudge, %s / %s half / double",
                                  MoodText(true).c_str(),
                                  KeyName("tempo_tap").c_str(), KeyName("bar_one").c_str(), KeyName("nudge_earlier").c_str(),
                                  KeyName("nudge_later").c_str(), KeyName("tempo_halve").c_str(), KeyName("tempo_double").c_str());
        }
        ImGui::SameLine(std::max(ImGui::GetCursorPosX() + size, panelW - pad - hw));
        ImGui::TextColored(DIM, "%s", hint.c_str());
        ImGui::SetCursorPosY(pad + headerH);

        // the columns
        std::string keys[kSlots] = {
            KeyName("source_prev") + " " + KeyName("source_next"),
            KeyName("motion_prev") + " " + KeyName("motion_next"),
            KeyName("geom_1") + "-" + KeyName("geom_6") + " " + KeyName("switch_next") + " " + KeyName("switch_flip"),
            KeyName("look_prev") + " " + KeyName("look_next"),
            KeyName("palette_prev") + " " + KeyName("palette_next"),
            KeyName("post_1") + "-" + KeyName("post_3"),
            KeyName("back_prev") + " " + KeyName("back_next"),
            KeyName("backstyle_next"),
            KeyName("back_swap"),
            KeyName("back_colour")};
        // a column's title is its random-row switch: click it to lock the row (dim, [L]: random picks leave it alone)
        // or put it back on. The row the keys act on (Y / Shift+Y) is underlined.
        auto title = [&](int s) {
            bool rolls = _rollRow[s];
            std::string t = std::string(rolls ? "" : "[L] ") + SLOT_TITLE[s];
            ImVec2 tsz = ImGui::CalcTextSize(t.c_str());
            ImGui::PushStyleColor(ImGuiCol_Text, rolls ? ACCENT : Alpha(DIM, 0.8f));
            ImGui::PushStyleColor(ImGuiCol_Header, ImVec4(0, 0, 0, 0));
            ImGui::PushStyleColor(ImGuiCol_HeaderHovered, ImVec4(1, 1, 1, 0.14f));
            ImGui::PushStyleColor(ImGuiCol_HeaderActive, Alpha(ACCENT, 0.35f));
            if (ImGui::Selectable((t + "##rowtitle").c_str(), false, ImGuiSelectableFlags_None, tsz)) SetRow(s, !rolls, true);
            ImGui::PopStyleColor(4);
            ImVec2 a = ImGui::GetItemRectMin(), b = ImGui::GetItemRectMax();
            if (s == _rowCursor)
                ImGui::GetWindowDrawList()->AddLine(ImVec2(a.x, b.y + 1), ImVec2(b.x, b.y + 1), ImGui::GetColorU32(Alpha(rolls ? ACCENT : DIM, 0.7f)),
                                                    std::max(1.0f, size * 0.07f));
            if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
                ImGui::SetTooltip(rolls ? "%s: random picks change it (R, auto-cycle, playlists, chapters, encounters)\nclick to lock it (%s moves the highlight, %s flips it)"
                                        : "%s: locked, random picks leave it as it is\nclick to let random picks change it again (%s moves the highlight, %s flips it)",
                                  SLOT_TITLE[s], KeyName("random_row_next").c_str(), KeyName("random_row_toggle").c_str());
        };
        for (int s = 0; s < kSlots; s++)
        {
            if (stacked(s)) continue;
            float cw = width[s] * static_cast<float>(sub[s]);
            ImGui::BeginGroup();
            ImGui::PushID(s);
            title(s);
            ImGui::SameLine();
            if (_edit.active && _edit.set < 0)
            {
                const char* modes[] = {"out", "any", "these"};
                ImGui::PushStyleColor(ImGuiCol_Button, _edit.mode[s] ? Alpha(TEAL, 0.55f) : ImVec4(1, 1, 1, 0.08f));
                if (ImGui::SmallButton(modes[_edit.mode[s]]))
                {
                    _edit.mode[s] = (_edit.mode[s] + 1) % 3;
                    _edit.touched[s] = true;
                }
                ImGui::PopStyleColor();
                if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
                    ImGui::SetTooltip("out: the group leaves this slot to the others in the set\nany: every part (*)\nthese: the ticked ones");
            }
            else
            {
                ImGui::TextColored(DIM, "%s", keys[s].c_str());
            }
            ImGui::SetCursorPosY(pad + headerH + colHeadH);
            if (s == kBackStyle)
            {
                // BACK STYLE, then SWAP and BACK COLOUR under it, each with its title and key
                float small = static_cast<float>(_parts[kBackSwap].size() + _parts[kBackPal].size()) * rowH + colHeadH * 2.0f;
                float styleH = std::max(rowH * 3.0f, listH - small);
                DrawColumn(s, cw, styleH, 1, rowH);
                for (int t : {kBackSwap, kBackPal})
                {
                    ImGui::PushID(t);
                    title(t);
                    ImGui::SameLine();
                    ImGui::TextColored(DIM, "%s", keys[t].c_str());
                    DrawColumn(t, cw, static_cast<float>(_parts[t].size()) * rowH, 1, rowH);
                    ImGui::PopID();
                }
            }
            else
            {
                DrawColumn(s, cw, listH, sub[s], rowH);
            }
            ImGui::PopID();
            ImGui::EndGroup();
            ImGui::SameLine(0, gap);
        }
        ImGui::BeginGroup();
        ImGui::TextColored(ACCENT, "GROUPS");
        ImGui::SameLine();
        ImGui::TextColored(DIM, "Shift 1-9 %s %s", KeyName("group_solo_prev").c_str(), KeyName("group_solo_next").c_str());
        ImGui::SetCursorPosY(pad + headerH + colHeadH);
        DrawGroupsColumn(gw, listH, rowH);
        ImGui::EndGroup();
        ImGui::SameLine(0, gap);
        ImGui::BeginGroup();
        ImGui::TextColored(ACCENT, "PLAYLIST");
        ImGui::SameLine();
        ImGui::TextColored(DIM, "%s %s %s %s", KeyName("playlist").c_str(), KeyName("playlist_prev").c_str(), KeyName("playlist_next").c_str(),
                           KeyName("playlist_restart").c_str());
        ImGui::SetCursorPosY(pad + headerH + colHeadH);
        DrawPlaylistColumn(pw, listH, rowH);
        ImGui::EndGroup();

        // the strip (or, while editing a group, the edit bar)
        ImGui::SetCursorPosY(pad + headerH + colHeadH + listH + size * 0.35f);
        ImGui::PushStyleVar(ImGuiStyleVar_FramePadding, ImVec2(size * 0.4f, size * 0.12f));
        if (_edit.active)
        {
            ImGui::TextColored(TEAL, _edit.set >= 0 ? "RENAME SET" : (_edit.group >= 0 ? "EDIT GROUP" : "NEW GROUP"));
            ImGui::SameLine();
            ImGui::SetNextItemWidth(size * 14.0f);
            bool enter = ImGui::InputText("##name", _edit.name, sizeof(_edit.name), ImGuiInputTextFlags_EnterReturnsTrue);
            ImGui::SameLine();
            if (ImGui::Button("save") || enter) SaveEdit();
            ImGui::SameLine();
            if (ImGui::Button("cancel")) _edit = Edit();
            if (_edit.active && _edit.set < 0)
            {
                ImGui::SameLine(0, size);
                ImGui::TextColored(DIM, "click parts to tick them (folds, posts: [x] may be on, [+] always)");
            }
        }
        else
        {
            auto button = [&](const std::string& text, const std::string& tip, bool lit, const char* action) {
                ImGui::PushStyleColor(ImGuiCol_Button, lit ? Alpha(ACCENT, 0.85f) : ImVec4(1, 1, 1, 0.08f));
                ImGui::PushStyleColor(ImGuiCol_Text, lit ? DARK : INK);
                if (ImGui::Button(text.c_str())) DoAction(action, false);
                ImGui::PopStyleColor(2);
                if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("%s", tip.c_str());
                ImGui::SameLine();
            };
            button(_autoCycle ? "AUTO " + AutoText() + "  " + KeyName("auto") : "AUTO off  " + KeyName("auto"),
                   "auto-cycle: a new pick every few seconds, or on the drop (from the set when groups are on)\n" + KeyName("auto") +
                       " on / off,  " + KeyName("auto_mode") + " every few seconds / every drop / every 2 / every 4 drops",
                   _autoCycle, "auto");
            {
                char sb[48];
                if (_sm.readOff) snprintf(sb, sizeof(sb), "SMART no picture###smart");
                else if (!SmartOn()) snprintf(sb, sizeof(sb), "SMART off###smart");
                else if (_sm.have && _sm.valid) snprintf(sb, sizeof(sb), "SMART on %.2f###smart", _sm.score);
                else snprintf(sb, sizeof(sb), "SMART on -.--###smart");
                button(sb, "smart auto-cycle: stays on what looks good, leaves what is dark or boring (click: on / off)\n"
                           "off: auto-cycle and the looks' rhythms exactly as before\nnow: " + SmartText(), SmartOn(), "smart_cycle");
            }
            button("RANDOM  " + KeyName("random"), "a new combination (from the set when groups are on)", false, "random");
            button("SAVE  " + KeyName("save"), "this combination into saved_mixes.txt", false, "save");
            button("DROP  " + KeyName("drop"), "fire the drop", false, "drop");
            button("LOOK EDITOR  " + KeyName("look_editor"), "the look editor and browser: tick parts per row, preview, save, rhythm", false, "look_editor");
            button("AS LOOK  " + KeyName("group_save"), "the look editor, ticked with what is on screen", false, "group_save");
            button(_walkOn ? "WALK on  " + KeyName("walk") : "WALK off  " + KeyName("walk"), "the walk between looks", _walkOn, "walk");
            auto& audio = Poco::Util::Application::instance().getSubsystem<AudioCapture>();
            button("AUDIO " + audio.AudioDeviceName() + "  " + KeyName("audio_next"), "the next audio input", false, "audio_next");
            ImGui::NewLine();
        }
        ImGui::PopStyleVar();
        _panelHovered = ImGui::IsWindowHovered(ImGuiHoveredFlags_RootAndChildWindows | ImGuiHoveredFlags_AllowWhenBlockedByActiveItem);
    }
    ImGui::End();
    ImGui::PopStyleColor(7);
    ImGui::PopStyleVar(7);
    ImGui::PopFont();
}

// ------------------------------------------------------------------------------------------ LOOKS (30 Nov)
// A look is a group (mixer_groups.txt, same line, same syntax). The look editor and browser (Shift+H) tick its parts
// per row with a live preview of its pool; its RHYTHM (rhythm= pace= size= movers= accent= energy=) moves the
// picture while it plays, on the beat clock; the WALK goes from look to look through the night. Every write to a
// file goes through BackupFile first ("Source (for tinkering)/backups/", the last 50 of each file).

namespace {

const int ED_COLUMNS = 8; // SOURCE MOTION LOOK PALETTE FOLDS POSTS BACK BACK STYLE (with SWAP and BACK COLOUR under it)
const int ED_COLSLOT[ED_COLUMNS] = {MixerLab::kSource, MixerLab::kMotion, MixerLab::kLook, MixerLab::kPalette,
                                    MixerLab::kGeom, MixerLab::kPost, MixerLab::kBack, MixerLab::kBackStyle};
const ImVec4 RED(1.0f, 0.45f, 0.4f, 1.0f);


/// A group line: name, its fields in order (key, value), and a comment after #
struct LineParts
{
    std::string name;
    std::vector<std::pair<std::string, std::string>> f;
    std::string comment;
};

LineParts ParseLine(const std::string& text)
{
    LineParts p;
    std::string body = text;
    auto hash = body.find('#');
    if (hash != std::string::npos)
    {
        p.comment = Trim(body.substr(hash));
        body = body.substr(0, hash);
    }
    auto colon = body.find(':');
    if (colon == std::string::npos)
    {
        p.name = Trim(body);
        return p;
    }
    p.name = Trim(body.substr(0, colon));
    std::string rest = body.substr(colon + 1);
    // keys as mixer.py's _slot_spans finds them: letters then '=' (spaces allowed before the '=')
    std::vector<std::array<size_t, 3>> keys; // key start, key end, value start
    for (size_t i = 0; i < rest.size(); i++)
    {
        if (!isalpha(static_cast<unsigned char>(rest[i])) || (i > 0 && isalpha(static_cast<unsigned char>(rest[i - 1])))) continue;
        size_t j = i;
        while (j < rest.size() && isalpha(static_cast<unsigned char>(rest[j]))) j++;
        size_t k = j;
        while (k < rest.size() && (rest[k] == ' ' || rest[k] == '\t')) k++;
        if (k < rest.size() && rest[k] == '=')
        {
            keys.push_back({i, j, k + 1});
            i = k;
        }
    }
    for (size_t n = 0; n < keys.size(); n++)
    {
        size_t end = n + 1 < keys.size() ? keys[n + 1][0] : rest.size();
        p.f.push_back({rest.substr(keys[n][0], keys[n][1] - keys[n][0]), Trim(rest.substr(keys[n][2], end - keys[n][2]))});
    }
    return p;
}

std::string JoinLine(const LineParts& p)
{
    std::string s = p.name + ":";
    for (auto& kv : p.f) s += " " + kv.first + "=" + kv.second;
    if (!p.comment.empty()) s += "  " + p.comment;
    return s;
}

void SetField(LineParts& p, const std::string& key, const std::string& value, bool remove = false)
{
    for (size_t i = 0; i < p.f.size(); i++)
    {
        if (Lower(p.f[i].first) == Lower(key))
        {
            if (remove) p.f.erase(p.f.begin() + static_cast<long>(i));
            else p.f[i].second = value;
            return;
        }
    }
    if (!remove) p.f.push_back({key, value});
}

/// Is this key of a group line the slot s? (folds= geoms= fold=, backcolour= ...)
bool KeyIsSlot(const std::string& key, int s)
{
    std::string k = Lower(key);
    return k == SLOT_GROUPKEY[s] || k == SLOT_JSON[s] || (s == MixerLab::kGeom && (k == "geoms" || k == "geom" || k == "fold")) ||
           (s == MixerLab::kPost && k == "post") || (s == MixerLab::kBackPal && (k == "backcolour" || k == "backcolor")) ||
           (s == MixerLab::kSource && k == "sources") || (s == MixerLab::kMotion && k == "motions") || (s == MixerLab::kLook && k == "looks") ||
           (s == MixerLab::kPalette && k == "palettes");
}

/// A file-safe name for a look's thumbnail
std::string SafeName(const std::string& s)
{
    std::string o;
    for (char ch : Lower(s)) o += isalnum(static_cast<unsigned char>(ch)) ? ch : '_';
    return o.empty() ? std::string("look") : o;
}

void PutBE(std::string& s, uint32_t v)
{
    for (int k = 3; k >= 0; k--) s += static_cast<char>((v >> (k * 8)) & 0xFF);
}

/// A PNG of rows of RGB (top first), made with Poco's zlib stream and CRC (no other library)
bool WritePng(const std::string& path, int w, int h, const std::vector<unsigned char>& rgb)
{
    std::string raw;
    raw.reserve(static_cast<size_t>((w * 3 + 1) * h));
    for (int y = 0; y < h; y++)
    {
        raw += '\0';
        raw.append(reinterpret_cast<const char*>(rgb.data()) + static_cast<size_t>(y) * w * 3, static_cast<size_t>(w) * 3);
    }
    std::ostringstream z;
    {
        Poco::DeflatingOutputStream d(z, Poco::DeflatingStreamBuf::STREAM_ZLIB, 6);
        d.write(raw.data(), static_cast<std::streamsize>(raw.size()));
        d.close();
    }
    auto chunk = [](std::string& out, const char* type, const std::string& data) {
        PutBE(out, static_cast<uint32_t>(data.size()));
        std::string td = std::string(type, 4) + data;
        out += td;
        Poco::Checksum crc(Poco::Checksum::TYPE_CRC32);
        crc.update(td.data(), static_cast<unsigned>(td.size()));
        PutBE(out, crc.checksum());
    };
    std::string png("\x89PNG\r\n\x1a\n", 8), ihdr;
    PutBE(ihdr, static_cast<uint32_t>(w));
    PutBE(ihdr, static_cast<uint32_t>(h));
    ihdr += std::string("\x08\x02\x00\x00\x00", 5); // 8 bits, RGB, deflate, no filter method, no interlace
    chunk(png, "IHDR", ihdr);
    chunk(png, "IDAT", z.str());
    chunk(png, "IEND", "");
    std::string tmp = path + ".tmp";
    {
        std::ofstream f(tmp, std::ios::binary);
        f.write(png.data(), static_cast<std::streamsize>(png.size()));
        if (!f) return false;
    }
    return rename(tmp.c_str(), path.c_str()) == 0;
}

/// An 8-bit RGB or RGBA PNG (not interlaced) into RGBA rows, top first
bool ReadPng(const std::string& path, int& w, int& h, std::vector<unsigned char>& rgba)
{
    std::string s = ReadFile(path);
    if (s.size() < 33 || s.compare(0, 8, std::string("\x89PNG\r\n\x1a\n", 8)) != 0) return false;
    auto be = [&](size_t at) {
        return (static_cast<uint32_t>(static_cast<unsigned char>(s[at])) << 24) | (static_cast<uint32_t>(static_cast<unsigned char>(s[at + 1])) << 16) |
               (static_cast<uint32_t>(static_cast<unsigned char>(s[at + 2])) << 8) | static_cast<uint32_t>(static_cast<unsigned char>(s[at + 3]));
    };
    std::string idat;
    int ct = -1;
    size_t at = 8;
    while (at + 12 <= s.size())
    {
        uint32_t len = be(at);
        std::string type = s.substr(at + 4, 4);
        if (at + 12 + len > s.size()) return false;
        if (type == "IHDR")
        {
            w = static_cast<int>(be(at + 8));
            h = static_cast<int>(be(at + 12));
            if (s[at + 16] != 8 || s[at + 18] != 0 || s[at + 19] != 0 || s[at + 20] != 0) return false; // 8 bits, deflate, filter 0, not interlaced
            ct = static_cast<unsigned char>(s[at + 17]);
        }
        else if (type == "IDAT") idat += s.substr(at + 8, len);
        else if (type == "IEND") break;
        at += 12 + len;
    }
    if ((ct != 2 && ct != 6) || w <= 0 || h <= 0 || w > 4096 || h > 4096) return false;
    int bpp = ct == 6 ? 4 : 3;
    std::string raw;
    try
    {
        std::istringstream in(idat);
        Poco::InflatingInputStream inf(in, Poco::InflatingStreamBuf::STREAM_ZLIB);
        std::ostringstream o;
        o << inf.rdbuf();
        raw = o.str();
    }
    catch (...)
    {
        return false;
    }
    size_t stride = static_cast<size_t>(w) * bpp;
    if (raw.size() < (stride + 1) * static_cast<size_t>(h)) return false;
    std::vector<unsigned char> cur(stride), prev(stride, 0);
    rgba.assign(static_cast<size_t>(w) * h * 4, 255);
    for (int y = 0; y < h; y++)
    {
        int ft = static_cast<unsigned char>(raw[y * (stride + 1)]);
        const unsigned char* line = reinterpret_cast<const unsigned char*>(raw.data()) + y * (stride + 1) + 1;
        for (size_t x = 0; x < stride; x++)
        {
            int a = x >= static_cast<size_t>(bpp) ? cur[x - bpp] : 0, b = prev[x], c = x >= static_cast<size_t>(bpp) ? prev[x - bpp] : 0;
            int v = line[x];
            if (ft == 1) v += a;
            else if (ft == 2) v += b;
            else if (ft == 3) v += (a + b) / 2;
            else if (ft == 4)
            {
                int p = a + b - c, pa = std::abs(p - a), pb = std::abs(p - b), pc = std::abs(p - c);
                v += (pa <= pb && pa <= pc) ? a : (pb <= pc ? b : c);
            }
            cur[x] = static_cast<unsigned char>(v & 0xFF);
        }
        for (int x = 0; x < w; x++)
            for (int k = 0; k < bpp; k++) rgba[(static_cast<size_t>(y) * w + x) * 4 + k] = cur[static_cast<size_t>(x) * bpp + k];
        prev.swap(cur);
    }
    return true;
}

/// A rhythm preset's fields (mixer_looks.py PRESETS)
template <class R>
void PresetInto(R& r, const std::string& p)
{
    r.preset = p;
    for (bool& m : r.movers) m = false;
    r.bar1Fold = r.lastStutter = false;
    r.size = 1;
    r.drop = "";
    if (p == "slowburn") { r.pace = 5; r.drop = "palette"; }
    else if (p == "pulse") { r.pace = 2; r.movers[MixerLab::kGeom] = true; r.drop = "2"; }
    else if (p == "punchy") { r.pace = 2; r.size = 2; r.drop = "all"; }
    else if (p == "hold") { r.pace = 0; r.drop = "all"; }
    else if (p == "float") { r.pace = 4; r.drop = "swell"; } // every change through the veil (VeilNow), the drop a swell
    else r.pace = 2;
    r.on = !p.empty() && p != "none";
}

std::string Stamp()
{
    auto now = std::chrono::system_clock::now();
    std::time_t t = std::chrono::system_clock::to_time_t(now);
    long ms = static_cast<long>(std::chrono::duration_cast<std::chrono::milliseconds>(now.time_since_epoch()).count() % 1000);
    std::tm tm{};
    localtime_r(&t, &tm);
    char b[64];
    snprintf(b, sizeof(b), "%04d-%02d-%02d_%02d%02d%02d_%03ld", tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday, tm.tm_hour, tm.tm_min, tm.tm_sec, ms);
    return b;
}

} // namespace

int MixerLab::GroupIndex(const std::string& name) const
{
    for (size_t g = 0; g < _groups.size(); g++)
        if (Lower(_groups[g].name) == Lower(name)) return static_cast<int>(g);
    return -1;
}

bool MixerLab::BackupFile(const std::string& file)
{
    // a copy of the file as it is now, before it is written: <its folder>/backups/<name>.<date_time_ms>, the last 50 kept
    if (!Poco::File(file).exists()) return true;
    std::string dir = file.substr(0, file.find_last_of('/')) + "/backups";
    try
    {
        Poco::File(dir).createDirectories();
    }
    catch (...)
    {
        poco_error_f1(_logger, "backup: could not make %s", dir);
        return false;
    }
    std::string base = BaseName(file), dest = dir + "/" + base + "." + Stamp();
    for (int k = 2; Poco::File(dest).exists(); k++) dest = dir + "/" + base + "." + Stamp() + "_" + std::to_string(k);
    {
        std::string text = ReadFile(file);
        std::ofstream f(dest, std::ios::binary);
        f.write(text.data(), static_cast<std::streamsize>(text.size()));
        if (!f)
        {
            poco_error_f1(_logger, "backup: could not write %s", dest);
            return false;
        }
    }
    std::vector<std::string> mine;
    if (DIR* d = opendir(dir.c_str()))
    {
        while (dirent* e = readdir(d))
        {
            std::string n = e->d_name;
            if (n.rfind(base + ".", 0) == 0) mine.push_back(n);
        }
        closedir(d);
    }
    std::sort(mine.begin(), mine.end());
    for (size_t i = 0; i + 50 < mine.size(); i++) remove((dir + "/" + mine[i]).c_str());
    poco_information_f1(_logger, "backup: %s", dest);
    return true;
}

bool MixerLab::SetLineField(const std::string& file, int g, const std::string& key, const std::string& value)
{
    if (g < 0 || g >= static_cast<int>(_groups.size())) return false;
    LineParts p = ParseLine(_groups[g].text);
    SetField(p, key, value, value.empty() && key == "near");
    std::string line = JoinLine(p);
    if (!RewriteLine(file, _groups[g].line, _groups[g].text, line)) return false;
    _groups[g].text = line; // until the file is read again
    StartGroupsReload();
    return true;
}

// ---- the night's bans (NEVER): mixer_never.txt next to the groups, one pair a line: source=heels look=teletext

void MixerLab::LoadBans()
{
    if (_bansFile.empty())
    {
        const char* f = getenv("BOG_NEVER_FILE");
        _bansFile = f ? std::string(f) : _groupsFile.substr(0, _groupsFile.find_last_of('/')) + "/mixer_never.txt";
    }
    std::string stamp = MTime(_bansFile) + "/" + std::to_string(_parts[kSource].size());
    if (stamp == _bansStamp) return;
    _bansStamp = stamp;
    _bans.clear();
    std::istringstream in(ReadFile(_bansFile));
    std::string line;
    while (std::getline(in, line))
    {
        std::string body = Trim(line.substr(0, line.find('#')));
        if (body.empty()) continue;
        LineParts p = ParseLine("x:" + body);
        if (p.f.size() != 2) continue;
        Ban b;
        b.text = body;
        int got = 0;
        for (auto& kv : p.f)
        {
            int slot = -1;
            for (int s = 0; s < kSlots; s++)
                if (Lower(kv.first) == SLOT_GROUPKEY[s] || Lower(kv.first) == SLOT_JSON[s]) slot = s;
            if (slot < 0) break;
            int idx = -1;
            for (size_t i = 0; i < _parts[slot].size(); i++)
                if (_parts[slot][i].name == Lower(kv.second)) idx = static_cast<int>(i);
            if (idx < 0) break;
            (got == 0 ? b.slotA : b.slotB) = slot;
            (got == 0 ? b.a : b.b) = idx;
            got++;
        }
        if (got == 2) _bans.push_back(b);
    }
    if (!_bans.empty()) poco_information(_logger, Poco::format("never: %z pairs in %s", _bans.size(), _bansFile));
}

bool MixerLab::SaveBans()
{
    BackupFile(_bansFile);
    std::ostringstream o;
    o << "# NEVER: pairs of parts the Mixer Lab never puts together (Shift+N adds the source and look on screen; the look\n"
         "# browser lists them, with a button to take one out). One pair a line, e.g.  source=heels look=teletext\n";
    for (auto& b : _bans) o << b.text << "\n";
    std::string tmp = _bansFile + ".tmp";
    {
        std::ofstream f(tmp);
        f << o.str();
        if (!f) return false;
    }
    bool ok = rename(tmp.c_str(), _bansFile.c_str()) == 0;
    _bansStamp = MTime(_bansFile) + "/" + std::to_string(_parts[kSource].size());
    return ok;
}

bool MixerLab::Banned(const Combo& c) const
{
    auto has = [&](int s, int i) { return IsPick(s) ? c.sel[s] == i : (i < 48 && (c.on[s] >> i & 1ull)); };
    for (auto& b : _bans)
        if (has(b.slotA, b.a) && has(b.slotB, b.b)) return true;
    return false;
}

void MixerLab::NeverNow()
{
    if (!_on || _parts[kSource].empty()) return;
    LoadBans();
    Ban b{kSource, _c.sel[kSource], kLook, _c.sel[kLook], ""};
    b.text = "source=" + _parts[kSource][b.a].name + " look=" + _parts[kLook][b.b].name;
    for (auto& x : _bans)
        if (x.text == b.text) { Toast("NEVER", "already: " + Label(kSource, b.a) + " with " + Label(kLook, b.b)); return; }
    _bans.push_back(b);
    bool ok = SaveBans();
    poco_information(_logger, "never: " + b.text + (ok ? "" : " (could not write " + _bansFile + ")"));
    ScoreMark(0.1, 3.0, "NEVER");
    Pick(true); // away from it now
    Toast("NEVER", Label(kSource, b.a) + " with " + Label(kLook, b.b) + " again   (mixer_never.txt; " + KeyName("look_editor") + " lists them)");
}

// ---- PREVIOUS: the last 20 combinations

void MixerLab::HistoryTick()
{
    if (!_on || !_ready) return;
    if (!_histInit)
    {
        _histInit = true;
        _histCur = _c;
        return;
    }
    if (_c == _histCur) return;
    if (_histBack == 0)
    {
        _history.push_back(_histCur);
        _historyFrom.push_back(_fromGroup);
        if (_history.size() > 20)
        {
            _history.erase(_history.begin());
            _historyFrom.erase(_historyFrom.begin());
        }
    }
    _histBack = 0;
    _histCur = _c;
}

void MixerLab::PreviousCombo()
{
    if (_history.empty())
    {
        Toast("PREVIOUS", "nothing before this yet");
        return;
    }
    _c = _history.back();
    _fromGroup = _historyFrom.back();
    _history.pop_back();
    _historyFrom.pop_back();
    _histBack = 1; // the combination left is not remembered (pressing again goes further back)
    FitToLab(-1, -1);
    for (int s = 0; s < kSlots; s++) _scrollTo[s] = true;
    Push();
    Remember();
    _frozen = true; // it holds, so it can be loved or kept; \ lets go
    ScoreMark(0.9, 3.0, "brought back with PREVIOUS");
    std::string what = Label(kSource, _c.sel[kSource]) + " / " + Label(kMotion, _c.sel[kMotion]) + " / " + Label(kLook, _c.sel[kLook]);
    poco_information(_logger, "previous: " + what + Poco::format(" (%z more back); held", _history.size()));
    Toast("PREVIOUS", what + "   held (" + KeyName("look_hold") + " lets go, " + KeyName("love") + " loves it)");
}

// ---- LOVE: the parts on screen into the look playing (or "Loved tonight")

void MixerLab::LoveNow()
{
    if (!_on || _parts[kSource].empty()) return;
    if (!_groupsLoaded)
    {
        Toast("LOVE", "one moment: the looks are being read");
        return;
    }
    ScoreMark(0.9, 3.0, "loved");
    int g = LookInForce();
    auto nameOf = [&](int s, int i) { return _parts[s][i].name; };
    if (g < 0)
    {
        g = GroupIndex("Loved tonight");
        if (g < 0)
        {
            // a new look of everything on screen, all "may be"
            std::string line = "Loved tonight:";
            for (int s : GROUP_LINE_ORDER)
            {
                if (IsBackSlot(s) && s != kBack && _c.sel[kBack] == 0) continue;
                std::vector<std::string> v;
                if (IsPick(s)) v.push_back(nameOf(s, _c.sel[s]));
                else
                    for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
                        if (_c.on[s] >> i & 1ull) v.push_back(nameOf(s, static_cast<int>(i)));
                if (IsPick(s) || !v.empty()) line += std::string(" ") + SLOT_GROUPKEY[s] + "=" + Join(v, ",");
            }
            if (AppendLine(_groupsFile, line))
            {
                _lookStats["Loved tonight"].loves++;
                _thumbWant = "Loved tonight";
                _thumbAt = Now() + 0.2;
                Toast("LOVE", "into a new look, Loved tonight   (" + KeyName("look_editor") + " shows it)");
                poco_information(_logger, "love: new look Loved tonight: " + line);
                StartGroupsReload();
            }
            else Note("Could not write " + _groupsFile);
            return;
        }
    }
    Group& gr = _groups[g];
    LineParts p = ParseLine(gr.text);
    std::vector<std::string> added;
    for (int s : GROUP_LINE_ORDER)
    {
        const Spec& sp = gr.slots[s];
        if (!sp.given || sp.any) continue; // a row the look leaves open (or * ) takes anything already
        if (IsBackSlot(s) && s != kBack && _c.sel[kBack] == 0) continue;
        std::vector<std::string> v;
        if (IsPick(s))
        {
            if (!sp.allowed[_c.sel[s]]) v.push_back(nameOf(s, _c.sel[s]));
        }
        else
            for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
                if ((_c.on[s] >> i & 1ull) && !sp.allowed[i] && !sp.always[i]) v.push_back(nameOf(s, static_cast<int>(i)));
        if (v.empty()) continue;
        std::string raw;
        for (auto& kv : p.f)
            if (KeyIsSlot(kv.first, s)) raw = kv.second;
        std::string nv = Trim(raw).empty() ? Join(v, ",") : raw + "," + Join(v, ",");
        bool set = false;
        for (auto& kv : p.f)
            if (KeyIsSlot(kv.first, s)) { kv.second = nv; set = true; }
        if (!set) p.f.push_back({SLOT_GROUPKEY[s], nv});
        for (auto& n : v) added.push_back(n);
    }
    _lookStats[gr.name].loves++;
    if (added.empty())
    {
        Toast("LOVE", gr.name + " has all of this already (loved " + std::to_string(_lookStats[gr.name].loves) + "x tonight)");
        poco_information(_logger, "love: " + gr.name + " (nothing new to add)");
        return;
    }
    std::string line = JoinLine(p);
    if (RewriteLine(_groupsFile, gr.line, gr.text, line))
    {
        gr.text = line;
        Toast("LOVE", "+ " + Join(added, ", ") + "   into " + gr.name);
        poco_information(_logger, "love: " + gr.name + " + " + Join(added, ", "));
        StartGroupsReload();
    }
    else
    {
        Toast("LOVE", "mixer_groups.txt changed; try again", true);
        StartGroupsReload();
    }
}

// ---- thumbnails: <the groups' folder>/look_thumbs/<safe name>.png, 256 pixels across, of the picture (not the HUD)

std::string MixerLab::ThumbPath(const std::string& look) const
{
    std::string dir = _thumbDir.empty() ? _groupsFile.substr(0, _groupsFile.find_last_of('/')) + "/look_thumbs" : _thumbDir;
    return dir + "/" + SafeName(look) + ".png";
}

MixerLab::Thumb* MixerLab::ThumbFor(const std::string& look)
{
    Thumb& t = _thumbs[Lower(look)];
    double now = Now();
    if (now - t.checked < (t.tex ? 5.0 : 1.5)) return t.tex ? &t : nullptr;
    if (_thumbLoadsThisFrame >= 3) return t.tex ? &t : nullptr;
    t.checked = now;
    std::string path = ThumbPath(look), stamp = MTime(path);
    if (stamp == t.stamp) return t.tex ? &t : nullptr;
    _thumbLoadsThisFrame++;
    t.stamp = stamp;
    int w = 0, h = 0;
    std::vector<unsigned char> rgba;
    if (stamp.empty() || !ReadPng(path, w, h, rgba))
    {
        if (t.tex) glDeleteTextures(1, &t.tex);
        t.tex = 0;
        return nullptr;
    }
    GLint prev = 0, align = 4;
    glGetIntegerv(GL_TEXTURE_BINDING_2D, &prev);
    glGetIntegerv(GL_UNPACK_ALIGNMENT, &align);
    if (!t.tex) glGenTextures(1, &t.tex);
    glBindTexture(GL_TEXTURE_2D, t.tex);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, rgba.data());
    glPixelStorei(GL_UNPACK_ALIGNMENT, align);
    glBindTexture(GL_TEXTURE_2D, static_cast<GLuint>(prev));
    t.w = w;
    t.h = h;
    return &t;
}

void MixerLab::CaptureThumb()
{
    // after projectM drew the frame and before the HUD: the window's back buffer holds the picture only. Scaled down
    // through a small framebuffer of our own and read back (a few hundred kilobytes, once).
    std::string look = _thumbWant;
    GLint vp[4] = {0, 0, 0, 0};
    glGetIntegerv(GL_VIEWPORT, vp);
    int W = vp[2], H = vp[3];
    if (W < 64 || H < 64) return;
    const int tw = 256, th = std::max(64, std::min(256, static_cast<int>(std::lround(256.0 * H / W))));
    static GLuint fbo = 0, rb = 0;
    static int fw = 0, fh = 0;
    GLint prevRead = 0, prevDraw = 0, prevRb = 0, packAlign = 4;
    glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &prevRead);
    glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING, &prevDraw);
    glGetIntegerv(GL_RENDERBUFFER_BINDING, &prevRb);
    glGetIntegerv(GL_PACK_ALIGNMENT, &packAlign);
    if (!fbo || fw != tw || fh != th)
    {
        if (!fbo)
        {
            glGenFramebuffers(1, &fbo);
            glGenRenderbuffers(1, &rb);
        }
        glBindRenderbuffer(GL_RENDERBUFFER, rb);
        glRenderbufferStorage(GL_RENDERBUFFER, GL_RGBA8, tw, th);
        glBindFramebuffer(GL_FRAMEBUFFER, fbo);
        glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, rb);
        fw = tw;
        fh = th;
    }
    glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
    glBindFramebuffer(GL_DRAW_FRAMEBUFFER, fbo);
    glBlitFramebuffer(0, 0, W, H, 0, 0, tw, th, GL_COLOR_BUFFER_BIT, GL_LINEAR);
    glBindFramebuffer(GL_READ_FRAMEBUFFER, fbo);
    std::vector<unsigned char> px(static_cast<size_t>(tw) * th * 3), rows(px.size());
    glPixelStorei(GL_PACK_ALIGNMENT, 1);
    glReadPixels(0, 0, tw, th, GL_RGB, GL_UNSIGNED_BYTE, px.data());
    glPixelStorei(GL_PACK_ALIGNMENT, packAlign);
    glBindFramebuffer(GL_READ_FRAMEBUFFER, static_cast<GLuint>(prevRead));
    glBindFramebuffer(GL_DRAW_FRAMEBUFFER, static_cast<GLuint>(prevDraw));
    glBindRenderbuffer(GL_RENDERBUFFER, static_cast<GLuint>(prevRb));
    double sum = 0;
    for (int y = 0; y < th; y++) // GL's rows are bottom first
        memcpy(&rows[static_cast<size_t>(y) * tw * 3], &px[static_cast<size_t>(th - 1 - y) * tw * 3], static_cast<size_t>(tw) * 3);
    for (unsigned char v : rows) sum += v;
    double mean = sum / static_cast<double>(rows.size()) / 255.0;
    static int dark = 0;
    if (mean < 0.012 && ++dark < 6)
    {
        _thumbAt = Now() + 2.0; // a black frame (a load, a breakdown): again in a moment
        return;
    }
    dark = 0;
    _thumbWant.clear();
    std::string path = ThumbPath(look);
    try
    {
        Poco::File(path.substr(0, path.find_last_of('/'))).createDirectories();
    }
    catch (...)
    {
    }
    bool ok = WritePng(path, tw, th, rows);
    _thumbs[Lower(look)].checked = -100;
    poco_information(_logger, Poco::format("thumbnail: %s (%dx%d, mean %.2f)%s", path, tw, th, mean, std::string(ok ? "" : " FAILED")));
}

// ---- the look editor

void MixerLab::EdSeed(const std::string& look, bool fromScreen)
{
    int g = look.empty() ? -1 : GroupIndex(look);
    LookSnap& c = _led.cur;
    c = LookSnap();
    for (int s = 0; s < kSlots; s++) c.tick[s].assign(_parts[s].size(), 0);
    _led.undo.clear();
    _led.dirty = false;
    _led.confirm = 0;
    _led.nearText[0] = 0;
    if (g >= 0 && !fromScreen)
    {
        const Group& gr = _groups[g];
        _led.editing = gr.name;
        _led.origText = gr.text;
        _led.origLine = gr.line;
        snprintf(_led.name, sizeof(_led.name), "%s", gr.name.c_str());
        for (int s = 0; s < kSlots; s++)
        {
            const Spec& sp = gr.slots[s];
            c.given[s] = sp.given;
            for (size_t i = 0; i < _parts[s].size(); i++)
                c.tick[s][i] = sp.any ? 1 : (sp.always[i] && !IsPick(s)) ? 2 : (sp.allowed[i] || sp.always[i]) ? 1 : 0;
        }
        for (int m : gr.moods)
            if (m >= 0 && m < 5) c.mood[m] = true;
        c.rh = gr.rhythm;
        std::vector<std::string> nb = gr.nearNames;
        for (auto& b : gr.nearBlock) nb.push_back("!" + b);
        snprintf(_led.nearText, sizeof(_led.nearText), "%s", Join(nb, ",").c_str());
        _led.sel = gr.name;
    }
    else
    {
        // from what is on screen: every part on it ticked, all "may be" (folds and posts too: nothing is forced on)
        _led.editing.clear();
        _led.origText.clear();
        _led.origLine = 0;
        std::string base = _parts[kSource].empty() ? std::string("look") : _parts[kSource][_c.sel[kSource]].name + " " +
                                                                              _parts[kMotion][_c.sel[kMotion]].name + " " + _parts[kLook][_c.sel[kLook]].name;
        std::string name = base;
        for (int k = 2; GroupIndex(name) >= 0; k++) name = base + " " + std::to_string(k);
        snprintf(_led.name, sizeof(_led.name), "%s", name.c_str());
        for (int s = 0; s < kSlots; s++)
        {
            if (IsBackSlot(s) && s != kBack && _c.sel[kBack] == 0) continue; // no back: style, swap and colour left open
            c.given[s] = true;
            c.touched[s] = true;
            if (IsPick(s))
            {
                if (_c.sel[s] < static_cast<int>(c.tick[s].size())) c.tick[s][_c.sel[s]] = 1;
            }
            else
                for (size_t i = 0; i < _parts[s].size() && i < 48; i++) c.tick[s][i] = (_c.on[s] >> i & 1ull) ? 1 : 0;
        }
        _led.dirty = true;
    }
    _led.pin = false;
    _led.previewSteps = 0;
}

void MixerLab::OpenEditor(const std::string& look, bool fromScreen)
{
    if (!_on || !_ready) return;
    if (!_led.open)
    {
        _led.before = _c;
        _led.groupOnBefore = _groupOn;
        _led.fromBefore = _fromGroup;
        _led.played = false;
        _led.focus = 0;
        _led.col = 0;
        _led.row = 0;
        _led.marked.clear();
        _led.renaming = _led.merging = false;
    }
    _led.open = true;
    EdSeed(look, fromScreen || look.empty());
    _led.scrollToSel = true;
    LoadBans();
    poco_information(_logger, "look editor: open on " + (look.empty() || fromScreen ? std::string("the screen (") + _led.name + ")" : look));
    Toast("LOOK EDITOR", std::string(look.empty() || fromScreen ? "what is on screen" : look) + "   (" + KeyName("look_editor") + " closes, " +
                             KeyName("ed_enter") + " saves)");
}

void MixerLab::CloseEditor(bool keep)
{
    if (!_led.open) return;
    if (!keep && !_led.played)
    {
        // Cancel: what was on screen (and the set) when it opened
        _c = _led.before;
        if (_led.groupOnBefore.size() == _groupOn.size()) _groupOn = _led.groupOnBefore;
        _fromGroup = _led.fromBefore;
        FitToLab(-1, -1);
        Push();
    }
    _led.open = false;
    _led.confirm = 0;
    poco_information(_logger, std::string("look editor: closed") + (keep ? "" : " (cancelled)"));
    Toast("LOOK EDITOR", keep ? "closed" : "closed, nothing saved");
}

void MixerLab::EdPush()
{
    _led.undo.push_back(_led.cur);
    if (_led.undo.size() > 30) _led.undo.erase(_led.undo.begin());
    _led.dirty = true;
}

void MixerLab::EdUndo()
{
    if (_led.undo.empty())
    {
        Toast("UNDO", "nothing to undo");
        return;
    }
    _led.cur = _led.undo.back();
    _led.undo.pop_back();
    EdFit();
    Toast("UNDO", std::to_string(_led.undo.size()) + " more");
}

void MixerLab::EdTick(int slot, int index, int how)
{
    if (slot < 0 || slot >= kSlots || index < 0 || index >= static_cast<int>(_led.cur.tick[slot].size())) return;
    EdPush();
    char& t = _led.cur.tick[slot][index];
    if (how == 0) t = t ? 0 : 1;
    else if (how == 1) t = IsPick(slot) ? (t ? 0 : 1) : (t == 2 ? 1 : 2);
    else if (how == 2) t = std::max<char>(t, 1);
    else t = 0;
    _led.cur.touched[slot] = true;
    bool any = std::find_if(_led.cur.tick[slot].begin(), _led.cur.tick[slot].end(), [](char v) { return v != 0; }) != _led.cur.tick[slot].end();
    _led.cur.given[slot] = IsPick(slot) ? any : true;
    poco_information(_logger, Poco::format("look editor: %s %s %s", std::string(SLOT_TITLE[slot]), _parts[slot][index].name,
                                           std::string(t == 2 ? "ALWAYS" : t == 1 ? "ticked" : "off")));
    EdFit();
}

void MixerLab::EdColumn(int slot, int what)
{
    if (slot < 0 || slot >= kSlots) return;
    EdPush();
    auto& v = _led.cur.tick[slot];
    for (auto& t : v)
    {
        if (what == 0) t = t == 2 ? 2 : 1;
        else if (what == 1) t = 0;
        else t = t ? 0 : 1;
    }
    _led.cur.touched[slot] = true;
    bool any = std::find_if(v.begin(), v.end(), [](char x) { return x != 0; }) != v.end();
    _led.cur.given[slot] = IsPick(slot) ? any : true;
    const char* names[] = {"all", "none", "inverted"};
    poco_information(_logger, Poco::format("look editor: %s %s", std::string(SLOT_TITLE[slot]), std::string(names[what])));
    Toast(SLOT_TITLE[slot], names[what]);
    EdFit();
}

void MixerLab::PoolFor(int g, int slot, std::vector<char>& allowed, std::vector<char>& always, bool& grouped) const
{
    // the parts a row may have in look g (-2: the editor's ticks): named in the look, else from the other looks in
    // the set that name it, else every part
    size_t n = _parts[slot].size();
    allowed.assign(n, 0);
    always.assign(n, 0);
    grouped = true;
    if (g == -2)
    {
        if (_led.cur.given[slot])
        {
            for (size_t i = 0; i < n && i < _led.cur.tick[slot].size(); i++)
            {
                allowed[i] = _led.cur.tick[slot][i] != 0;
                always[i] = _led.cur.tick[slot][i] == 2 && !IsPick(slot);
            }
            return;
        }
        allowed.assign(n, 1);
        grouped = false;
        return;
    }
    if (g >= 0 && g < static_cast<int>(_groups.size()) && _groups[g].slots[slot].given)
    {
        allowed = _groups[g].slots[slot].allowed;
        always = _groups[g].slots[slot].always;
        for (size_t i = 0; i < n; i++) allowed[i] = allowed[i] || always[i];
        return;
    }
    bool any = false;
    for (int o : ActiveGroups())
    {
        const Spec& sp = _groups[o].slots[slot];
        if (o == g || !sp.given) continue;
        any = true;
        for (size_t i = 0; i < n; i++)
        {
            allowed[i] = allowed[i] || sp.allowed[i] || sp.always[i];
            always[i] = always[i] || sp.always[i];
        }
    }
    if (!any)
    {
        allowed.assign(n, 1);
        grouped = false;
    }
}

void MixerLab::EdFit()
{
    // the live preview: what is on screen comes into the ticked pool at once (unless pinned)
    if (!_led.open || _led.pin) return;
    Combo c = _c;
    std::vector<char> al, aw;
    bool grouped;
    for (int s = 0; s < kSlots; s++)
    {
        PoolFor(-2, s, al, aw, grouped);
        if (IsPick(s))
        {
            if (s > kBack && c.sel[kBack] <= 0) continue;
            if (c.sel[s] < static_cast<int>(al.size()) && al[c.sel[s]]) continue;
            std::vector<int> pool;
            for (size_t i = 0; i < al.size(); i++)
                if (al[i]) pool.push_back(static_cast<int>(i));
            if (!pool.empty()) c.sel[s] = pool[_rng() % pool.size()];
        }
        else
            for (size_t i = 0; i < al.size() && i < 48; i++)
            {
                if (!al[i]) c.on[s] &= ~(1ull << i);
                if (aw[i]) c.on[s] |= 1ull << i;
            }
    }
    RequiresFix(c, -1, -1, true);
    if (c == _c) return;
    _c = c;
    FitToLab(-1, -1);
    Push();
}

std::string MixerLab::RhythmFields(const Rhythm& r) const
{
    // the fields as written on the line: the preset, then only what differs from it
    if (!r.on) return "";
    Rhythm base;
    PresetInto(base, r.preset == "custom" ? std::string() : r.preset);
    std::vector<std::string> f;
    if (!r.preset.empty() && r.preset != "none") f.push_back("rhythm=" + r.preset);
    if (r.pace != base.pace || r.preset.empty() || r.preset == "custom") f.push_back(std::string("pace=") + RHYTHM_PACES[std::max(0, std::min(6, r.pace))]);
    if (r.size != base.size) f.push_back(std::string("size=") + RHYTHM_SIZES[std::max(1, std::min(4, r.size)) - 1]);
    bool same = true;
    std::vector<std::string> mv;
    for (int s = 0; s < kSlots; s++)
    {
        same = same && r.movers[s] == base.movers[s];
        if (r.movers[s]) mv.push_back(SLOT_GROUPKEY[s]);
    }
    if (!same) f.push_back("movers=" + (mv.empty() ? std::string("all") : Join(mv, ",")));
    if (r.drop != base.drop || r.bar1Fold != base.bar1Fold || r.lastStutter != base.lastStutter)
    {
        std::vector<std::string> a;
        if (!r.drop.empty()) a.push_back("drop:" + r.drop);
        if (r.bar1Fold) a.push_back("bar1:fold");
        if (r.lastStutter) a.push_back("last:stutter");
        f.push_back("accent=" + (a.empty() ? std::string("none") : Join(a, ",")));
    }
    if (!r.energy) f.push_back("energy=off");
    return Join(f, " ");
}

std::string MixerLab::RhythmText(const Rhythm& r) const
{
    if (!r.on) return "";
    std::string s = r.preset.empty() || r.preset == "custom" ? std::string("custom") : r.preset;
    s += std::string(" (") + RHYTHM_PACES[std::max(0, std::min(6, r.pace))];
    if (r.pace > 0) s += std::string(" x") + RHYTHM_SIZES[std::max(1, std::min(4, r.size)) - 1];
    if (!r.drop.empty()) s += ", drop " + r.drop;
    return s + ")";
}

std::string MixerLab::EdLine() const
{
    const LookSnap& c = _led.cur;
    LineParts p = _led.origText.empty() ? LineParts() : ParseLine(_led.origText);
    LineParts o;
    o.name = Trim(_led.name);
    o.comment = p.comment;
    auto oldRaw = [&](int s) -> std::string {
        for (auto& kv : p.f)
            if (KeyIsSlot(kv.first, s)) return kv.second;
        return "\x01";
    };
    for (int s : GROUP_LINE_ORDER)
    {
        if (!c.touched[s] && !_led.origText.empty())
        {
            std::string raw = oldRaw(s);
            if (raw != "\x01") o.f.push_back({SLOT_GROUPKEY[s], raw});
            continue;
        }
        if (!c.given[s]) continue;
        std::vector<std::string> v;
        size_t n = c.tick[s].size(), k = 0;
        for (size_t i = 0; i < n; i++) k += c.tick[s][i] ? 1 : 0;
        bool allMay = k == n && n > 1 && std::none_of(c.tick[s].begin(), c.tick[s].end(), [](char t) { return t == 2; });
        if (allMay) v.push_back("*"); // every part, and new parts join
        else
            for (size_t i = 0; i < n; i++)
                if (c.tick[s][i]) v.push_back((c.tick[s][i] == 2 && !IsPick(s) ? "+" : "") + _parts[s][i].name);
        if (v.empty() && IsPick(s)) continue;
        o.f.push_back({SLOT_GROUPKEY[s], Join(v, ",")});
    }
    std::vector<std::string> moods;
    for (int m = 0; m < 5; m++)
        if (c.mood[m]) moods.push_back(BogCouture::MoodName(m));
    if (!moods.empty()) o.f.push_back({"mood", Join(moods, ",")});
    std::string rf = RhythmFields(c.rh);
    if (!rf.empty())
    {
        LineParts r = ParseLine("x: " + rf);
        for (auto& kv : r.f) o.f.push_back(kv);
    }
    std::string nearText = Trim(_led.nearText);
    if (!nearText.empty()) o.f.push_back({"near", nearText});
    return JoinLine(o);
}

bool MixerLab::EdSave(bool asNew)
{
    std::string name = Trim(_led.name);
    if (name.empty() || name.find(':') != std::string::npos || name.find('#') != std::string::npos || name.find('+') != std::string::npos ||
        Lower(name).find("bog") != std::string::npos)
    {
        Toast("NAME", "a name, please, without : # + (and no \"bog\")", true);
        return false;
    }
    int g = asNew ? -1 : GroupIndex(_led.editing);
    int clash = GroupIndex(name);
    if (asNew && clash >= 0)
    {
        std::string base = name;
        for (int k = 2; GroupIndex(name) >= 0; k++) name = base + " " + std::to_string(k);
        snprintf(_led.name, sizeof(_led.name), "%s", name.c_str());
    }
    else if (clash >= 0 && clash != g)
    {
        Toast("NAME", "there is a look called " + name + " already (" + KeyName("ed_save_new") + " saves as a new one)", true);
        return false;
    }
    if (g >= 0 && Lower(_groups[g].name) != Lower(name) && !RenameLook(_groups[g].name, name)) return false; // a new name: the named sets follow
    std::string line = EdLine();
    if (asNew && !_led.origText.empty())
    {
        // a copy of an edited look: its untouched rows as they were written
        LineParts lp = ParseLine(line);
        lp.name = name;
        line = JoinLine(lp);
    }
    bool ok = g >= 0 ? RewriteLine(_groupsFile, _groups[g].line, _groups[g].text, line) : AppendLine(_groupsFile, line);
    if (!ok)
    {
        Toast("LOOK", "mixer_groups.txt changed since it was read; try again in a second", true);
        StartGroupsReload();
        return false;
    }
    if (g >= 0)
    {
        _groups[g].text = line;
        if (Lower(_groups[g].name) != Lower(name)) _groups[g].name = name;
    }
    poco_information(_logger, std::string("look editor: saved ") + (g >= 0 ? "(rewrote line " + std::to_string(_groups[g].line) + ") " : "(new) ") + line);
    Toast("LOOK SAVED", name);
    _led.editing = name;
    _led.origText = line;
    _led.sel = name;
    _led.dirty = false;
    for (bool& t : _led.cur.touched) t = false;
    _thumbWant = name;
    _thumbAt = Now() + 0.1;
    StartGroupsReload();
    return true;
}

void MixerLab::PlayLook(const std::string& look, const std::string& why)
{
    int g = GroupIndex(look);
    if (g < 0 || !_on) return;
    _groupOn.assign(_groups.size(), 0);
    _groupOn[g] = 1;
    _recalledSet = -1;
    _shownGroup = _targetGroup = g;
    NewChapterRamp();
    if (_led.open) _led.played = true;
    if (_walkOn && _walkLook != _groups[g].name)
    {
        _walkLook = _groups[g].name;
        _walkElapsed = 0;
        _walkDue = false;
        _walkCrumbs.push_back(_walkLook);
        if (_walkCrumbs.size() > 8) _walkCrumbs.erase(_walkCrumbs.begin());
    }
    bool wasOpen = _led.open;
    _led.open = false; // a real pick from the look (the preview would refit it)
    _pickNoEncounter = true; // played by hand: the look itself first (encounters come on its later picks)
    Pick(true, true);
    _pickNoEncounter = false;
    _led.open = wasOpen;
    _fromGroup = _groups[g].name;
    if (!Poco::File(ThumbPath(look)).exists())
    {
        _thumbWant = _groups[g].name;
        _thumbAt = Now() + 4.0;
    }
    poco_information(_logger, "look: playing " + _groups[g].name + " (" + why + ")");
    Toast("LOOK", _groups[g].name + (_groups[g].rhythm.on ? "   rhythm " + RhythmText(_groups[g].rhythm) : std::string()));
    if (OverBudget(_c)) // played by hand: it plays, but it says so (every combination the look allows is over the budget)
    {
        char cb[96];
        snprintf(cb, sizeof(cb), "%.1f ms over a %.1f ms budget", CostOf(_c) - CostBudget(), CostBudget());
        poco_warning(_logger, "look: " + _groups[g].name + " is heavy: " + Label(kSource, _c.sel[kSource]) + ", " + cb);
        Toast("HEAVY", _groups[g].name + ": " + cb + " (it may stutter)");
    }
}

bool MixerLab::DeleteLook(const std::string& lookIn)
{
    const std::string look = lookIn;
    int g = GroupIndex(look);
    if (g < 0) return false;
    std::vector<LineOp> ops{{_groups[g].line, _groups[g].text, 1, ""}};
    if (!EditFile(_groupsFile, ops))
    {
        Toast("LOOK", "mixer_groups.txt changed since it was read; try again", true);
        StartGroupsReload();
        return false;
    }
    std::vector<std::string> inSets;
    for (auto& st : _sets)
        for (auto& n : st.groups)
            if (Lower(n) == Lower(look)) inSets.push_back(st.name);
    poco_information(_logger, "look editor: deleted " + look + " (line " + std::to_string(_groups[g].line) + ")" +
                                  (inSets.empty() ? "" : "; named sets that name it: " + Join(inSets, ", ")));
    remove(ThumbPath(look).c_str());
    _groups.erase(_groups.begin() + g);
    _groupOn.erase(_groupOn.begin() + g);
    _groupsLoaded = false; // the line numbers moved: no writes until it is read again
    Toast("LOOK DELETED", look + (inSets.empty() ? "" : "   (still named in " + Join(inSets, ", ") + ")"));
    StartGroupsReload();
    return true;
}

bool MixerLab::RenameLook(const std::string& lookIn, const std::string& to)
{
    const std::string look = lookIn; // (often _led.sel itself, which changes below)
    int g = GroupIndex(look);
    std::string name = Trim(to);
    if (g < 0 || name.empty() || name.find_first_of(":#+") != std::string::npos || Lower(name).find("bog") != std::string::npos)
    {
        Toast("NAME", "a name, please, without : # + (and no \"bog\")", true);
        return false;
    }
    if (GroupIndex(name) >= 0 && GroupIndex(name) != g)
    {
        Toast("NAME", "there is a look called " + name + " already", true);
        return false;
    }
    LineParts p = ParseLine(_groups[g].text);
    p.name = name;
    std::string line = JoinLine(p);
    if (!RewriteLine(_groupsFile, _groups[g].line, _groups[g].text, line))
    {
        Toast("LOOK", "mixer_groups.txt changed; try again", true);
        StartGroupsReload();
        return false;
    }
    // the named sets that name it follow (mixer_sets.txt, with its backup)
    std::vector<LineOp> ops;
    for (auto& st : _sets)
    {
        bool hit = false;
        for (auto& n : st.groups) hit = hit || Lower(n) == Lower(look);
        if (!hit) continue;
        std::string text = st.text;
        size_t colon = text.find(':');
        std::string head = text.substr(0, colon + 1), rest = text.substr(colon + 1), out;
        size_t at = 0;
        while (at <= rest.size())
        {
            size_t plus = rest.find('+', at);
            std::string piece = rest.substr(at, plus == std::string::npos ? std::string::npos : plus - at);
            std::string t = Trim(piece);
            // the last piece carries auto= and mood=: compare the name before them
            size_t tail = t.find(" auto=") != std::string::npos ? t.find(" auto=") : t.find(" mood=");
            std::string nm = Trim(tail == std::string::npos ? t : t.substr(0, tail));
            if (Lower(nm) == Lower(look)) piece.replace(piece.find(nm), nm.size(), name);
            out += piece;
            if (plus == std::string::npos) break;
            out += "+";
            at = plus + 1;
        }
        ops.push_back({st.line, st.text, 0, head + out});
    }
    if (!ops.empty() && !EditFile(_setsFile, ops)) Toast("SETS", "mixer_sets.txt changed: its sets still say " + look, true);
    std::string oldThumb = ThumbPath(look), newThumb = ThumbPath(name);
    if (Poco::File(oldThumb).exists() && oldThumb != newThumb) rename(oldThumb.c_str(), newThumb.c_str());
    if (_lookStats.count(look)) _lookStats[name] = _lookStats[look];
    _groups[g].name = name;
    _groups[g].text = line;
    if (_led.sel == look) _led.sel = name;
    if (_led.editing == look)
    {
        _led.editing = name;
        _led.origText = line;
        snprintf(_led.name, sizeof(_led.name), "%s", name.c_str());
    }
    if (_walkLook == look) _walkLook = name;
    poco_information(_logger, "look editor: renamed " + look + " -> " + name + Poco::format(" (%z named sets follow)", ops.size()));
    Toast("RENAMED", look + "  ->  " + name);
    StartGroupsReload();
    return true;
}

bool MixerLab::DuplicateLook(const std::string& lookIn)
{
    const std::string look = lookIn;
    int g = GroupIndex(look);
    if (g < 0) return false;
    std::string base = _groups[g].name + " copy", name = base;
    for (int k = 2; GroupIndex(name) >= 0; k++) name = base + " " + std::to_string(k);
    LineParts p = ParseLine(_groups[g].text);
    p.name = name;
    if (!AppendLine(_groupsFile, JoinLine(p))) return false;
    std::string t = ThumbPath(look);
    if (Poco::File(t).exists()) Poco::File(t).copyTo(ThumbPath(name));
    _led.sel = name;
    _led.scrollToSel = true;
    poco_information(_logger, "look editor: duplicated " + _groups[g].name + " as " + name);
    Toast("DUPLICATE", name);
    StartGroupsReload();
    return true;
}

bool MixerLab::MergeLooks(const std::vector<std::string>& looks, const std::string& nameIn)
{
    // one look from several: the union of their parts (a row any of them leaves open stays open) and of their always
    std::string name = Trim(nameIn);
    if (looks.size() < 2) { Toast("MERGE", "mark two looks or more first (" + KeyName("ed_tick") + " in the browser, or their boxes)", true); return false; }
    if (name.empty() || name.find_first_of(":#+") != std::string::npos || Lower(name).find("bog") != std::string::npos || GroupIndex(name) >= 0)
    {
        Toast("NAME", "a new name for the merged look, please", true);
        return false;
    }
    std::vector<int> gs;
    for (auto& l : looks)
        if (GroupIndex(l) >= 0) gs.push_back(GroupIndex(l));
    std::string line = name + ":";
    for (int s : GROUP_LINE_ORDER)
    {
        bool open = false, anyNamed = false;
        std::vector<char> al(_parts[s].size(), 0), aw(_parts[s].size(), 0);
        for (int g : gs)
        {
            const Spec& sp = _groups[g].slots[s];
            if (!sp.given || sp.any) { open = true; continue; }
            anyNamed = true;
            for (size_t i = 0; i < al.size(); i++)
            {
                al[i] = al[i] || sp.allowed[i] || sp.always[i];
                aw[i] = aw[i] || sp.always[i];
            }
        }
        if (open || !anyNamed) continue;
        std::vector<std::string> v;
        for (size_t i = 0; i < al.size(); i++)
            if (al[i]) v.push_back((aw[i] && !IsPick(s) ? "+" : "") + _parts[s][i].name);
        if (v.empty() && IsPick(s)) continue;
        line += std::string(" ") + SLOT_GROUPKEY[s] + "=" + Join(v, ",");
    }
    std::vector<std::string> moods;
    for (int m = 0; m < 5; m++)
        for (int g : gs)
            if (std::find(_groups[g].moods.begin(), _groups[g].moods.end(), m) != _groups[g].moods.end())
            {
                moods.push_back(BogCouture::MoodName(m));
                break;
            }
    if (!moods.empty()) line += " mood=" + Join(moods, ",");
    for (int g : gs)
        if (_groups[g].rhythm.on)
        {
            line += " " + RhythmFields(_groups[g].rhythm);
            break;
        }
    if (!AppendLine(_groupsFile, line)) return false;
    poco_information(_logger, "look editor: merged " + Join(looks, " + ") + " into " + line);
    Toast("MERGED", Poco::format("%z looks into ", gs.size()) + name);
    _led.sel = name;
    _led.marked.clear();
    _led.scrollToSel = true;
    _thumbWant.clear();
    StartGroupsReload();
    return true;
}

std::vector<std::string> MixerLab::FilteredLooks() const
{
    std::vector<std::string> out;
    std::string f = Lower(Trim(_led.filter));
    std::vector<std::string> words;
    std::istringstream in(f);
    std::string w;
    while (in >> w) words.push_back(w);
    for (auto& g : _groups)
    {
        bool ok = true;
        for (auto& x : words) ok = ok && g.search.find(x) != std::string::npos;
        if (ok) out.push_back(g.name);
    }
    return out;
}

bool MixerLab::EditorKey(const std::string& a)
{
    if (a.empty()) return false;
    auto& L = _led;
    // a question on screen: Return says yes, any other editor key no
    if (L.confirm)
    {
        int q = L.confirm;
        L.confirm = 0;
        if (a == "ed_enter")
        {
            if (q == 1) DeleteLook(L.sel);
            else if (q == 2) CloseEditor(false);
            else if (q == 3)
            {
                L.sel = L.pending;
                EdSeed(L.pending, false);
            }
        }
        else Toast("LOOK EDITOR", "left as it was");
        return true;
    }
    int slot = ED_COLSLOT[std::max(0, std::min(ED_COLUMNS - 1, L.col))];
    // the BACK STYLE column holds SWAP and BACK COLOUR under it: its rows run on into theirs
    auto rowSlot = [&](int col, int row, int& idx) {
        int s = ED_COLSLOT[col];
        idx = row;
        if (s == kBackStyle)
        {
            int a1 = static_cast<int>(_parts[kBackStyle].size()), a2 = static_cast<int>(_parts[kBackSwap].size());
            if (row >= a1 + a2) { idx = row - a1 - a2; return static_cast<int>(kBackPal); }
            if (row >= a1) { idx = row - a1; return static_cast<int>(kBackSwap); }
        }
        return s;
    };
    auto rows = [&](int col) {
        int s = ED_COLSLOT[col];
        return s == kBackStyle ? static_cast<int>(_parts[kBackStyle].size() + _parts[kBackSwap].size() + _parts[kBackPal].size())
                               : static_cast<int>(_parts[s].size());
    };
    if (a == "ed_pane")
    {
        L.focus = 1 - L.focus;
        Toast("LOOK EDITOR", L.focus ? "the browser (Up / Down, Return plays)" : "the columns (arrows, Space ticks)");
        return true;
    }
    if (a == "ed_pin")
    {
        L.pin = !L.pin;
        Toast("PREVIEW", L.pin ? "pinned: this combination holds" : "rolling through the ticked parts");
        return true;
    }
    if (a == "ed_undo") { EdUndo(); return true; }
    if (a == "ed_save_new") { EdSave(true); return true; }
    if (a == "ed_name") { L.focusName = true; return true; }
    if (a == "ed_filter") { L.focus = 1; L.focusFilter = true; return true; }
    if (L.focus == 1)
    {
        std::vector<std::string> list = FilteredLooks();
        int at = -1;
        for (size_t i = 0; i < list.size(); i++)
            if (list[i] == L.sel) at = static_cast<int>(i);
        if (a == "ed_up" || a == "ed_down")
        {
            if (list.empty()) return true;
            at = at < 0 ? 0 : std::max(0, std::min(static_cast<int>(list.size()) - 1, at + (a == "ed_up" ? -1 : 1)));
            L.sel = list[at];
            L.scrollToSel = true;
            if (!L.dirty || L.editing.empty()) EdSeed(L.sel, false);
            else Toast("LOOK", "unsaved changes to " + std::string(L.name) + ": " + KeyName("ed_enter") + " in the columns saves");
            return true;
        }
        if (a == "ed_right" || a == "ed_left") { L.focus = 0; return true; }
        if (L.sel.empty() || GroupIndex(L.sel) < 0) return true;
        if (a == "ed_enter") PlayLook(L.sel, "the browser");
        else if (a == "ed_tick")
        {
            if (L.marked.count(L.sel)) L.marked.erase(L.sel);
            else L.marked.insert(L.sel);
            Toast("MERGE", Poco::format("%z marked", L.marked.size()));
        }
        else if (a == "ed_dup") DuplicateLook(L.sel);
        else if (a == "ed_rename")
        {
            L.renaming = true;
            L.focusRename = true;
            snprintf(L.renameBuf, sizeof(L.renameBuf), "%s", L.sel.c_str());
        }
        else if (a == "ed_delete")
        {
            L.confirm = 1;
            Toast("DELETE", L.sel + "?   " + KeyName("ed_enter") + " yes, any other key no");
        }
        else if (a == "ed_merge")
        {
            L.merging = true;
            L.focusMerge = true;
            snprintf(L.mergeBuf, sizeof(L.mergeBuf), "%s", (L.marked.empty() ? std::string("Merged") : *L.marked.begin() + " and more").c_str());
        }
        return true;
    }
    // the columns
    if (a == "ed_left" || a == "ed_right")
    {
        L.col = Wrap(L.col + (a == "ed_left" ? -1 : 1), ED_COLUMNS);
        L.row = std::min(L.row, std::max(0, rows(L.col) - 1));
        L.scrollCursor = true;
        int idx, s = rowSlot(L.col, L.row, idx);
        Toast(SLOT_TITLE[s], idx < static_cast<int>(_parts[s].size()) ? _parts[s][idx].label : std::string("-"));
        return true;
    }
    if (a == "ed_up" || a == "ed_down")
    {
        L.row = Wrap(L.row + (a == "ed_up" ? -1 : 1), static_cast<size_t>(std::max(1, rows(L.col))));
        L.scrollCursor = true;
        return true;
    }
    if (a == "ed_enter") { EdSave(false); return true; }
    if (a == "ed_tick" || a == "ed_always")
    {
        int idx, s = rowSlot(L.col, L.row, idx);
        EdTick(s, idx, a == "ed_tick" ? (L.cur.tick[s][idx] == 2 ? 3 : 0) : 1);
        int t = L.cur.tick[s][idx];
        Toast(SLOT_TITLE[s], _parts[s][idx].label + (t == 2 ? "   ALWAYS on" : t == 1 ? "   ticked" : "   off"));
        return true;
    }
    if (a == "ed_all" || a == "ed_none" || a == "ed_invert")
    {
        int idx, s = rowSlot(L.col, L.row, idx);
        EdColumn(s, a == "ed_all" ? 0 : a == "ed_none" ? 1 : 2);
        return true;
    }
    (void)slot;
    return true; // the browser's keys do nothing in the columns
}

// ---- rhythm

int MixerLab::LookInForce() const
{
    std::vector<int> a = ActiveGroups();
    if (a.empty()) return -1;
    for (int g : a)
        if (_groups[g].name == _fromGroup) return g;
    if (a.size() == 1) return a[0];
    for (int g : a)
        if (_groups[g].rhythm.on) return g;
    return -1;
}

const MixerLab::Rhythm* MixerLab::RhythmInForce(int& look) const
{
    static Rhythm preview, walkDefault;
    static std::string walkPreset = "-";
    if (_led.open)
    {
        look = -2;
        if (_led.cur.rh.on) return &_led.cur.rh;
        // no rhythm of its own: a gentle roll through the pool, two rows every 2 bars
        PresetInto(preview, "custom");
        preview.pace = 3;
        preview.size = 2;
        preview.drop = "all";
        preview.on = true;
        return &preview;
    }
    look = LookInForce();
    if (look < 0) return nullptr;
    if (_groups[look].rhythm.on) return &_groups[look].rhythm;
    if (_walkOn)
    {
        std::string p = _config->getString("walkRhythm", "slowburn");
        if (p != walkPreset)
        {
            walkPreset = p;
            PresetInto(walkDefault, p);
            walkDefault.on = true;
        }
        return &walkDefault;
    }
    return nullptr;
}

int MixerLab::Energy() const
{
    // the music's energy for the rhythm: -1 in a breakdown (or a sparse stretch), +1 for the 8 bars after a drop and
    // over the last bar of the phrase (the build), else 0
    if (_mood.breakdown || _calm) return -1;
    if (_mood.warm && _mood.mood == BogCouture::kMoodSparse && _mood.confidence > 0.5) return -1;
    if (_barStarts - _dropBar < 8) return 1;
    if (_tempo.locked && _tempo.barInPhrase == 15) return 1;
    return 0;
}

bool MixerLab::RhythmStep(int look, int rowsWanted, const bool* movers, bool foldsOnly, const std::string& why)
{
    // one step: `rowsWanted` rows of the movers change within the look's pool. Pick rows: another of the allowed parts;
    // folds and posts: one optional part flips (on while fewer than the intensity allows are on, else one goes off).
    // Locked rows (random rows) stay; the night's memory, the bans and the lab's texture budget are respected.
    const bool editor = look == -2;
    const double intensity = editor ? 1.0 : Intensity();
    const int cap = intensity < 0.2 ? 0 : intensity < 0.6 ? 1 : intensity < 1.05 ? 2 : intensity < 1.3 ? 3 : 4;
    bool anyMover = false;
    for (int s = 0; s < kSlots && movers; s++) anyMover = anyMover || movers[s];
    std::vector<int> eligible;
    std::vector<char> al[kSlots], aw[kSlots];
    for (int s = 0; s < kSlots; s++)
    {
        if (foldsOnly && s != kGeom) continue;
        if (!foldsOnly && anyMover && !movers[s]) continue;
        if (!editor && !_rollRow[s]) continue;
        if (s > kBack && IsBackSlot(s) && _c.sel[kBack] <= 0) continue;
        bool grouped;
        PoolFor(look, s, al[s], aw[s], grouped);
        int n = 0;
        if (IsPick(s))
        {
            for (size_t i = 0; i < al[s].size(); i++) n += al[s][i] && static_cast<int>(i) != _c.sel[s];
        }
        else
            for (size_t i = 0; i < al[s].size() && i < 48; i++) n += (al[s][i] && !aw[s][i]) || ((_c.on[s] >> i & 1ull) && !aw[s][i]);
        if (n > 0) eligible.push_back(s);
    }
    if (eligible.empty()) return false;
    const bool memory = _config->getBool("noRepeat", true);
    const double cool = std::max(1.0, _config->getDouble("noRepeatMinutes", 20.0)) * 60.0;
    const bool smartPicks = SmartOn() && _config->getBool("scorePicks", true); // smart auto-cycle: weights from the parts' scores
    std::uniform_real_distribution<double> u01(0.0, 1.0);
    struct C
    {
        Combo c;
        double w;
        std::string what;
    };
    std::vector<C> cands;
    for (int tries = 0; tries < 16 && cands.size() < 8; tries++)
    {
        Combo c = _c;
        std::vector<int> rows = eligible;
        std::shuffle(rows.begin(), rows.end(), _rng);
        rows.resize(std::min(rows.size(), static_cast<size_t>(std::max(1, rowsWanted))));
        std::vector<std::string> what;
        for (int s : rows)
        {
            if (IsPick(s))
            {
                std::vector<int> pool;
                for (size_t i = 0; i < al[s].size(); i++)
                    if (al[s][i] && static_cast<int>(i) != c.sel[s]) pool.push_back(static_cast<int>(i));
                if (pool.empty()) continue;
                if (s == kBack && al[s][0] && c.sel[kBack] > 0 && u01(_rng) < std::max(0.0, std::min(1.0, _config->getDouble("randomBackNoneShare", 0.4))))
                    c.sel[s] = 0;
                else c.sel[s] = pool[_rng() % pool.size()];
                what.push_back(std::string(SLOT_TOAST[s]) + " " + _parts[s][c.sel[s]].name);
            }
            else
            {
                std::vector<int> canOn, canOff;
                int onCount = 0;
                for (size_t i = 0; i < al[s].size() && i < 48; i++)
                {
                    bool on = c.on[s] >> i & 1ull;
                    if (aw[s][i]) continue;
                    if (on) { canOff.push_back(static_cast<int>(i)); onCount++; }
                    else if (al[s][i]) canOn.push_back(static_cast<int>(i));
                }
                bool turnOn = !canOn.empty() && (onCount < std::max(1, cap) || canOff.empty()) && (canOff.empty() || u01(_rng) < 0.55);
                if (turnOn)
                {
                    int i = canOn[_rng() % canOn.size()];
                    c.on[s] |= 1ull << i;
                    RequiresFix(c, s, i, true);
                    what.push_back("+ " + std::string(SLOT_TOAST[s]) + " " + _parts[s][i].name);
                }
                else if (!canOff.empty())
                {
                    int i = canOff[_rng() % canOff.size()];
                    c.on[s] &= ~(1ull << i);
                    RequiresFix(c, s, i, false);
                    what.push_back("- " + std::string(SLOT_TOAST[s]) + " " + _parts[s][i].name);
                }
            }
        }
        RequiresFix(c, -1, -1, true);
        if (c == _c || LabFor(c) < 0 || Banned(c)) continue;
        if (OverBudget(c) && CostOf(c) > CostOf(_c) + 1e-6) continue; // never a step heavier past the cost budget
        if (c.sel[kBack] > 0 && c.sel[kBack] < static_cast<int>(_parts[kBack].size()) && _parts[kBack][c.sel[kBack]].name == _parts[kSource][c.sel[kSource]].name)
            continue; // the front behind itself
        double w = 1.0;
        if (memory && !editor)
        {
            if (c.sel[kSource] != _c.sel[kSource]) w *= Freshness("s:" + _parts[kSource][c.sel[kSource]].name, cool);
            if (_combosSeen.count(ComboKey(c))) w *= SmartSeenFactor(ComboKey(c), cool); // 0.002, unless smart auto-cycle knows it as a good one
        }
        if (smartPicks) w *= ScorePrior(c);
        if (LabFor(c) != _loadedLab) w *= 0.25; // a step that needs another lab preset (a load, maybe a compile) is rarer
        cands.push_back({c, w, Join(what, ", ")});
    }
    if (cands.empty()) return false;
    double sum = 0;
    for (auto& k : cands) sum += k.w;
    double r = u01(_rng) * sum;
    size_t i = 0;
    for (; i + 1 < cands.size() && r > cands[i].w; i++) r -= cands[i].w;
    _c = cands[i].c;
    if (_sm.why.empty()) _sm.why = why;
    for (int s = 0; s < kSlots; s++) _scrollTo[s] = true;
    Push();
    if (!editor) Remember();
    _lastRhythmChange = Now();
    std::string name = editor ? std::string("(preview) ") + _led.name : look >= 0 ? _groups[look].name : std::string("-");
    poco_information(_logger, Poco::format("rhythm: %s %s: %s (bar %d/16, beat %d, energy %d, push %d)", name, why, cands[i].what,
                                           _tempo.barInPhrase + 1, _tempo.beatInBar + 1, Energy(), _rhythmPush));
    return true;
}

double MixerLab::VeilNow() const
{
    // up over the rise (smoothly), the change at the top, then clearing over the fall
    const double t = Now() - _veilStart;
    if (t < 0.0 || t > _veilRise + _veilFall) return 0.0;
    auto ss = [](double x) {
        x = std::max(0.0, std::min(1.0, x));
        return x * x * (3.0 - 2.0 * x);
    };
    return t < _veilRise ? ss(t / _veilRise) : 1.0 - ss((t - _veilRise) / _veilFall);
}

void MixerLab::VeilStep(int look, int rows, const bool* movers, bool all, const std::string& why, double rise, double fall)
{
    // the float rhythm's step: the veil starts rising now and the step itself waits for its top (RhythmTick)
    _veilPend = true;
    _veilLook = look;
    _veilRows = rows;
    _veilAll = all;
    _veilWhy = why;
    for (int s = 0; s < kSlots; s++) _veilMovers[s] = movers && movers[s];
    _veilStart = Now();
    _veilRise = rise;
    _veilFall = fall;
    _lastRhythmChange = Now();
}

void MixerLab::RhythmTick(bool drop)
{
    if (!_on || !_ready || _frozen || _calm) return;
    if (_led.open && _led.pin) return;
    int look = -1;
    const Rhythm* r = RhythmInForce(look);
    if (!r) return;
    // the float rhythm: a step waiting under the veil lands at its top
    if (_veilPend && Now() - _veilStart >= _veilRise)
    {
        _veilPend = false;
        _sm.why = _veilWhy;
        if (_veilAll && _veilLook != -2)
        {
            Pick(true);
            _lastRhythmChange = Now();
            poco_information(_logger, "rhythm: " + _rhythmLook + " " + _veilWhy + " (a new pick from the look, under the veil)");
        }
        else RhythmStep(_veilLook, _veilAll ? 99 : _veilRows, _veilMovers, false, _veilWhy + " (under the veil)");
        return;
    }
    if (_veilPend) return;
    const bool floaty = r->preset == "float";
    std::string name = look == -2 ? std::string("(editor)") : _groups[look].name;
    if (name != _rhythmLook)
    {
        _rhythmLook = name;
        _rhythmPush = 0;
        _stutterOn = false;
    }
    const bool energyOn = r->energy && _config->getBool("rhythmEnergy", true) && look != -2;
    int energy = energyOn ? Energy() : 0;
    if (energy != _energySeen)
    {
        poco_information(_logger, Poco::format("rhythm: energy %d -> %d (%s) for %s", _energySeen, energy,
                                               std::string(energy > 0 ? "a build or a drop: faster, more rows" : energy < 0 ? "a breakdown: slower, or holding" : "steady"), name));
        _energySeen = energy;
    }
    // the pace: one step faster (and a row more) per energy and push step; a breakdown one step slower, holding past 8 bars
    int pace = r->pace;
    if (pace > 0)
    {
        // faster with the energy and the push, but never past one step a bar unless the look itself asks for the beat
        int up = std::max(0, energy) + _rhythmPush;
        pace = std::max(r->pace == 1 ? 1 : 2, pace - up);
        if (energy < 0) pace = pace + 1 > 5 ? 0 : pace + 1;
        pace = std::min(6, pace);
    }
    int size = std::max(1, std::min(4, r->size + std::max(0, energy) + _rhythmPush));
    const double gap = Now() - _lastRhythmChange;
    const double minGap = std::max(0.3, _config->getDouble("rhythmMinGap", 1.0)); // no two changes closer: the flash rule
    const bool smart = SmartOn(); // smart auto-cycle (off: every line below does what it always did)
    bool accent = false;          // smart: the bar-1 accent ran on this frame
    bool allRows[kSlots]{};
    if (drop && !r->drop.empty()) _dropPendingAt = Now(); // a drop inside the gap waits for it (up to a second)
    if (Now() - _dropPendingAt > 1.2) _dropPendingAt = -100;
    if (_dropPendingAt > 0 && !r->drop.empty() && gap >= minGap)
    {
        _dropPendingAt = -100;
        // smart auto-cycle: inside its stay a combination keeps its source, look and back through the drop; one light
        // row changes instead (the lab's own drop hit still lands). A drop accent that is a light row anyway stays.
        if (smart && SmartHolding() && r->drop != "palette" && r->drop != "folds" && r->drop != "posts")
        {
            bool light[kSlots]{};
            SmartLightRows(light, nullptr);
            _sm.why = "drop, inside its stay: one light row";
            if (floaty || r->drop == "swell") VeilStep(look, 1, light, false, "drop: held (" + SmartText() + "), one light row", 0.8, 2.6);
            else SmartStep(look, 1, light, "drop: held (" + SmartText() + "), one light row");
            return;
        }
        _sm.why = "drop: " + r->drop;
        // a walk drop is an encounter now and then, at the encounter share
        if (_walkOn && look >= 0 && EncountersOn() && std::uniform_real_distribution<double>(0.0, 1.0)(_rng) <
                                                         std::max(0.0, std::min(1.0, _config->getDouble("encounterShare", 0.33))))
        {
            if (PickEncounter(0, true, false)) { _lastRhythmChange = Now(); return; }
        }
        if (floaty || r->drop == "swell")
        {
            // a swell: the veil rises for 0.8 s and clears over 2.6, the drop's change inside it (swell: one row)
            bool one[kSlots]{};
            int rows = 1;
            bool all = r->drop == "all";
            if (isdigit(static_cast<unsigned char>(r->drop[0]))) rows = atoi(r->drop.c_str());
            for (int k = 0; k < kSlots; k++)
                if (r->drop == SLOT_GROUPKEY[k] || (r->drop == "swap" && k == kBack)) one[k] = true;
            VeilStep(look, rows, one, all, "drop: " + r->drop, 0.8, 2.6);
            return;
        }
        if (r->drop == "all")
        {
            if (look == -2) RhythmStep(look, 99, allRows, false, "drop: all");
            else
            {
                Pick(true);
                _lastRhythmChange = Now();
                poco_information(_logger, "rhythm: " + name + " drop: all (a new pick from the look)");
            }
        }
        else if (isdigit(static_cast<unsigned char>(r->drop[0]))) RhythmStep(look, atoi(r->drop.c_str()), allRows, false, "drop: " + r->drop + " rows");
        else
        {
            bool one[kSlots]{};
            int s = r->drop == "swap" ? kBack : -1;
            for (int k = 0; k < kSlots && s < 0; k++)
                if (r->drop == SLOT_GROUPKEY[k]) s = k;
            if (s >= 0)
            {
                one[s] = true;
                RhythmStep(look, 1, one, false, "drop: " + r->drop);
            }
        }
        return;
    }
    // the last bar's stutter: a fold on at beat 3 of bar 16, off again on bar 1
    if (r->lastStutter && _tempo.locked)
    {
        if (_stutterOn && _tempo.phraseStart && _stutterFold >= 0)
        {
            _c.on[kGeom] &= ~(1ull << _stutterFold);
            RequiresFix(_c, kGeom, _stutterFold, false);
            Push();
            _stutterOn = false;
            _lastRhythmChange = Now();
            poco_information(_logger, "rhythm: " + name + " stutter off on bar 1");
            if (!smart) return;
            accent = true; // smart auto-cycle: the paced step due on this bar still comes (it used to be lost to the accent)
        }
        if (!_stutterOn && _tempo.beatStart && _tempo.barInPhrase == 15 && _tempo.beatInBar == 2 && gap >= 0.6) // (bar 16's own step was 2 beats ago)
        {
            std::vector<char> al, aw;
            bool grouped;
            PoolFor(look, kGeom, al, aw, grouped);
            std::vector<int> off;
            for (size_t i = 0; i < al.size() && i < 48; i++)
                if (al[i] && !(_c.on[kGeom] >> i & 1ull)) off.push_back(static_cast<int>(i));
            if (!off.empty() && _rollRow[kGeom])
            {
                _stutterFold = off[_rng() % off.size()];
                Combo c = _c;
                c.on[kGeom] |= 1ull << _stutterFold;
                if (LabFor(c) >= 0 && !Banned(c) && !OverBudget(c))
                {
                    _c = c;
                    Push();
                    _stutterOn = true;
                    _lastRhythmChange = Now();
                    poco_information(_logger, "rhythm: " + name + " stutter: + fold " + _parts[kGeom][_stutterFold].name + " (bar 16, beat 3)");
                }
            }
            return;
        }
    }
    if (_tempo.phraseStart && r->bar1Fold && gap >= minGap && !accent)
    {
        RhythmStep(look, 1, allRows, true, "bar 1: a fold");
        if (!smart) return;
        accent = true; // smart auto-cycle: the paced step due on this bar still comes (it used to be lost to the accent)
    }
    if (pace <= 0 || (gap < minGap && !accent)) return;
    if (accent && Now() - _sm.movedAt < minGap) return; // (smart auto-cycle's own new pick on this bar is the change)
    int beats = RHYTHM_BEATS[pace];
    if (floaty && beats >= 4)
    {
        // the veil rises over the bar's last beat, so the change lands on the bar
        if (r->pace >= 3) beats = std::max(beats, 8); // ... and brings a step every 2 bars at most, not every bar
        const long next = _tempo.bars + 1;
        bool soon = _tempo.beatStart && _tempo.beatInBar == 3 && (beats == 4 || ((next % (beats / 4)) + beats / 4) % (beats / 4) == 0);
        if (!soon) return;
        size = r->size; // float stays calm: the energy never adds rows ...
        double rise = std::max(0.25, std::min(0.6, 60.0 / std::max(60.0, _tempo.bpm > 0 ? _tempo.bpm : 120.0)));
        bool light[kSlots]{};
        const bool held = smart && SmartHolding(); // smart auto-cycle: inside a stay a step moves only light rows
        if (held && !SmartLightRows(light, r->movers)) return;
        VeilStep(look, size == 4 ? 99 : size, held ? light : r->movers, false, std::string("float every ") + RHYTHM_PACES[pace] + " x" + RHYTHM_SIZES[size - 1], rise, 1.1);
        return;
    }
    bool due = beats == 1 ? _tempo.beatStart
                          : beats == 4 ? _tempo.barStart
                                       : (_tempo.barStart && ((_tempo.bars % (beats / 4)) + beats / 4) % (beats / 4) == 0);
    if (!due) return;
    std::string why = std::string("step every ") + RHYTHM_PACES[pace] + " x" + RHYTHM_SIZES[size - 1];
    if (smart && SmartHolding())
    {
        // smart auto-cycle: inside a stay a step moves only light rows (palette, folds, posts, back colour, swap)
        bool light[kSlots]{};
        if (!SmartLightRows(light, r->movers)) return;
        _sm.why = why + ", inside its stay: light rows";
        SmartStep(look, size == 4 ? 99 : size, light, why + ", held (" + SmartText() + "): light rows");
        return;
    }
    _sm.why = why;
    RhythmStep(look, size == 4 ? 99 : size, r->movers, false, why);
}

// ---- the walk between looks

const std::vector<std::pair<int, double>>& MixerLab::Neighbours(int g)
{
    // two looks are neighbours when they name the same parts (source, palette, look, back): each shared part counts by
    // how rare it is among the looks (a palette every look has counts for little), over the smaller list. near= adds
    // a strong link, near=!X blocks one. The best 8 a look, worked out once each time the file is read.
    static const std::vector<std::pair<int, double>> none;
    std::string stamp = _groupsStamp + "/" + std::to_string(_groups.size());
    if (stamp != _neighbourStamp)
    {
        _neighbourStamp = stamp;
        _neighbours.clear();
        const int slots[] = {kSource, kPalette, kLook, kBack};
        const double weight[] = {1.0, 0.6, 0.5, 0.7};
        size_t n = _groups.size();
        std::vector<std::vector<int>> lists[4];
        std::vector<double> idf[4];
        for (int k = 0; k < 4; k++)
        {
            int s = slots[k];
            lists[k].resize(n);
            std::vector<int> count(_parts[s].size(), 0);
            for (size_t g2 = 0; g2 < n; g2++)
            {
                const Spec& sp = _groups[g2].slots[s];
                if (!sp.given || sp.any) continue;
                for (size_t i = 0; i < sp.allowed.size(); i++)
                    if (sp.allowed[i] && !(s == kBack && i == 0)) lists[k][g2].push_back(static_cast<int>(i));
                if (lists[k][g2].size() > 12) lists[k][g2].clear(); // a long list says little
                for (int i : lists[k][g2]) count[i]++;
            }
            idf[k].resize(count.size());
            for (size_t i = 0; i < count.size(); i++) idf[k][i] = count[i] ? std::log(static_cast<double>(n + 1) / count[i]) / std::log(static_cast<double>(n + 1)) : 0.0;
        }
        std::vector<std::vector<std::pair<int, double>>> all(n);
        for (size_t a = 0; a < n; a++)
            for (size_t b = a + 1; b < n; b++)
            {
                double sc = 0;
                for (int k = 0; k < 4; k++)
                {
                    const auto &la = lists[k][a], &lb = lists[k][b];
                    if (la.empty() || lb.empty()) continue;
                    double shared = 0;
                    for (int i : la)
                        if (std::find(lb.begin(), lb.end(), i) != lb.end()) shared += idf[k][i];
                    sc += weight[k] * shared / static_cast<double>(std::min(la.size(), lb.size()));
                }
                auto named = [&](size_t x, size_t y, const std::vector<std::string>& v) {
                    for (auto& nm : v)
                        if (Lower(nm) == Lower(_groups[y].name)) return true;
                    (void)x;
                    return false;
                };
                if (named(a, b, _groups[a].nearNames) || named(b, a, _groups[b].nearNames)) sc += 3.0;
                if (named(a, b, _groups[a].nearBlock) || named(b, a, _groups[b].nearBlock)) sc = 0;
                if (sc >= 0.12)
                {
                    all[a].push_back({static_cast<int>(b), sc});
                    all[b].push_back({static_cast<int>(a), sc});
                }
            }
        for (size_t a = 0; a < n; a++)
        {
            auto& v = all[a];
            std::sort(v.begin(), v.end(), [](auto& x, auto& y) { return x.second > y.second; });
            if (v.size() > 8) v.resize(8);
            _neighbours[static_cast<int>(a)] = v;
        }
        poco_information(_logger, Poco::format("walk: neighbours worked out for %z looks", n));
    }
    auto it = _neighbours.find(g);
    return it == _neighbours.end() ? none : it->second;
}

std::string MixerLab::WalkChoose(bool longJump, std::string& reason)
{
    // the next look: now and then a THROWBACK (a look from earlier tonight, rested walkThrowbackMinutes, favourites
    // first: loved and long-played), else a NEIGHBOUR of this one by how close and how fresh (a changeover: two steps
    // away). With Mood Drives Chapters on, looks whose mood= fits the music come first.
    const double now = Now();
    const double cool = std::max(0.1, _config->getDouble("walkThrowbackMinutes", 20.0)) * 60.0;
    const double share = std::max(0.0, std::min(1.0, _config->getDouble("walkThrowbackShare", 0.25)));
    std::uniform_real_distribution<double> u01(0.0, 1.0);
    const bool moods = _config->getBool("moodDrives", false) && _mood.warm && _mood.mood >= 0;
    auto moodW = [&](int g) {
        if (!moods || _groups[g].moods.empty()) return 1.0;
        return std::find(_groups[g].moods.begin(), _groups[g].moods.end(), _mood.mood) != _groups[g].moods.end() ? 3.0 : 0.15;
    };
    auto pickW = [&](const std::vector<std::pair<int, double>>& c) -> int {
        double sum = 0;
        for (auto& x : c) sum += x.second;
        if (sum <= 0) return -1;
        double r = u01(_rng) * sum;
        for (auto& x : c)
        {
            if (r <= x.second) return x.first;
            r -= x.second;
        }
        return c.back().first;
    };
    int cur = GroupIndex(_walkLook);
    if (u01(_rng) < (longJump ? 0.5 : share))
    {
        std::vector<std::pair<int, double>> c;
        for (auto& st : _lookStats)
        {
            int g = GroupIndex(st.first);
            if (g < 0 || g == cur || st.second.visits == 0 || st.second.lastEnd < 0 || now - st.second.lastEnd < cool) continue;
            c.push_back({g, (1.0 + 2.0 * st.second.loves + st.second.playSeconds / 300.0) * moodW(g)});
        }
        int g = pickW(c);
        if (g >= 0)
        {
            const LookStats& st = _lookStats[_groups[g].name];
            reason = Poco::format("throwback (last on %s ago, loved %d, played %s)", Clock(now - st.lastEnd), st.loves, Clock(st.playSeconds));
            return _groups[g].name;
        }
    }
    std::vector<std::pair<int, double>> c;
    std::set<int> direct;
    if (cur >= 0)
        for (auto& nb : Neighbours(cur)) direct.insert(nb.first);
    if (cur >= 0)
    {
        if (longJump)
        {
            for (int d : direct)
                for (auto& nb : Neighbours(d))
                    if (nb.first != cur && !direct.count(nb.first))
                        c.push_back({nb.first, nb.second * Freshness("look:" + _groups[nb.first].name, cool) * moodW(nb.first)});
        }
        if (c.empty())
            for (auto& nb : Neighbours(cur)) c.push_back({nb.first, nb.second * Freshness("look:" + _groups[nb.first].name, cool) * moodW(nb.first)});
    }
    int g = pickW(c);
    if (g >= 0)
    {
        reason = longJump && !direct.count(g) ? "a longer jump (two steps away)" : "neighbour";
        for (auto& nb : cur >= 0 ? Neighbours(cur) : std::vector<std::pair<int, double>>())
            if (nb.first == g) reason += Poco::format(" (closeness %.2f)", nb.second);
        if (moods && !_groups[g].moods.empty()) reason += std::string(", mood ") + BogCouture::MoodName(_mood.mood);
        return _groups[g].name;
    }
    // no neighbours: any look, fresh first
    for (size_t k = 0; k < _groups.size(); k++)
        if (static_cast<int>(k) != cur) c.push_back({static_cast<int>(k), Freshness("look:" + _groups[k].name, cool) * moodW(static_cast<int>(k))});
    g = pickW(c);
    reason = "any look (no neighbours)";
    return g >= 0 ? _groups[g].name : std::string();
}

void MixerLab::WalkMove(const std::string& to, const std::string& reason, bool longJump)
{
    int g = GroupIndex(to);
    if (g < 0) return;
    const Combo out = _c;
    const std::string from = _walkLook;
    _groupOn.assign(_groups.size(), 0);
    _groupOn[g] = 1;
    _recalledSet = -1;
    _shownGroup = _targetGroup = g;
    NewChapterRamp();
    EndEncounter(true);
    // the BRIDGE: the first pick in the new look keeps something of the one going out (the source, palette or back; a
    // throwback carries the back or the palette across)
    const bool throwback = reason.rfind("throwback", 0) == 0;
    std::vector<Combo> sharing, others, heavy;
    std::set<std::string> keys;
    for (int tries = 0; tries < 48 && sharing.size() < 12; tries++)
    {
        int f;
        Combo c = PickOnce({g}, f, Intensity());
        bool light = FitBudget(c, &_groups[g], false);
        if (LabFor(c) < 0 || Banned(c) || c == out || !keys.insert(ComboKey(c)).second) continue;
        if (!light)
        {
            heavy.push_back(c); // over the cost budget even slimmed: only if the look has nothing lighter
            continue;
        }
        bool shares = c.sel[kSource] == out.sel[kSource] || c.sel[kPalette] == out.sel[kPalette] || (out.sel[kBack] > 0 && c.sel[kBack] == out.sel[kBack]);
        if (throwback) shares = c.sel[kPalette] == out.sel[kPalette] || (out.sel[kBack] > 0 && c.sel[kBack] == out.sel[kBack]);
        (shares ? sharing : others).push_back(c);
    }
    if (sharing.empty() && others.empty()) others = heavy;
    Combo pick = out;
    std::string kept;
    auto carriedText = [&](const Combo& c) {
        std::vector<std::string> v;
        if (!throwback && c.sel[kSource] == out.sel[kSource]) v.push_back("the source " + Label(kSource, c.sel[kSource]));
        if (c.sel[kPalette] == out.sel[kPalette]) v.push_back("the palette " + Label(kPalette, c.sel[kPalette]));
        if (out.sel[kBack] > 0 && c.sel[kBack] == out.sel[kBack]) v.push_back("the back " + Label(kBack, c.sel[kBack]));
        return Join(v, ", ");
    };
    const bool memory = _config->getBool("noRepeat", true);
    auto fresh = [&](std::vector<Combo>& v) {
        std::vector<Combo> f;
        for (auto& c : v)
            if (!memory || !_combosSeen.count(ComboKey(c))) f.push_back(c);
        return f.empty() ? v : f;
    };
    if (!sharing.empty())
    {
        auto f = fresh(sharing);
        pick = f[_rng() % f.size()];
        kept = "kept " + carriedText(pick);
    }
    else
    {
        // none shares by itself: carry one across where the look allows it, else the palette anyway (for the crossing)
        Combo base = out; // (the look holds nothing the lab can show: it stays)
        if (!others.empty())
        {
            auto f = fresh(others);
            base = f[_rng() % f.size()];
        }
        std::vector<int> order = throwback ? std::vector<int>{kBack, kPalette} : std::vector<int>{kPalette, kBack, kSource};
        bool done = false;
        for (int s : order)
        {
            if (s == kBack && out.sel[kBack] <= 0) continue;
            std::vector<char> al, aw;
            bool grouped;
            PoolFor(g, s, al, aw, grouped);
            if (out.sel[s] >= static_cast<int>(al.size()) || !al[out.sel[s]] || !_rollRow[s]) continue;
            Combo c = base;
            c.sel[s] = out.sel[s];
            if (s == kBack)
                for (int k = 1; k < 4; k++) c.sel[kBack + k] = out.sel[kBack + k];
            if (LabFor(c) < 0 || Banned(c) || (OverBudget(c) && !OverBudget(base))) continue;
            pick = c;
            kept = "carried " + carriedText(c);
            done = true;
            break;
        }
        if (!done)
        {
            pick = base;
            pick.sel[kPalette] = out.sel[kPalette];
            if (LabFor(pick) < 0) pick = base;
            kept = pick.sel[kPalette] == out.sel[kPalette] ? "carried the palette " + Label(kPalette, pick.sel[kPalette]) + " (outside the look, for the crossing)"
                                                           : "nothing shared (the lab could not hold it)";
        }
    }
    _c = pick;
    _fromGroup = _groups[g].name;
    for (int s = 0; s < kSlots; s++) _scrollTo[s] = true;
    FitToLab(-1, -1);
    Push();
    Remember();
    _lastRhythmChange = Now();
    double now = Now();
    if (!from.empty()) _lookStats[from].lastEnd = now;
    LookStats& st = _lookStats[_groups[g].name];
    st.visits++;
    st.lastStart = now;
    st.lastEnd = now;
    _seenAt["look:" + _groups[g].name] = now;
    _walkLook = _groups[g].name;
    _walkCrumbs.push_back(_walkLook);
    if (_walkCrumbs.size() > 8) _walkCrumbs.erase(_walkCrumbs.begin());
    double lo = std::max(0.05, _config->getDouble("walkDwellMin", 3.0)), hi = std::max(lo, _config->getDouble("walkDwellMax", 6.0));
    _walkDwell = std::uniform_real_distribution<double>(lo, hi)(_rng) * 60.0;
    _walkElapsed = 0;
    _walkDue = _walkLong = false;
    _walkNext = WalkChoose(false, _walkNextWhy);
    if (!_thumbWant.empty() || !Poco::File(ThumbPath(_walkLook)).exists())
    {
        if (_thumbWant.empty()) { _thumbWant = _walkLook; _thumbAt = now + 5.0; }
    }
    std::string what = Label(kSource, _c.sel[kSource]) + " / " + Label(kMotion, _c.sel[kMotion]) + " / " + Label(kLook, _c.sel[kLook]) +
                       (_c.sel[kPalette] > 0 ? " / " + Label(kPalette, _c.sel[kPalette]) : "") + (_c.sel[kBack] > 0 ? " over " + Label(kBack, _c.sel[kBack]) : "");
    poco_information(_logger, Poco::format("walk: %s: %s -> %s (bar %d/16, beat %d); bridge: %s; %s; dwell %s; next: %s (%s)%s", reason,
                                           from.empty() ? std::string("(start)") : from, _walkLook, _tempo.barInPhrase + 1, _tempo.beatInBar + 1, kept,
                                           what, Clock(_walkDwell), _walkNext, _walkNextWhy,
                                           std::string(longJump ? " [changeover]" : "") +
                                               (_config->getBool("moodDrives", false) && _mood.warm ? std::string(" [music: ") + BogCouture::MoodName(_mood.mood) +
                                                                                                         ", look: " + (_groups[g].moods.empty() ? std::string("untagged") : [&] { std::vector<std::string> v; for (int m : _groups[g].moods) v.push_back(BogCouture::MoodName(m)); return Join(v, ","); }()) + "]"
                                                                                                   : std::string())));
}

void MixerLab::WalkToggle(bool on, const std::string& why)
{
    if (on == _walkOn) return;
    _walkOn = on;
    _config->setBool("walk", on);
    poco_information(_logger, std::string("walk: ") + (on ? "ON" : "off") + " (" + why + ")");
    if (on)
    {
        if (!_on) EnterLab();
        _walkLook.clear();
        int g = LookInForce();
        if (g >= 0)
        {
            _walkLook = _groups[g].name;
            _walkCrumbs.push_back(_walkLook);
            _lookStats[_walkLook].visits++;
            _lookStats[_walkLook].lastStart = Now();
            double lo = std::max(0.05, _config->getDouble("walkDwellMin", 3.0)), hi = std::max(lo, _config->getDouble("walkDwellMax", 6.0));
            _walkDwell = std::uniform_real_distribution<double>(lo, hi)(_rng) * 60.0;
            _walkElapsed = 0;
            _walkNext = WalkChoose(false, _walkNextWhy);
        }
        Toast("WALK", "on" + (_walkLook.empty() ? std::string(": a first look on the next bar") : ": from " + _walkLook) + "   (" +
                          KeyName("walk_next") + " next look, " + KeyName("walk_stay") + " stay)");
    }
    else Toast("WALK", "off: the look stays, auto-cycle and chapters as before");
}

void MixerLab::WalkStatsTick(double dt)
{
    // how long each look plays tonight (the throwbacks' favourites), and its thumbnail the first time it plays
    int g = LookInForce();
    if (g < 0 || !_on || dt <= 0 || dt > 1.0) return;
    LookStats& st = _lookStats[_groups[g].name];
    if (st.lastStart < 0 || Now() - st.lastEnd > 2.0)
    {
        st.lastStart = Now();
        if (!_walkOn) st.visits++;
    }
    st.playSeconds += dt;
    st.lastEnd = Now();
    if (_thumbWant.empty() && Now() - st.lastStart > 4.0 && Now() - _labLoadedAt > 2.0 && !_led.open)
    {
        Thumb& t = _thumbs[Lower(_groups[g].name)];
        if (t.stamp.empty() && Now() - t.checked > 3.0 && MTime(ThumbPath(_groups[g].name)).empty())
        {
            t.checked = Now();
            _thumbWant = _groups[g].name;
            _thumbAt = Now();
        }
    }
}

void MixerLab::WalkTick(bool drop)
{
    (void)drop;
    if (!_walkOn || !_on || !_ready || !_groupsLoaded || _frozen || _plOn || _led.open || _groups.empty()) return;
    double now = Now();
    double dt = std::max(0.0, std::min(0.5, now - _lastTickAt));
    if (_walkLook.empty() || GroupIndex(_walkLook) < 0)
    {
        if (!_tempo.barStart && _tempo.everLocked) return;
        // a first look: the favourite of tonight, else any
        std::string reason = "start";
        int best = -1;
        double bw = -1;
        for (auto& st : _lookStats)
        {
            int g = GroupIndex(st.first);
            double w = st.second.loves * 2.0 + st.second.playSeconds / 300.0;
            if (g >= 0 && w > bw) { bw = w; best = g; }
        }
        if (best < 0) best = static_cast<int>(_rng() % _groups.size());
        WalkMove(_groups[best].name, reason, false);
        return;
    }
    int e = Energy();
    _walkElapsed += dt * (e > 0 ? 1.3 : e < 0 ? 0.7 : 1.0); // the dwell passes faster in a build, slower in a breakdown
    if (_mood.changeover && _walkElapsed > 45.0 && !_walkLong)
    {
        _walkLong = _walkDue = true;
        _walkDueAt = now;
        _walkDueBars = _barStarts;
        poco_information(_logger, "walk: a DJ changeover (" + _mood.changeoverWhy + "): a longer jump on the next bar");
    }
    if (!_walkDue && _walkElapsed >= _walkDwell)
    {
        _walkDue = true;
        _walkDueAt = now;
        _walkDueBars = _barStarts;
    }
    if (!_walkDue) return;
    // land on bar 1 of the phrase (a changeover or the key: the next bar); if bar 1 does not come in 17 bars, any bar
    bool land = (_walkLong || _walkNowKey) ? _tempo.barStart : (_tempo.phraseStart || (_tempo.barStart && _barStarts - _walkDueBars > 17));
    if (!land) return;
    std::string reason, to;
    bool moodOff = false;
    if (!_walkLong && !_walkNext.empty() && GroupIndex(_walkNext) >= 0)
    {
        int g = GroupIndex(_walkNext);
        moodOff = _config->getBool("moodDrives", false) && _mood.warm && !_groups[g].moods.empty() &&
                  std::find(_groups[g].moods.begin(), _groups[g].moods.end(), _mood.mood) == _groups[g].moods.end();
        if (!moodOff)
        {
            to = _walkNext;
            reason = _walkNextWhy;
        }
    }
    if (to.empty()) to = WalkChoose(_walkLong, reason);
    if (to.empty()) return;
    if (_walkLong) reason = "changeover: " + reason;
    if (_walkNowKey) reason = "the next-look key: " + reason;
    _walkNowKey = false;
    WalkMove(to, reason, _walkLong);
}

std::string MixerLab::WalkText() const
{
    if (!_walkOn) return "";
    std::string s = "WALK  " + (_walkLook.empty() ? std::string("(starting)") : _walkLook);
    if (!_walkNext.empty())
        s += "  -> next: " + _walkNext + (_walkDue ? std::string(" on the next phrase") : " in " + Clock(std::max(0.0, _walkDwell - _walkElapsed)));
    if (_frozen) s += "  (held)";
    if (_plOn) s += "  (the playlist plays)";
    return s;
}

// ---- SMART AUTO-CYCLE (10 Dec 2026): stay on what looks good, leave what is dark or boring. Benji: "it stays with
// good combos for longer but skips off the bad ones quick or never selects them. Bad combos are usually too dark or
// boring, where the look source / back is not pulling its weight." One switch, bogCouture.scoreDrives (SMART in the
// panel's strip, "smart" in the editor's rhythm row, Mixer > Looks, the phone's Control page), on by default. Off:
// nothing here runs (no read-back, no file) and auto-cycle and the looks' rhythms are exactly as they were.
//   - THE SCORE (ScoreTick, 20 times a second): the finished picture, before the HUD, averaged down to 64 x 36 (the
//     same at any window size) and read back through a pixel buffer, taken out once its fence says the GPU is done
//     with it (a tick later, as a rule), so no frame waits for the GPU.
//     light = how lit it is (the share of the picture that is lit, and how bright its brightest tenth is). life = how
//     much it changes from one beat to the same place in the next (the kick's flash cancels) and within a tenth of a
//     second, its contrast, and how much of a 4 x 3 grid has something in it. score = the lower of the two, smoothed
//     over about 3 s (0 dark or boring .. 1).
//     A low one is "too dark" when nothing on screen is bright (99th percentile luma under 0.45), else "boring".
//     Not scored: breakdowns and silence (the lab dims on purpose), 1.5 s after a lab preset loads, under the float
//     veil, the moment after a change.
//   - THE STAY (SmartTick, StayBars, SmartHolding): bars on the beat clock since the source, look or back last changed.
//     Under scoreDud (0.25): it goes at the next bar line once stayMinBars (2) old, at most twice in a row (the third
//     stays 8 bars, the pool or the music is thin, then goes if still low). Then up to 0.45: 4 bars; up to scoreGood
//     (0.65): a quarter of stayMaxBars (16); up to 0.8: half (32); over that: stayMaxBars (64, about 90 s at 170 BPM).
//     Inside its stay a drop or a paced step changes only light rows (palette, folds, posts, back colour, swap), and a
//     light step that costs more than 0.2 of the score is undone on the next bar. After its stay it leaves on the next
//     drop as before, or on bar 1 when no drop has come for 16 bars (looks with drop:all, auto-cycle by drops); never
//     past stayMaxBars: the best goes on the first bar 1 after its 64 bars, drop or not.
//   - THE PICKS (ScorePrior; scorePicks): every part and pair of parts on screen keeps a running mean of the scores
//     it was part of (mixer_scores.txt in the settings folder; mixer_scores_seed.txt next to mixer_groups.txt is read
//     too if it is there). A pick's weight is multiplied by what its worst known part or pair says: under scoreDud
//     0.03, else (mean / 0.5) squared, 0.2 to 2.5. A combination that scored scoreGood or more (or was held, loved or
//     brought back) may come back after noRepeatMinutes instead of never.
//   - HIS KEYS (ScoreMark): R within 20 s of an automatic change, and NEVER, count against what was on screen; hold,
//     LOVE and PREVIOUS count for it (each worth three sightings).
// BOG_SCORE_LOG=1 (tests): scored and logged once a second even with the switch off, changing nothing.

namespace {

const int SC_W = 64, SC_H = 36;  // the picture the score looks at
const int SC_RING = 34;          // pictures kept to compare with: 1.65 s, a beat down to 37 BPM
const int SC_LEVELS = 5;         // the read-back's sizes: 64 x 36, 128 x 72 ... 1024 x 576 (MixerLab.h: Smart::fbo)
const double SC_PERIOD = 0.05;   // a sample every 50 ms
const double SC_TAU = 3.0;       // the score's smoothing (seconds)
const double SC_MIN_T = 1.0;     // a verdict needs a second of scored picture, some of it with a beat to compare
// what counts as 0 and as 1 for each part of the score (set from the 10 Dec rig run on the drop playlist)
const double SC_LIT_LO = 0.08, SC_LIT_HI = 0.40;    // the share of pixels over 12% luma
const double SC_TOP_LO = 0.25, SC_TOP_HI = 0.70;    // the 90th percentile luma
const double SC_MOV_LO = 0.010, SC_MOV_HI = 0.060;  // mean change against one beat before
const double SC_FAST_LO = 0.008, SC_FAST_HI = 0.050; // mean change against 100 ms before
const double SC_CON_LO = 0.15, SC_CON_HI = 0.60;    // 95th minus 5th percentile luma
const double SC_PEAK_DARK = 0.45;                   // 99th percentile luma under this: nothing on screen is bright
const int SMART_LIGHT_ROWS[] = {MixerLab::kPalette, MixerLab::kGeom, MixerLab::kPost, MixerLab::kBackPal, MixerLab::kBackSwap};

double Unit(double v, double lo, double hi)
{
    return std::max(0.0, std::min(1.0, (v - lo) / (hi - lo)));
}

double LightOf(double lit, double top)
{
    return 0.5 * Unit(lit, SC_LIT_LO, SC_LIT_HI) + 0.5 * Unit(top, SC_TOP_LO, SC_TOP_HI);
}

double LifeOf(double mov, double fast, double con, double fill)
{
    return 0.6 * std::max(Unit(mov, SC_MOV_LO, SC_MOV_HI), 0.7 * Unit(fast, SC_FAST_LO, SC_FAST_HI)) + 0.2 * Unit(con, SC_CON_LO, SC_CON_HI) + 0.2 * fill;
}

const char* LowWhy(double light, double life, double peak)
{
    // what is wrong with a low score: nothing bright at all, something bright but little of it, or nothing moving
    return light < life ? (peak < SC_PEAK_DARK ? "too dark" : "boring: little on screen") : "boring: too still";
}

bool ScoreLogOnly()
{
    static const bool on = getenv("BOG_SCORE_LOG") != nullptr;
    return on;
}

} // namespace

bool MixerLab::SmartOn() const
{
    return !_sm.readOff && _config->getBool("scoreDrives", true);
}

void MixerLab::SmartReadOff(const std::string& why)
{
    // the picture cannot be read (or reads as black): no scores from it, no skips on it, off for the session
    if (_sm.readOff) return;
    _sm.readOff = true;
    _sm.readOffWhy = why;
    _sm.valid = false;
    _sm.recT = _sm.recScore = _sm.recLight = _sm.recLife = _sm.recDark = _sm.recBoring = 0; // the black stretch scores nothing
    _sm.segT = _sm.segLit = _sm.segTop = _sm.segCon = _sm.segFill = _sm.segMov = _sm.segMovT = _sm.segFast = _sm.segFastT = 0;
    poco_warning(_logger, "smart: off for this session: " + why + " (auto-cycle and the rhythm as with the switch off)");
    Toast("SMART", "off: " + why);
}

void MixerLab::SetSmart(bool on, const std::string& from)
{
    _config->setBool("scoreDrives", on);
    SaveSetting("scoreDrives", on ? "true" : "false");
    poco_information(_logger, std::string("smart auto-cycle: ") + (on ? "ON" : "off") + " (" + from + ")");
    Toast("SMART", on ? "on: stays on what looks good, leaves what is dark or boring" : "off: auto-cycle and the looks' rhythms as before");
}

void MixerLab::ScoreTick()
{
    // AfterRender, before the gate and the HUD: the window's back buffer holds the picture only (as CaptureThumb)
    if (!_on || !_ready || _sm.readOff || !(SmartOn() || ScoreLogOnly())) return;
    const double now = Now();
    if (now < _sm.nextAt) return;
    const auto t0 = std::chrono::steady_clock::now();
    const int a = _sm.pboNext, b = 1 - a;
    // the older read-back is taken out only once the GPU has finished it (its fence), so no frame ever waits for the
    // GPU here: not finished yet (the GPU is behind), and the sample waits for a later frame
    if (_sm.pboFull[b] && _sm.fence[b])
    {
        const GLenum st = glClientWaitSync(static_cast<GLsync>(_sm.fence[b]), 0, 0);
        if (st == GL_TIMEOUT_EXPIRED)
        {
            _sm.waits++;
            return;
        }
        glDeleteSync(static_cast<GLsync>(_sm.fence[b]));
        _sm.fence[b] = nullptr;
    }
    _sm.nextAt = std::max(_sm.nextAt + SC_PERIOD, now + SC_PERIOD * 0.5);
    GLint vp[4] = {0, 0, 0, 0};
    glGetIntegerv(GL_VIEWPORT, vp);
    const int W = vp[2], H = vp[3];
    if (W < SC_W || H < SC_H) return;
    GLint prevRead = 0, prevDraw = 0, prevRb = 0, prevPack = 0, packAlign = 4;
    glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING, &prevRead);
    glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING, &prevDraw);
    glGetIntegerv(GL_RENDERBUFFER_BINDING, &prevRb);
    glGetIntegerv(GL_PIXEL_PACK_BUFFER_BINDING, &prevPack);
    glGetIntegerv(GL_PACK_ALIGNMENT, &packAlign);
    const GLboolean scissor = glIsEnabled(GL_SCISSOR_TEST); // a blit is clipped by the scissor box
    if (scissor) glDisable(GL_SCISSOR_TEST);
    const GLsizeiptr bytes = static_cast<GLsizeiptr>(SC_W) * SC_H * 4;
    static_assert(sizeof(_sm.fbo) / sizeof(_sm.fbo[0]) == SC_LEVELS, "Smart::fbo holds one framebuffer per level");
    if (!_sm.fbo[0])
    {
        glGenFramebuffers(SC_LEVELS, _sm.fbo);
        glGenRenderbuffers(SC_LEVELS, _sm.rb);
        glGenBuffers(2, _sm.pbo);
        for (int k = 0; k < SC_LEVELS; k++)
        {
            glBindRenderbuffer(GL_RENDERBUFFER, _sm.rb[k]);
            glRenderbufferStorage(GL_RENDERBUFFER, GL_RGBA8, SC_W << k, SC_H << k);
            glBindFramebuffer(GL_FRAMEBUFFER, _sm.fbo[k]);
            glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, _sm.rb[k]);
            const GLenum st = glCheckFramebufferStatus(GL_FRAMEBUFFER);
            if (st != GL_FRAMEBUFFER_COMPLETE && !_sm.readOff)
            {
                char e[96];
                snprintf(e, sizeof(e), "its %dx%d framebuffer is not complete (status 0x%x)", SC_W << k, SC_H << k, static_cast<unsigned>(st));
                SmartReadOff(e);
            }
        }
        for (int k = 0; k < 2; k++)
        {
            glBindBuffer(GL_PIXEL_PACK_BUFFER, _sm.pbo[k]);
            glBufferData(GL_PIXEL_PACK_BUFFER, bytes, nullptr, GL_STREAM_READ);
        }
    }
    if (_sm.readOff)
    {
        glBindFramebuffer(GL_READ_FRAMEBUFFER, static_cast<GLuint>(prevRead));
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER, static_cast<GLuint>(prevDraw));
        glBindRenderbuffer(GL_RENDERBUFFER, static_cast<GLuint>(prevRb));
        glBindBuffer(GL_PIXEL_PACK_BUFFER, static_cast<GLuint>(prevPack));
        if (scissor) glEnable(GL_SCISSOR_TEST);
        return;
    }
    // the older picture out of its pixel buffer (finished: its fence said so above)
    static std::vector<unsigned char> px;
    bool got = false;
    if (_sm.pboFull[b])
    {
        glBindBuffer(GL_PIXEL_PACK_BUFFER, _sm.pbo[b]);
        if (const void* p = glMapBufferRange(GL_PIXEL_PACK_BUFFER, 0, bytes, GL_MAP_READ_BIT))
        {
            px.assign(static_cast<const unsigned char*>(p), static_cast<const unsigned char*>(p) + bytes);
            got = true;
            glUnmapBuffer(GL_PIXEL_PACK_BUFFER);
        }
        _sm.pboFull[b] = false;
    }
    // this frame, down to 64 x 36 as an average of the whole picture, the same at any window size: one blit to the
    // largest of 64 x 36 doubled up to 4 times (1024 x 576) that fits in the window, then halvings, each an exact 2 x 2
    // average (one straight blit from 1920 x 1080 would look at only 4 of each 900 pixels)
    int top = 0;
    while (top + 1 < SC_LEVELS && (SC_W << (top + 1)) <= W && (SC_H << (top + 1)) <= H) top++;
    glBindFramebuffer(GL_READ_FRAMEBUFFER, 0);
    glBindFramebuffer(GL_DRAW_FRAMEBUFFER, _sm.fbo[top]);
    glBlitFramebuffer(0, 0, W, H, 0, 0, SC_W << top, SC_H << top, GL_COLOR_BUFFER_BIT, GL_LINEAR);
    for (int k = top; k > 0; k--)
    {
        glBindFramebuffer(GL_READ_FRAMEBUFFER, _sm.fbo[k]);
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER, _sm.fbo[k - 1]);
        glBlitFramebuffer(0, 0, SC_W << k, SC_H << k, 0, 0, SC_W << (k - 1), SC_H << (k - 1), GL_COLOR_BUFFER_BIT, GL_LINEAR);
    }
    // ... into the other pixel buffer, taken out at a later tick
    glBindFramebuffer(GL_READ_FRAMEBUFFER, _sm.fbo[0]);
    glPixelStorei(GL_PACK_ALIGNMENT, 1);
    glBindBuffer(GL_PIXEL_PACK_BUFFER, _sm.pbo[a]);
    glReadPixels(0, 0, SC_W, SC_H, GL_RGBA, GL_UNSIGNED_BYTE, nullptr);
    _sm.fence[a] = glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0);
    glFlush(); // the fence goes to the GPU now (an offscreen window's swap may never flush it)
    _sm.pboFull[a] = true;
    _sm.pboAt[a] = now;
    _sm.pboSeg[a] = _sm.seg;
    // scored? (the picture is kept either way, for the next ones to be compared with)
    _sm.pboOk[a] = now - std::max(_labLoadedAt, _labDrawnAt) > 1.5 && VeilNow() < 0.3 && now - _sm.changedAt > 0.2 && !_mood.silent && Energy() >= 0;
    glPixelStorei(GL_PACK_ALIGNMENT, packAlign);
    glBindBuffer(GL_PIXEL_PACK_BUFFER, static_cast<GLuint>(prevPack));
    glBindFramebuffer(GL_READ_FRAMEBUFFER, static_cast<GLuint>(prevRead));
    glBindFramebuffer(GL_DRAW_FRAMEBUFFER, static_cast<GLuint>(prevDraw));
    glBindRenderbuffer(GL_RENDERBUFFER, static_cast<GLuint>(prevRb));
    if (scissor) glEnable(GL_SCISSOR_TEST);
    _sm.pboNext = b;
    if (got) ScoreSample(px.data(), _sm.pboAt[b], _sm.pboOk[b], _sm.pboSeg[b]);
    // what it costs this thread (BOG_SCORE_LOG's line once a second)
    const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
    _sm.tickMsSum += ms;
    _sm.tickMsMax = std::max(_sm.tickMsMax, ms);
    _sm.ticks++;
}

void MixerLab::ScoreSample(const unsigned char* px, double at, bool ok, int seg)
{
    const int n = SC_W * SC_H;
    std::vector<unsigned char> y(static_cast<size_t>(n));
    int hist[256] = {0}, cell[12] = {0};
    int lit = 0;
    for (int i = 0; i < n; i++)
    {
        const unsigned char* p = px + static_cast<size_t>(i) * 4;
        int v = (77 * p[0] + 141 * p[1] + 38 * p[2]) >> 8; // the lab's own luma weights (0.30, 0.55, 0.15)
        y[static_cast<size_t>(i)] = static_cast<unsigned char>(v);
        hist[v]++;
        if (v > 30)
        {
            lit++;
            cell[std::min(2, (i / SC_W) / 12) * 4 + std::min(3, (i % SC_W) / 16)]++;
        }
    }
    auto pct = [&](double q) {
        int want = static_cast<int>(q * n), acc = 0;
        for (int v = 0; v < 256; v++)
        {
            acc += hist[v];
            if (acc > want) return v / 255.0;
        }
        return 1.0;
    };
    // a read-back that is exactly black (every pixel 0) for 20 s in a row while the music plays is not a picture: a
    // driver that reads nothing back. Off for the session, before it fills the scores with zeros and skips all night
    if (SmartOn() && !_mood.silent && Energy() >= 0)
    {
        if (hist[0] != n) _sm.blackSince = -1;
        else if (_sm.blackSince < 0) _sm.blackSince = at;
        else if (at - _sm.blackSince >= 20.0)
        {
            SmartReadOff("the read-back was exactly black for 20 s while the music played");
            return;
        }
    }
    const double litS = lit / static_cast<double>(n), top = pct(0.90), con = pct(0.95) - pct(0.05), peak = pct(0.99);
    int cells = 0;
    for (int c : cell) cells += c > 29; // more than 15% of a cell's 192 pixels lit
    const double fill = cells / 12.0;
    // change, against the picture one beat before (the same place in the beat, so the kick's flash cancels) and the
    // one 100 ms before; never across a change of the combination (that is not the picture moving)
    const double beat = _tempo.bpm > 40.0 ? 60.0 / _tempo.bpm : 0.35;
    double mov = -1, fast = -1, movErr = 0.04, fastErr = 0.04;
    auto diff = [&](const std::vector<unsigned char>& o) {
        long sum = 0;
        for (int i = 0; i < n; i++) sum += std::abs(static_cast<int>(y[static_cast<size_t>(i)]) - static_cast<int>(o[static_cast<size_t>(i)]));
        return sum / (255.0 * n);
    };
    for (size_t k = _sm.ring.size(); k-- > 0;)
    {
        if (_sm.ringSeg[k] != seg) break;
        const double age = at - _sm.ringAt[k];
        if (std::fabs(age - 0.10) < fastErr) { fastErr = std::fabs(age - 0.10); fast = diff(_sm.ring[k]); }
        if (std::fabs(age - beat) < movErr) { movErr = std::fabs(age - beat); mov = diff(_sm.ring[k]); }
    }
    _sm.ring.push_back(std::move(y));
    _sm.ringAt.push_back(at);
    _sm.ringSeg.push_back(seg);
    if (_sm.ring.size() > static_cast<size_t>(SC_RING))
    {
        _sm.ring.erase(_sm.ring.begin());
        _sm.ringAt.erase(_sm.ringAt.begin());
        _sm.ringSeg.erase(_sm.ringSeg.begin());
    }
    if (!ok || seg != _sm.seg || !_sm.have) return;
    const double dt = std::max(0.01, std::min(0.25, at - _sm.lastSampleAt));
    _sm.lastSampleAt = at;
    // the smoothed parts: a plain mean over the first seconds of a new source, look or back, then about SC_TAU
    auto ease = [&](double& v, double x, double seen) { v += (x - v) * std::max(1.0 - std::exp(-dt / SC_TAU), dt / (seen + dt)); };
    ease(_sm.lit, litS, _sm.scoredT);
    ease(_sm.top, top, _sm.scoredT);
    ease(_sm.con, con, _sm.scoredT);
    ease(_sm.fill, fill, _sm.scoredT);
    ease(_sm.peak, peak, _sm.scoredT);
    if (mov >= 0) { ease(_sm.mov, mov, _sm.movT); _sm.movT += dt; }
    if (fast >= 0) { ease(_sm.fast, fast, _sm.fastT); _sm.fastT += dt; }
    _sm.scoredT += dt;
    _sm.light = LightOf(_sm.lit, _sm.top);
    _sm.life = LifeOf(_sm.mov, _sm.fast, _sm.con, _sm.fill);
    _sm.score = std::min(_sm.light, _sm.life);
    _sm.valid = _sm.scoredT >= SC_MIN_T && _sm.movT >= 0.3;
    if (_sm.valid)
    {
        const double dud = _config->getDouble("scoreDud", 0.25);
        _sm.recT += dt;
        _sm.recScore += _sm.score * dt;
        _sm.recLight += _sm.light * dt;
        _sm.recLife += _sm.life * dt;
        if (_sm.light < dud && _sm.peak < SC_PEAK_DARK) _sm.recDark += dt; // too dark; else little on screen, or still
        else if (_sm.light < dud || _sm.life < dud) _sm.recBoring += dt;
    }
    // the segment (since any row last changed), from its own samples only: for the parts' scores and the undo
    _sm.segT += dt;
    _sm.segLit += litS * dt;
    _sm.segTop += top * dt;
    _sm.segCon += con * dt;
    _sm.segFill += fill * dt;
    if (mov >= 0) { _sm.segMov += mov * dt; _sm.segMovT += dt; }
    if (fast >= 0) { _sm.segFast += fast * dt; _sm.segFastT += dt; }
}

double MixerLab::SmartSegScore() const
{
    // the segment's own score (-1: too little of it scored)
    if (_sm.segT < 0.8 || _sm.segMovT < 0.3) return -1.0;
    const double light = LightOf(_sm.segLit / _sm.segT, _sm.segTop / _sm.segT);
    const double life = LifeOf(_sm.segMov / _sm.segMovT, _sm.segFastT > 0 ? _sm.segFast / _sm.segFastT : 0.0, _sm.segCon / _sm.segT, _sm.segFill / _sm.segT);
    return std::min(light, life);
}

int MixerLab::StayBars(double score) const
{
    const int maxB = std::max(4, std::min(512, static_cast<int>(std::lround(_config->getDouble("stayMaxBars", 64)))));
    const int minB = std::max(1, std::min(maxB, static_cast<int>(std::lround(_config->getDouble("stayMinBars", 2)))));
    const double dud = _config->getDouble("scoreDud", 0.25), good = _config->getDouble("scoreGood", 0.65);
    if (score < dud) return minB;
    if (score < dud + 0.2) return std::max(minB, 4);
    if (score < good) return std::max(4, maxB / 4);
    if (score < good + 0.15) return std::max(4, maxB / 2);
    return maxB;
}

bool MixerLab::SmartHolding() const
{
    // what is on screen is still inside its stay: its source, look and back wait (false with the switch off)
    return SmartOn() && _sm.have && _barStarts - _sm.startBars < _sm.stayBars;
}

bool MixerLab::SmartLightRows(bool* light, const bool* within) const
{
    // the rows a change may touch inside a stay (and only those of `within` that are, when it names any)
    bool any = false, anyWithin = false;
    for (int s = 0; s < kSlots && within; s++) anyWithin = anyWithin || within[s];
    for (int s = 0; s < kSlots; s++) light[s] = false;
    for (int s : SMART_LIGHT_ROWS)
    {
        light[s] = !anyWithin || within[s];
        any = any || light[s];
    }
    return any;
}

bool MixerLab::SmartStep(int look, int rows, const bool* movers, const std::string& why)
{
    // a rhythm step inside a stay: it is remembered, and undone on the next bar if the score falls by more than 0.2
    const Combo before = _c;
    const double was = _sm.score;
    const bool valid = _sm.valid;
    if (!RhythmStep(look, rows, movers, false, why)) return false;
    _sm.undoHave = valid;
    _sm.undoBefore = before;
    _sm.undoAfter = _c;
    _sm.undoScore = was;
    return true;
}

std::string MixerLab::SmartComboText(const Combo& c) const
{
    auto nm = [&](int s) { return c.sel[s] >= 0 && c.sel[s] < static_cast<int>(_parts[s].size()) ? _parts[s][c.sel[s]].name : std::string("?"); };
    std::string t = nm(kSource) + " / " + nm(kMotion) + " / " + nm(kLook) + " / " + nm(kPalette);
    if (c.sel[kBack] > 0) t += " over " + nm(kBack) + " (" + nm(kBackStyle) + ", " + nm(kBackPal) + ")";
    for (int s : {kGeom, kPost})
    {
        std::vector<std::string> v;
        for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
            if (c.on[s] >> i & 1ull) v.push_back(_parts[s][i].name);
        if (!v.empty()) t += std::string(s == kGeom ? " folds " : " posts ") + Join(v, ",");
    }
    return t;
}

std::string MixerLab::SmartText() const
{
    if (_sm.readOff) return "off for this session: " + _sm.readOffWhy;
    if (!SmartOn()) return "off";
    if (!_sm.have || !_sm.valid) return "scoring";
    const double dud = _config->getDouble("scoreDud", 0.25), good = _config->getDouble("scoreGood", 0.65);
    const long left = _sm.stayBars - (_barStarts - _sm.startBars);
    char b[96];
    snprintf(b, sizeof(b), "%.2f %s", _sm.score,
             _sm.score < dud ? (_sm.light < _sm.life && _sm.peak < SC_PEAK_DARK ? "dark" : "boring") : _sm.score < dud + 0.2 ? "poor" : _sm.score < good ? "fine" : "good");
    std::string s = b;
    if (left > 0) s += ", stays " + std::to_string(left) + (left == 1 ? " more bar" : " more bars");
    return s;
}

std::vector<std::string> MixerLab::ScoreKeys(const Combo& c) const
{
    auto nm = [&](int s) { return c.sel[s] >= 0 && c.sel[s] < static_cast<int>(_parts[s].size()) ? _parts[s][c.sel[s]].name : std::string(); };
    const std::string src = nm(kSource), look = nm(kLook), pal = nm(kPalette), back = c.sel[kBack] > 0 ? nm(kBack) : std::string();
    std::vector<std::string> k;
    if (src.empty()) return k;
    k.push_back("s:" + src);
    k.push_back("s+l:" + src + "|" + look);
    k.push_back("s+p:" + src + "|" + pal);
    k.push_back("l+p:" + look + "|" + pal);
    if (!back.empty())
    {
        k.push_back("b:" + back);
        k.push_back("b+y:" + back + "|" + nm(kBackStyle));
        k.push_back("b+c:" + back + "|" + nm(kBackPal));
    }
    return k;
}

void MixerLab::ScoreAdd(const Combo& c, double value, double weight)
{
    for (auto& key : ScoreKeys(c))
    {
        ScoreStat& st = _sm.stats[key];
        st.sum += value * weight;
        st.n += weight;
        if (st.n > 20.0) // old sightings fade
        {
            st.sum *= 20.0 / st.n;
            st.n = 20.0;
        }
    }
    _sm.dirty = true;
}

void MixerLab::ScoreMark(double value, double weight, const std::string& why)
{
    // his keys: what is on screen counts as bad (a quick R, NEVER) or good (hold, LOVE, PREVIOUS)
    if (!SmartOn() || !_on || !_ready || _parts[kSource].empty()) return;
    if (!_sm.loaded) LoadScores();
    ScoreAdd(_c, value, weight);
    if (value >= 0.5) _sm.goodCombos[ComboKey(_c)] = Now();
    poco_information(_logger, Poco::format("smart: %s: %s counts as %s", why, SmartComboText(_c), std::string(value >= 0.5 ? "good" : "bad")));
}

double MixerLab::ScorePrior(const Combo& c) const
{
    // a pick's weight from what its parts and pairs scored before: the worst one known (a whole sighting or more) rules
    double worst = -1;
    for (auto& key : ScoreKeys(c))
    {
        double n = 0, sum = 0;
        for (auto* m : {&_sm.stats, &_sm.seed})
        {
            auto i = m->find(key);
            if (i != m->end()) { n += i->second.n; sum += i->second.sum; }
        }
        if (n < 1.0) continue;
        const double mean = (sum + 2.0 * 0.5) / (n + 2.0); // towards the middle until it has been seen a few times
        if (worst < 0 || mean < worst) worst = mean;
    }
    if (worst < 0) return 1.0;
    if (worst < _config->getDouble("scoreDud", 0.25)) return 0.03;
    return std::max(0.2, std::min(2.5, (worst / 0.5) * (worst / 0.5)));
}

double MixerLab::SmartSeenFactor(const std::string& comboKey, double cooldown) const
{
    // a combination already shown tonight: all but never again (0.002), unless it scored well or he kept it: then it
    // may come back once it has rested, like a source
    if (SmartOn() && _config->getBool("scorePicks", true))
    {
        auto i = _sm.goodCombos.find(comboKey);
        if (i != _sm.goodCombos.end())
        {
            const double a = std::min(1.0, std::max(0.0, Now() - i->second) / cooldown);
            return std::max(0.002, a * a);
        }
    }
    return 0.002;
}

void MixerLab::LoadScores()
{
    _sm.loaded = true;
    if (const char* f = getenv("BOG_SCORES_FILE")) _sm.file = f;
    else _sm.file = BogCouture::SupportDir() + "mixer_scores.txt";
    auto read = [&](const std::string& file, std::map<std::string, ScoreStat>& into) {
        std::istringstream in(ReadFile(file));
        std::string line;
        while (std::getline(in, line))
        {
            std::string body = Trim(line.substr(0, line.find('#')));
            if (body.empty()) continue;
            std::istringstream f(body);
            std::string key;
            double n = 0, mean = 0;
            if (!(f >> key >> n >> mean) || n <= 0) continue;
            n = std::min(20.0, n);
            into[key].n += n;
            into[key].sum += n * std::max(0.0, std::min(1.0, mean));
        }
    };
    read(_sm.file, _sm.stats);
    read(_groupsFile.substr(0, _groupsFile.find_last_of('/')) + "/mixer_scores_seed.txt", _sm.seed);
    poco_information(_logger, Poco::format("smart: %z part and pair scores from %s, %z seeded", _sm.stats.size(), _sm.file, _sm.seed.size()));
}

void MixerLab::SaveScores()
{
    if (!_sm.loaded || !_sm.dirty || _sm.file.empty()) return;
    _sm.dirty = false;
    _sm.savedAt = Now();
    std::ostringstream o;
    o << "# VJ smart auto-cycle: how each part and pair of parts has scored on screen (0 dark or boring .. 1), kept by the app.\n"
         "# key  sightings  mean      s: source  b: back  s+l: source|look  s+p: source|palette  l+p: look|palette\n"
         "# b+y: back|style  b+c: back|colour. Delete a line, or the file, to forget.\n";
    char b[64];
    for (auto& kv : _sm.stats)
    {
        if (kv.second.n <= 0) continue;
        snprintf(b, sizeof(b), " %.2f %.3f\n", kv.second.n, kv.second.sum / kv.second.n);
        o << kv.first << b;
    }
    const std::string tmp = _sm.file + ".tmp";
    std::ofstream f(tmp);
    f << o.str();
    f.close(); // the flush can fail too: close, then check, then rename (never a short file over the good one)
    if (f.fail())
    {
        std::remove(tmp.c_str());
        return;
    }
    rename(tmp.c_str(), _sm.file.c_str());
}

void MixerLab::SmartSegmentEnd(bool skipped)
{
    // the combination that was on screen has changed (any row): its score goes to its parts and pairs
    const double sc = SmartSegScore();
    if (sc >= 0 && SmartOn())
    {
        ScoreAdd(_sm.combo, sc, skipped ? 1.0 : std::min(1.0, _sm.segT / 6.0));
        const std::string key = ComboKey(_sm.combo);
        if (sc >= _config->getDouble("scoreGood", 0.65)) _sm.goodCombos[key] = Now();
        else if (sc < _config->getDouble("scoreDud", 0.25)) _sm.goodCombos.erase(key);
    }
    _sm.segT = _sm.segLit = _sm.segTop = _sm.segCon = _sm.segFill = _sm.segMov = _sm.segMovT = _sm.segFast = _sm.segFastT = 0;
}

void MixerLab::SmartClose(const std::string& why)
{
    // the source, look or back has changed: the log line of what was on screen
    const double secs = Now() - _sm.startAt;
    const long bars = _barStarts - _sm.startBars;
    const double unixNow = std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count();
    char b[512];
    if (_sm.recT > 0.5)
        snprintf(b, sizeof(b), "smart: score %.2f (light %.2f, life %.2f; dark %.0f%%, boring %.0f%%) on %.1f s, %ld bars, scored %.1f s; left: %s", _sm.recScore / _sm.recT,
                 _sm.recLight / _sm.recT, _sm.recLife / _sm.recT, 100.0 * _sm.recDark / _sm.recT, 100.0 * _sm.recBoring / _sm.recT, secs, bars, _sm.recT, why.c_str());
    else snprintf(b, sizeof(b), "smart: not scored (on %.1f s, %ld bars); left: %s", secs, bars, why.c_str());
    char u[96];
    snprintf(u, sizeof(u), " | unix %.3f to %.3f", unixNow - secs, unixNow);
    poco_information(_logger, std::string(b) + " | " + SmartComboText(_sm.combo) + " | look " + (_fromGroup.empty() ? std::string("-") : _fromGroup) + u);
    if (why.rfind("skip", 0) != 0) _sm.skipRun = 0;
}

void MixerLab::SmartOpen(bool core)
{
    const double now = Now();
    _sm.combo = _c;
    _sm.have = true;
    _sm.seg++;
    _sm.changedAt = now;
    if (!core) return;
    _sm.startAt = now;
    _sm.startBars = _barStarts;
    _sm.scoredT = _sm.movT = _sm.fastT = 0;
    _sm.valid = false;
    _sm.recT = _sm.recScore = _sm.recLight = _sm.recLife = _sm.recDark = _sm.recBoring = 0;
    _sm.noSkip = false;
    _sm.undoHave = false;
    _sm.stayBars = 4;
}

void MixerLab::SmartMove(int look, const std::string& why, bool skipped)
{
    // a new pick from the look (the editor's preview: every row of its pool), by smart auto-cycle itself
    char b[64];
    snprintf(b, sizeof(b), " (score %.2f: light %.2f, life %.2f)", _sm.score, _sm.light, _sm.life);
    poco_information(_logger, "smart: " + why + b);
    SmartSegmentEnd(skipped); // its parts hear of it before the next pick is weighed
    if (look == -2)
    {
        bool every[kSlots]{};
        RhythmStep(look, 99, every, false, "smart: " + why);
    }
    else
    {
        _sm.picking = true;
        Pick(true);
        _sm.picking = false;
    }
    _sm.why = why;
    _sm.movedAt = Now();
    _lastRhythmChange = Now();
    _lastAuto = Now();
    _autoDropCount = 0;
    // its own move always starts a new record, even when the look pins the source, look and back (only free rows
    // changed): else the record's bars never restart and the two-skips guard never holds
    SmartClose(why);
    _sm.have = false;
    _sm.autoAt = Now();
}

void MixerLab::SmartTick(bool plMoved)
{
    // BeforeRender, before the walk and the rhythm: the record of what is on screen, then what the score asks for
    const bool on = SmartOn();
    if (!on && !ScoreLogOnly())
    {
        if (_sm.have)
        {
            _sm.have = false;
            _sm.undoHave = false;
            _sm.skipRun = 0;
            _sm.why.clear();
            SaveScores();
        }
        return;
    }
    const double now = Now();
    if (!_sm.loaded) LoadScores();
    // the lab was off on the last frame: what was on screen then is forgotten (counted in frames, not seconds: a
    // shader compile can hold one frame for two seconds, and that must not start a new stay)
    if (_sm.have && _sm.frame - _sm.tickFrame > 1) _sm.have = false;
    if (!_sm.have) SmartOpen(true);
    else if (!(_c == _sm.combo))
    {
        const bool core = _c.sel[kSource] != _sm.combo.sel[kSource] || _c.sel[kLook] != _sm.combo.sel[kLook] || _c.sel[kBack] != _sm.combo.sel[kBack];
        if (core && !_sm.why.empty()) _sm.autoAt = now;
        SmartSegmentEnd(false);
        if (core) SmartClose(_sm.why.empty() ? "by hand (or a set, playlist, chapter or walk change)" : _sm.why);
        SmartOpen(core);
    }
    _sm.why.clear();
    _sm.tickFrame = _sm.frame;
    const long bars = _barStarts - _sm.startBars;
    int stay = _sm.valid ? StayBars(_sm.score) : 4; // not scored yet: no drop takes it before 4 bars
    if (_sm.noSkip) stay = std::max(stay, 8);
    _sm.stayBars = stay;
    if (_sm.dirty && now - _sm.savedAt > 60.0) SaveScores();
    if (ScoreLogOnly() && now - _sm.logAt >= 1.0)
    {
        _sm.logAt = now;
        const double unixNow = std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count();
        char b[512];
        snprintf(b, sizeof(b), "smart now: unix %.3f score %.3f light %.3f life %.3f lit %.3f top %.3f con %.3f fill %.2f mov %.4f fast %.4f peak %.3f valid %d scored %.1f bars %ld stay %d on %d"
                 " | read-backs %d, %.3f ms each, %.3f ms at most, %d waits for the GPU",
                 unixNow, _sm.score, _sm.light, _sm.life, _sm.lit, _sm.top, _sm.con, _sm.fill, _sm.mov, _sm.fast, _sm.peak, _sm.valid ? 1 : 0, _sm.scoredT, bars, stay, on ? 1 : 0,
                 _sm.ticks, _sm.ticks ? _sm.tickMsSum / _sm.ticks : 0.0, _sm.tickMsMax, _sm.waits);
        poco_information(_logger, std::string(b));
        _sm.ticks = _sm.waits = 0;
        _sm.tickMsSum = _sm.tickMsMax = 0;
    }
    if (!on) return;
    int look = -1;
    const Rhythm* r = RhythmInForce(look);
    // only where something already moves the picture by itself (a look's rhythm with a pace or a drop accent,
    // auto-cycle), and nothing holds it
    if (r ? (r->pace <= 0 && r->drop.empty()) : !_autoCycle) return;
    if (_frozen || _calm || plMoved || _veilPend || (_led.open && _led.pin)) return;
    if (_sm.undoHave)
    {
        if (!(_c == _sm.undoAfter)) _sm.undoHave = false;
        else if (_tempo.barStart)
        {
            const double after = SmartSegScore();
            if (after >= 0)
            {
                _sm.undoHave = false;
                if (after < _sm.undoScore - 0.2 && LabFor(_sm.undoBefore) >= 0 && !Banned(_sm.undoBefore))
                {
                    poco_information(_logger, Poco::format("smart: the last step cost too much (score %.2f -> %.2f): undone, back to %s", _sm.undoScore, after, SmartComboText(_sm.undoBefore)));
                    SmartSegmentEnd(false);
                    _c = _sm.undoBefore;
                    for (int s = 0; s < kSlots; s++) _scrollTo[s] = true;
                    Push();
                    _lastRhythmChange = now;
                    _sm.why = "undo";
                    return;
                }
            }
        }
    }
    const bool quiet = Energy() < 0 || _mood.silent; // a breakdown: dim on purpose, nothing is skipped
    if (!_sm.valid || quiet) return;
    const double dud = _config->getDouble("scoreDud", 0.25);
    const int minB = std::max(1, static_cast<int>(std::lround(_config->getDouble("stayMinBars", 2))));
    if (_sm.score < dud && bars >= minB && now - _sm.startAt >= 3.0 && _tempo.barStart)
    {
        if (_sm.noSkip)
        {
            // the third low one in a row has had its 8 bars: still low, it goes (and the skips count from 0 again)
            if (bars >= 8)
            {
                SmartMove(look, "moved on: a low one's 8 bars are up", false);
                return;
            }
        }
        else if (_sm.skipRun >= 2)
        {
            _sm.noSkip = true;
            poco_information(_logger, Poco::format("smart: a third low one in a row (score %.2f): it stays 8 bars (the pool or the music is thin)", _sm.score));
        }
        else
        {
            _sm.skipRun++;
            SmartMove(look, std::string("skip: ") + LowWhy(_sm.light, _sm.life, _sm.peak), true);
            return;
        }
    }
    // after its stay the next drop takes it, as before; with no drop in the 16 bars after it, it goes on bar 1 (never
    // past stayMaxBars: the best one goes on the first bar 1 after its 64, about 90 s, drop or not)
    const bool dropAll = r ? r->drop == "all" : _autoDrops > 0;
    if (!dropAll || bars < stay) return;
    const int maxB = std::max(4, static_cast<int>(std::lround(_config->getDouble("stayMaxBars", 64))));
    const long by = std::max<long>(stay, std::min<long>(stay + 16, maxB));
    if (bars >= by && (_tempo.phraseStart || (bars >= by + 16 && _tempo.barStart)))
        SmartMove(look, bars >= maxB ? "moved on: its full stay is up" : "moved on: no drop in the 16 bars after its stay", false);
}

// ---- the look editor and browser, drawn (Shift+H): a window over the lower part of the screen, the picture above it

namespace {
void UiRect(std::map<std::string, std::array<float, 4>>* rects, const std::string& name)
{
    if (!rects) return;
    ImVec2 a = ImGui::GetItemRectMin(), b = ImGui::GetItemRectMax();
    (*rects)[name] = {a.x, a.y, b.x, b.y};
}
} // namespace

void MixerLab::DrawEdColumn(int slot, float width, float height, float rowH, int col)
{
    auto& L = _led;
    float fs = ImGui::GetFontSize();
    ImGuiIO& io = ImGui::GetIO();
    auto* rects = _uiDump ? &_uiRects : nullptr;
    std::vector<int> slots{slot};
    if (slot == kBackStyle) slots = {kBackStyle, kBackSwap, kBackPal};
    // the title, how many are ticked, and all / none / invert
    int ticked = 0;
    for (char t : L.cur.tick[slot]) ticked += t ? 1 : 0;
    bool kcol = L.focus == 0 && L.col == col;
    ImGui::TextColored(kcol ? ACCENT : Alpha(ACCENT, 0.85f), "%s", SLOT_TITLE[slot]);
    if (kcol)
    {
        ImVec2 a = ImGui::GetItemRectMin(), b = ImGui::GetItemRectMax();
        ImGui::GetWindowDrawList()->AddLine(ImVec2(a.x, b.y + 1), ImVec2(b.x, b.y + 1), ImGui::GetColorU32(ACCENT), std::max(1.0f, fs * 0.08f));
    }
    ImGui::SameLine();
    std::string status = !L.cur.given[slot] ? (IsPick(slot) ? std::string("any") : std::string("open"))
                         : ticked == 0      ? std::string("none")
                                            : std::to_string(ticked) + "/" + std::to_string(_parts[slot].size());
    ImGui::TextColored(DIM, "%s", status.c_str());
    if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
        ImGui::SetTooltip(IsPick(slot) ? "ticked: one of these is picked. None ticked: any (left to the set)"
                                       : "ticked: may be on.  ALWAYS (Shift-click, Option-click or right click): always on.\nNone ticked: none of them");
    auto small = [&](const char* text, const char* tip, const std::string& id) {
        ImGui::PushFont(nullptr, fs * 0.82f);
        ImGui::PushStyleVar(ImGuiStyleVar_FramePadding, ImVec2(fs * 0.18f, 0.0f));
        bool hit = ImGui::SmallButton(text);
        ImGui::PopStyleVar();
        ImGui::PopFont();
        UiRect(rects, id);
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("%s", tip);
        return hit;
    };
    ImGui::PushID(slot);
    if (small("all", "tick every part of this row (A)", "ed.all." + std::string(SLOT_GROUPKEY[slot]))) EdColumn(slot, 0);
    ImGui::SameLine(0, fs * 0.2f);
    if (small("none", "untick them all (N)", "ed.none." + std::string(SLOT_GROUPKEY[slot]))) EdColumn(slot, 1);
    ImGui::SameLine(0, fs * 0.2f);
    if (small("inv", "invert: ticked off, unticked on (I)", "ed.inv." + std::string(SLOT_GROUPKEY[slot]))) EdColumn(slot, 2);
    ImGui::PopID();

    ImGui::BeginChild((std::string("edcol") + SLOT_JSON[slot]).c_str(), ImVec2(width, std::max(rowH * 2, height)),
                      ImGuiChildFlags_None, ImGuiWindowFlags_NoNav);
    auto* dl = ImGui::GetWindowDrawList();
    int rowIndex = 0;
    for (int s : slots)
    {
        if (s != slot)
        {
            int tk = 0;
            for (char t : L.cur.tick[s]) tk += t ? 1 : 0;
            ImGui::Dummy(ImVec2(1, fs * 0.2f));
            ImGui::TextColored(Alpha(ACCENT, 0.85f), "%s", SLOT_TITLE[s]);
            ImGui::SameLine();
            ImGui::TextColored(DIM, "%s", !L.cur.given[s] ? "any" : (std::to_string(tk) + "/" + std::to_string(_parts[s].size())).c_str());
            ImGui::SameLine();
            ImGui::PushID(s);
            if (small("all", "tick every one", "ed.all." + std::string(SLOT_GROUPKEY[s]))) EdColumn(s, 0);
            ImGui::SameLine(0, fs * 0.2f);
            if (small("none", "untick them all", "ed.none." + std::string(SLOT_GROUPKEY[s]))) EdColumn(s, 1);
            ImGui::PopID();
        }
        for (size_t i = 0; i < _parts[s].size(); i++, rowIndex++)
        {
            int t = i < L.cur.tick[s].size() ? L.cur.tick[s][i] : 0;
            bool onScreen = IsPick(s) ? _c.sel[s] == static_cast<int>(i) : (i < 48 && (_c.on[s] >> i & 1ull));
            ImGui::PushID(s * 1000 + static_cast<int>(i));
            ImGui::PushStyleColor(ImGuiCol_Header, Alpha(t == 2 ? TEAL : ACCENT, 0.18f));
            ImGui::PushStyleColor(ImGuiCol_HeaderHovered, ImVec4(1, 1, 1, 0.12f));
            ImGui::PushStyleColor(ImGuiCol_HeaderActive, Alpha(ACCENT, 0.3f));
            bool clicked = ImGui::Selectable("##part", t != 0, ImGuiSelectableFlags_None, ImVec2(width - fs * 0.9f, rowH - fs * 0.1f));
            ImGui::PopStyleColor(3);
            UiRect(rects, "ed.tick." + std::string(SLOT_GROUPKEY[s]) + "." + _parts[s][i].name);
            bool right = ImGui::IsItemClicked(ImGuiMouseButton_Right);
            if (clicked) EdTick(s, static_cast<int>(i), (io.KeyShift || io.KeyAlt || io.KeySuper) ? 1 : 0);
            else if (right) EdTick(s, static_cast<int>(i), 1);
            if (clicked || right)
            {
                L.focus = 0;
                L.col = col;
                L.row = rowIndex;
            }
            ImVec2 a = ImGui::GetItemRectMin(), b = ImGui::GetItemRectMax();
            float bs = fs * 0.78f, bx = a.x + fs * 0.25f, by = a.y + (b.y - a.y - bs) * 0.5f;
            // the box: empty; ticked (yellow, a tick); ALWAYS (teal, a plus, and the word)
            if (t == 0) dl->AddRect(ImVec2(bx, by), ImVec2(bx + bs, by + bs), ImGui::GetColorU32(Alpha(INK, 0.55f)), fs * 0.12f, 0, std::max(1.0f, fs * 0.07f));
            else
            {
                dl->AddRectFilled(ImVec2(bx, by), ImVec2(bx + bs, by + bs), ImGui::GetColorU32(t == 2 ? TEAL : ACCENT), fs * 0.12f);
                float th = std::max(1.5f, fs * 0.11f);
                if (t == 1)
                {
                    dl->AddLine(ImVec2(bx + bs * 0.2f, by + bs * 0.52f), ImVec2(bx + bs * 0.42f, by + bs * 0.74f), ImGui::GetColorU32(DARK), th);
                    dl->AddLine(ImVec2(bx + bs * 0.42f, by + bs * 0.74f), ImVec2(bx + bs * 0.8f, by + bs * 0.26f), ImGui::GetColorU32(DARK), th);
                }
                else
                {
                    dl->AddLine(ImVec2(bx + bs * 0.5f, by + bs * 0.18f), ImVec2(bx + bs * 0.5f, by + bs * 0.82f), ImGui::GetColorU32(DARK), th);
                    dl->AddLine(ImVec2(bx + bs * 0.18f, by + bs * 0.5f), ImVec2(bx + bs * 0.82f, by + bs * 0.5f), ImGui::GetColorU32(DARK), th);
                }
            }
            float tx = bx + bs + fs * 0.4f, rx = b.x - fs * 0.85f;
            if (s == kPalette)
            {
                DrawSwatch(static_cast<int>(i), tx, a.y + (b.y - a.y) * 0.22f, fs * 1.5f, (b.y - a.y) * 0.56f);
                tx += fs * 1.9f;
            }
            if (t == 2 && rx - tx > fs * 9.5f) // the word too, where there is room
            {
                const char* w = "always";
                float tw = ImGui::CalcTextSize(w).x * 0.75f;
                dl->AddText(ImGui::GetFont(), fs * 0.75f, ImVec2(rx - tw, a.y + (b.y - a.y - fs * 0.75f) * 0.5f), ImGui::GetColorU32(TEAL), w);
                rx -= tw + fs * 0.3f;
            }
            dl->PushClipRect(ImVec2(tx, a.y), ImVec2(rx, b.y), true);
            dl->AddText(ImVec2(tx, a.y + (b.y - a.y - fs) * 0.5f), ImGui::GetColorU32(t == 2 ? TEAL : t == 1 ? INK : Alpha(INK, 0.6f)), _parts[s][i].label.c_str());
            dl->PopClipRect();
            if (onScreen) // on screen now (the live preview)
                dl->AddCircleFilled(ImVec2(b.x - fs * 0.45f, (a.y + b.y) * 0.5f), fs * 0.2f, ImGui::GetColorU32(ACCENT));
            if (L.focus == 0 && L.col == col && L.row == rowIndex)
            {
                dl->AddRect(a, b, ImGui::GetColorU32(ACCENT), fs * 0.15f, 0, std::max(1.0f, fs * 0.08f));
                if (L.scrollCursor)
                {
                    ImGui::SetScrollHereY(0.5f);
                    L.scrollCursor = false;
                }
            }
            if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayNormal)) PartTooltip(s, static_cast<int>(i));
            ImGui::PopID();
        }
    }
    ImGui::EndChild();
}

void MixerLab::DrawBrowser(float width, float height, float rowH)
{
    auto& L = _led;
    float fs = ImGui::GetFontSize();
    auto* rects = _uiDump ? &_uiRects : nullptr;
    ImGui::BeginChild("lookbrowser", ImVec2(width, height), ImGuiChildFlags_None, ImGuiWindowFlags_NoNav | ImGuiWindowFlags_NoScrollbar);
    ImGui::TextColored(L.focus == 1 ? ACCENT : Alpha(ACCENT, 0.85f), "LOOKS");
    if (L.focus == 1)
    {
        ImVec2 a = ImGui::GetItemRectMin(), b = ImGui::GetItemRectMax();
        ImGui::GetWindowDrawList()->AddLine(ImVec2(a.x, b.y + 1), ImVec2(b.x, b.y + 1), ImGui::GetColorU32(ACCENT), std::max(1.0f, fs * 0.08f));
    }
    std::vector<std::string> list = FilteredLooks();
    ImGui::SameLine();
    ImGui::TextColored(DIM, "%zu%s", list.size(), Trim(L.filter).empty() ? "" : (" of " + std::to_string(_groups.size())).c_str());
    ImGui::SameLine();
    if (L.focusFilter)
    {
        ImGui::SetKeyboardFocusHere();
        L.focusFilter = false;
    }
    ImGui::SetNextItemWidth(std::max(fs * 6, ImGui::GetContentRegionAvail().x));
    if (ImGui::InputTextWithHint("##lookfilter", "filter: a name or a part (gilt, heels)", L.filter, sizeof(L.filter))) L.scrollToSel = true;
    UiRect(rects, "br.filter");

    float actionsH = rowH * 5.2f + fs * 0.6f;
    float listH = std::max(rowH * 4, height - ImGui::GetCursorPosY() - actionsH);
    float th = rowH * 1.9f, tw = th * 1.6f;
    ImGui::BeginChild("looklist", ImVec2(width, listH), ImGuiChildFlags_None, ImGuiWindowFlags_NoNav);
    ImGui::PushStyleVar(ImGuiStyleVar_ItemSpacing, ImVec2(fs * 0.3f, 0.0f));
    auto* dl = ImGui::GetWindowDrawList();
    int inForce = LookInForce();
    int selAt = -1;
    for (size_t i = 0; i < list.size(); i++)
        if (list[i] == L.sel) selAt = static_cast<int>(i);
    if (L.scrollToSel && selAt >= 0)
    {
        ImGui::SetScrollY(std::max(0.0f, selAt * (th + fs * 0.25f) - listH * 0.4f));
        L.scrollToSel = false;
    }
    ImGuiListClipper clip;
    clip.Begin(static_cast<int>(list.size()), th + fs * 0.25f);
    while (clip.Step())
    {
        for (int r = clip.DisplayStart; r < clip.DisplayEnd; r++)
        {
            const std::string& name = list[r];
            int g = GroupIndex(name);
            if (g < 0) continue;
            const Group& gr = _groups[g];
            ImGui::PushID(name.c_str());
            bool sel = name == L.sel;
            ImVec2 at = ImGui::GetCursorScreenPos();
            ImGui::SetNextItemAllowOverlap();
            ImGui::PushStyleColor(ImGuiCol_Header, Alpha(TEAL, 0.32f));
            ImGui::PushStyleColor(ImGuiCol_HeaderHovered, ImVec4(1, 1, 1, 0.10f));
            ImGui::PushStyleColor(ImGuiCol_HeaderActive, Alpha(TEAL, 0.45f));
            bool clicked = ImGui::Selectable("##row", sel, ImGuiSelectableFlags_AllowDoubleClick, ImVec2(width - fs * 1.2f, th));
            ImGui::PopStyleColor(3);
            ImVec2 after = ImGui::GetCursorScreenPos();
            UiRect(rects, "br.row." + name);
            bool dbl = clicked && ImGui::IsMouseDoubleClicked(ImGuiMouseButton_Left);
            if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayNormal))
            {
                ImGui::BeginTooltip();
                ImGui::PushTextWrapPos(fs * 34);
                ImGui::TextColored(ACCENT, "%s", gr.name.c_str());
                ImGui::TextUnformatted(gr.text.c_str());
                ImGui::TextColored(DIM, "click: show it in the editor (and preview it).  double click: play it");
                ImGui::PopTextWrapPos();
                ImGui::EndTooltip();
            }
            if (clicked && !dbl)
            {
                L.focus = 1;
                if (name != L.sel || L.editing != name)
                {
                    if (L.dirty && !L.editing.empty() && L.editing != name)
                    {
                        L.pending = name;
                        L.confirm = 3;
                    }
                    else
                    {
                        L.sel = name;
                        EdSeed(name, false);
                    }
                }
            }
            if (dbl) PlayLook(name, "double click in the browser");
            // the mark box (MERGE)
            float bs = fs * 0.8f;
            ImGui::SetCursorScreenPos(ImVec2(at.x + fs * 0.2f, at.y + (th - bs) * 0.5f));
            bool marked = L.marked.count(name) > 0;
            ImGui::PushStyleVar(ImGuiStyleVar_FramePadding, ImVec2(fs * 0.05f, fs * 0.05f));
            ImGui::PushStyleColor(ImGuiCol_CheckMark, TEAL);
            if (ImGui::Checkbox("##mark", &marked))
            {
                if (marked) L.marked.insert(name);
                else L.marked.erase(name);
            }
            ImGui::PopStyleColor();
            ImGui::PopStyleVar();
            UiRect(rects, "br.mark." + name);
            if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("mark it to MERGE with others");
            // the thumbnail
            ImVec2 ta(at.x + fs * 1.6f, at.y + fs * 0.1f), tb(ta.x + tw, ta.y + th - fs * 0.2f);
            if (Thumb* t = ThumbFor(name))
                dl->AddImage(ImTextureRef(static_cast<ImTextureID>(t->tex)), ta, tb);
            else
            {
                dl->AddRectFilled(ta, tb, ImGui::GetColorU32(ImVec4(1, 1, 1, 0.05f)));
                dl->AddText(ImGui::GetFont(), fs * 0.7f, ImVec2(ta.x + fs * 0.3f, ta.y + (tb.y - ta.y) * 0.5f - fs * 0.35f), ImGui::GetColorU32(Alpha(DIM, 0.8f)), "no picture");
            }
            dl->AddRect(ta, tb, ImGui::GetColorU32(ImVec4(1, 1, 1, sel ? 0.5f : 0.15f)));
            // its name, and what it is: mood, rhythm, playing
            float tx = tb.x + fs * 0.5f;
            bool playing = g == inForce;
            dl->PushClipRect(ImVec2(tx, at.y), ImVec2(at.x + width - fs * 1.3f, at.y + th), true);
            if (playing) dl->AddCircleFilled(ImVec2(tx + fs * 0.3f, at.y + th * 0.12f + fs * 0.5f), fs * 0.25f, ImGui::GetColorU32(ACCENT));
            dl->AddText(ImVec2(tx + (playing ? fs * 0.8f : 0.0f), at.y + th * 0.12f), ImGui::GetColorU32(playing ? ACCENT : INK), gr.name.c_str());
            std::vector<std::string> tags;
            for (int m : gr.moods) tags.push_back(BogCouture::MoodName(m));
            std::string line2 = Join(tags, ",");
            if (gr.rhythm.on) line2 += std::string(line2.empty() ? "" : " \xC2\xB7 ") + RhythmText(gr.rhythm);
            if (_lookStats.count(gr.name) && _lookStats[gr.name].loves > 0) line2 += std::string(line2.empty() ? "" : " \xC2\xB7 ") + "loved " + std::to_string(_lookStats[gr.name].loves);
            if (line2.empty()) line2 = "no mood, no rhythm";
            dl->AddText(ImGui::GetFont(), fs * 0.85f, ImVec2(tx, at.y + th * 0.55f), ImGui::GetColorU32(DIM), line2.c_str());
            dl->PopClipRect();
            ImGui::SetCursorScreenPos(after);
            ImGui::Dummy(ImVec2(1, fs * 0.25f));
            ImGui::PopID();
        }
    }
    clip.End();
    ImGui::PopStyleVar();
    if (list.empty()) ImGui::TextColored(DIM, _groups.empty() ? "no looks yet: G or + NEW makes one" : "nothing matches the filter");
    ImGui::EndChild();

    // what to do with the picked look
    auto button = [&](const std::string& text, const std::string& tip, const std::string& id, bool lit = false, bool enabled = true) {
        ImGui::PushStyleColor(ImGuiCol_Button, lit ? Alpha(ACCENT, 0.85f) : ImVec4(1, 1, 1, enabled ? 0.10f : 0.04f));
        ImGui::PushStyleColor(ImGuiCol_Text, lit ? DARK : (enabled ? INK : Alpha(INK, 0.4f)));
        bool hit = ImGui::SmallButton(text.c_str()) && enabled;
        ImGui::PopStyleColor(2);
        UiRect(rects, id);
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("%s", tip.c_str());
        return hit;
    };
    bool have = GroupIndex(L.sel) >= 0;
    if (L.confirm == 1)
    {
        ImGui::TextColored(RED, "Delete %s?", L.sel.c_str());
        ImGui::SameLine();
        if (button("yes, delete", "it goes from mixer_groups.txt (a backup is kept)", "br.delete.yes")) { L.confirm = 0; DeleteLook(L.sel); }
        ImGui::SameLine();
        if (button("no", "keep it", "br.delete.no")) L.confirm = 0;
    }
    else if (L.renaming)
    {
        ImGui::TextColored(TEAL, "RENAME");
        ImGui::SameLine();
        if (L.focusRename) { ImGui::SetKeyboardFocusHere(); L.focusRename = false; }
        ImGui::SetNextItemWidth(fs * 12);
        bool enter = ImGui::InputText("##rename", L.renameBuf, sizeof(L.renameBuf), ImGuiInputTextFlags_EnterReturnsTrue);
        ImGui::SameLine();
        if (button("ok", "rename it (named sets that name it follow)", "br.rename.ok") || enter)
        {
            if (RenameLook(L.sel, L.renameBuf)) L.renaming = false;
        }
        ImGui::SameLine();
        if (button("cancel", "", "br.rename.cancel")) L.renaming = false;
    }
    else if (L.merging)
    {
        ImGui::TextColored(TEAL, "MERGE %zu as", L.marked.size());
        ImGui::SameLine();
        if (L.focusMerge) { ImGui::SetKeyboardFocusHere(); L.focusMerge = false; }
        ImGui::SetNextItemWidth(fs * 11);
        bool enter = ImGui::InputText("##merge", L.mergeBuf, sizeof(L.mergeBuf), ImGuiInputTextFlags_EnterReturnsTrue);
        ImGui::SameLine();
        if (button("ok", "one new look with all their parts (the old ones stay)", "br.merge.ok") || enter)
        {
            std::vector<std::string> v(L.marked.begin(), L.marked.end());
            if (MergeLooks(v, L.mergeBuf)) L.merging = false;
        }
        ImGui::SameLine();
        if (button("cancel", "", "br.merge.cancel")) L.merging = false;
    }
    else
    {
        if (button("PLAY", "play the picked look (" + KeyName("ed_enter") + " in the browser, or double click)", "br.play", false, have)) PlayLook(L.sel, "the PLAY button");
        ImGui::SameLine(0, fs * 0.25f);
        if (button("DUPLICATE", "a copy of it (" + KeyName("ed_dup") + ")", "br.dup", false, have)) DuplicateLook(L.sel);
        ImGui::SameLine(0, fs * 0.25f);
        if (button("RENAME", "a new name (" + KeyName("ed_rename") + ")", "br.rename", false, have))
        {
            L.renaming = L.focusRename = true;
            snprintf(L.renameBuf, sizeof(L.renameBuf), "%s", L.sel.c_str());
        }
        ImGui::SameLine(0, fs * 0.25f);
        if (button("DELETE", "take it out of mixer_groups.txt, after asking (" + KeyName("ed_delete") + ")", "br.delete", false, have)) L.confirm = 1;
        ImGui::SameLine(0, fs * 0.25f);
        if (button("MERGE " + std::to_string(L.marked.size()), "the marked looks as one new look (" + KeyName("ed_merge") + "; mark with the boxes or " + KeyName("ed_tick") + ")",
                   "br.merge", false, L.marked.size() >= 2))
        {
            L.merging = L.focusMerge = true;
            snprintf(L.mergeBuf, sizeof(L.mergeBuf), "%s", (*L.marked.begin() + " and more").c_str());
        }
        ImGui::SameLine(0, fs * 0.25f);
        if (button("+ NEW", "a new look from what is on screen", "br.new")) OpenEditor("", true);
    }
    // its neighbours (the walk): pin one (near=), or block it (near=!)
    if (have)
    {
        int g = GroupIndex(L.sel);
        ImGui::TextColored(DIM, "near:");
        const auto& nb = Neighbours(g);
        auto setNear = [&](const std::string& who, int how) { // how: 1 pin, 2 block, 0 neither
            std::vector<std::string> v;
            for (auto& n : _groups[g].nearNames)
                if (Lower(n) != Lower(who)) v.push_back(n);
            for (auto& n : _groups[g].nearBlock)
                if (Lower(n) != Lower(who)) v.push_back("!" + n);
            if (how == 1) v.push_back(who);
            if (how == 2) v.push_back("!" + who);
            if (SetLineField(_groupsFile, g, "near", Join(v, ",")))
            {
                if (how == 1) _groups[g].nearNames.push_back(who);
                Toast("NEAR", how == 1 ? "pinned " + who : how == 2 ? "blocked " + who : "let go of " + who);
                _neighbourStamp.clear();
            }
        };
        int shown = 0;
        for (auto& x : nb)
        {
            if (shown >= 3) break;
            const std::string& nm = _groups[x.first].name;
            bool pinned = false;
            for (auto& n : _groups[g].nearNames) pinned = pinned || Lower(n) == Lower(nm);
            ImGui::SameLine(0, fs * 0.4f);
            ImGui::PushID(nm.c_str());
            std::string shortName = nm.size() > 16 ? nm.substr(0, 15) + "." : nm;
            if (button((pinned ? "* " : "") + shortName, nm + Poco::format("\ncloseness %.2f: click to show it", x.second), "br.near." + nm)) { L.sel = nm; L.scrollToSel = true; EdSeed(nm, false); }
            ImGui::SameLine(0, fs * 0.1f);
            if (button(pinned ? "unpin" : "pin", pinned ? "no longer always a neighbour" : "always a neighbour (near=)", "br.pin." + nm)) setNear(nm, pinned ? 0 : 1);
            ImGui::SameLine(0, fs * 0.1f);
            if (button("x", "never a neighbour (near=!)", "br.block." + nm)) setNear(nm, 2);
            ImGui::PopID();
            shown++;
        }
        for (auto& b : _groups[g].nearBlock)
        {
            ImGui::SameLine(0, fs * 0.4f);
            ImGui::PushID(("b" + b).c_str());
            if (button("!" + b, "blocked: click to let go", "br.unblock." + b)) setNear(b, 0);
            ImGui::PopID();
        }
        if (nb.empty() && _groups[g].nearBlock.empty())
        {
            ImGui::SameLine();
            ImGui::TextColored(DIM, "none (it shares no source, palette, look or back)");
        }
    }
    // NEVER: the banned pairs
    LoadBans();
    ImGui::TextColored(Alpha(RED, 0.9f), "NEVER %zu", _bans.size());
    if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("pairs never put together (mixer_never.txt); the buttons ban the pair on screen now");
    const int pairs[][2] = {{kSource, kLook}, {kSource, kBack}, {kMotion, kLook}, {kLook, kPalette}};
    const char* pairNames[] = {"src+look", "src+back", "motion+look", "look+pal"};
    for (auto& pr : pairs)
    {
        ImGui::SameLine(0, fs * 0.3f);
        std::string t = pairNames[&pr - pairs];
        ImGui::PushID(t.c_str());
        std::string a = Label(pr[0], _c.sel[pr[0]]), b = Label(pr[1], _c.sel[pr[1]]);
        if (button(t, "never " + a + " with " + b + " again", "br.never." + t, false, !(pr[1] == kBack && _c.sel[kBack] == 0)))
        {
            Ban x{pr[0], _c.sel[pr[0]], pr[1], _c.sel[pr[1]], std::string(SLOT_GROUPKEY[pr[0]]) + "=" + _parts[pr[0]][_c.sel[pr[0]]].name + " " +
                                                                   SLOT_GROUPKEY[pr[1]] + "=" + _parts[pr[1]][_c.sel[pr[1]]].name};
            bool dup = false;
            for (auto& y : _bans) dup = dup || y.text == x.text;
            if (!dup)
            {
                _bans.push_back(x);
                SaveBans();
                poco_information(_logger, "never: " + x.text);
                Toast("NEVER", a + " with " + b);
            }
        }
        ImGui::PopID();
    }
    ImGui::BeginChild("bans", ImVec2(width, std::max(rowH, ImGui::GetContentRegionAvail().y)), ImGuiChildFlags_None, ImGuiWindowFlags_NoNav);
    for (size_t i = 0; i < _bans.size(); i++)
    {
        ImGui::PushID(static_cast<int>(i) + 7000);
        if (i % 2) ImGui::SameLine(0, fs);
        std::string t = Label(_bans[i].slotA, _bans[i].a) + " + " + Label(_bans[i].slotB, _bans[i].b);
        if (button("x", "take it out (mixer_never.txt)", "br.unban." + std::to_string(i)))
        {
            poco_information(_logger, "never: taken out " + _bans[i].text);
            _bans.erase(_bans.begin() + static_cast<long>(i));
            SaveBans();
            ImGui::PopID();
            break;
        }
        ImGui::SameLine(0, fs * 0.2f);
        ImGui::TextColored(INK, "%s", t.c_str());
        ImGui::PopID();
    }
    ImGui::EndChild();
    ImGui::EndChild();
}

void MixerLab::DrawRhythmRow(float size)
{
    auto& L = _led;
    Rhythm& r = L.cur.rh;
    float fs = ImGui::GetFontSize();
    auto* rects = _uiDump ? &_uiRects : nullptr;
    auto changed = [&]() { L.dirty = true; };
    auto smartBox = [&]() {
        // smart auto-cycle's switch: a setting for every look (not part of this look's line)
        bool sm = SmartOn();
        ImGui::PushStyleColor(ImGuiCol_CheckMark, TEAL);
        if (ImGui::Checkbox("smart", &sm)) SetSmart(sm, "the look editor");
        ImGui::PopStyleColor();
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
            ImGui::SetTooltip("SMART AUTO-CYCLE, for every look (this box is not part of the look's line)\n"
                              "on: it stays on what looks good (the best about 90 s) and leaves what is dark or boring within a few bars;\n"
                              "inside a stay, drops and steps change only light rows (palette, folds, posts, back colour, swap)\n"
                              "off: the rhythm and auto-cycle exactly as before\nnow: %s", SmartText().c_str());
        UiRect(rects, "rh.smart");
    };
    ImGui::TextColored(ACCENT, "RHYTHM");
    if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
        ImGui::SetTooltip("how the look moves while it plays, on the beat clock (it wins over auto-cycle)\nslowburn: a row every 8 bars, the palette on the drop\n"
                          "pulse: the source holds, a fold flips every bar, 2 rows on the drop\npunchy: 2 rows every bar, everything on the drop\nhold: only the drop changes it\n"
                          "float: a row every 4 bars, each change dissolving through a soft haze on the bar, the drop a slow swell of light");
    for (int p = 0; p < 6; p++)
    {
        ImGui::SameLine(0, size * 0.3f);
        bool lit = p == 0 ? !r.on : r.on && r.preset == RHYTHM_PRESETS[p];
        ImGui::PushStyleColor(ImGuiCol_Button, lit ? Alpha(ACCENT, 0.85f) : ImVec4(1, 1, 1, 0.10f));
        ImGui::PushStyleColor(ImGuiCol_Text, lit ? DARK : INK);
        if (ImGui::SmallButton(RHYTHM_PRESETS[p]))
        {
            EdPush();
            PresetInto(r, p == 0 ? std::string() : RHYTHM_PRESETS[p]);
            changed();
            poco_information(_logger, std::string("look editor: rhythm ") + RHYTHM_PRESETS[p]);
        }
        ImGui::PopStyleColor(2);
        UiRect(rects, std::string("rh.") + RHYTHM_PRESETS[p]);
    }
    if (!r.on)
    {
        ImGui::SameLine(0, size);
        ImGui::TextColored(DIM, "no rhythm: it plays by auto-cycle, as before (the preview rolls two rows every 2 bars)");
    }
    else
    {
        auto combo = [&](const char* label, int* v, const char* const* items, int n, const char* tip) {
            ImGui::SameLine(0, size * 0.8f);
            ImGui::TextColored(DIM, "%s", label);
            ImGui::SameLine(0, size * 0.25f);
            ImGui::SetNextItemWidth(fs * 4.6f);
            int before = *v;
            ImGui::Combo((std::string("##") + label).c_str(), v, items, n);
            if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("%s", tip);
            if (*v != before)
            {
                int now = *v;
                *v = before;
                EdPush();
                *v = now;
                if (r.preset.empty() || r.preset == "none") r.preset = "custom";
                changed();
            }
        };
        combo("pace", &r.pace, RHYTHM_PACES, 7, "how often a step comes, on the beat clock (none: only the drop and the accents)");
        int sz = r.size - 1;
        combo("rows", &sz, RHYTHM_SIZES, 4, "how many rows change at each step");
        r.size = sz + 1;
        int d = 0;
        for (int k = 0; k < 14; k++)
            if ((k == 0 && r.drop.empty()) || (k > 0 && r.drop == RHYTHM_DROPS[k])) d = k;
        int d0 = d;
        combo("on the drop", &d, RHYTHM_DROPS, 14, "what changes on the drop: all (a new pick), a number of rows, swap (a new back), one row, or swell (a slow swell of light with one row changing inside it)");
        if (d != d0) r.drop = d == 0 ? std::string() : RHYTHM_DROPS[d];
        auto check = [&](const char* label, bool* v, const char* tip) {
            ImGui::SameLine(0, size * 0.8f);
            bool b = *v;
            ImGui::PushStyleColor(ImGuiCol_CheckMark, ACCENT);
            if (ImGui::Checkbox(label, &b))
            {
                EdPush();
                *v = b;
                changed();
            }
            ImGui::PopStyleColor();
            if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("%s", tip);
        };
        ImGui::TextColored(DIM, "   accents");
        ImGui::SameLine();
        check("bar 1: a fold", &r.bar1Fold, "on bar 1 of every phrase one fold flips");
        check("last bar: stutter", &r.lastStutter, "a fold comes on at beat 3 of the phrase's last bar and goes off on bar 1");
        check("follow the energy", &r.energy, "builds and drops: a step faster and a row more; breakdowns: slower, or holding\n(the setting rhythmEnergy turns it off everywhere)");
        ImGui::SameLine(0, size * 0.8f);
        smartBox();
        // near= (the walk's neighbours), as text, at the end of the accents line
        ImGui::SameLine(0, size);
        ImGui::TextColored(DIM, "near");
        ImGui::SameLine(0, size * 0.25f);
        ImGui::SetNextItemWidth(std::max(fs * 8, ImGui::GetContentRegionAvail().x));
        if (ImGui::InputTextWithHint("##near", "neighbour looks for the walk: A, B, !C (blocked)", L.nearText, sizeof(L.nearText))) changed();
        // which rows move
        ImGui::TextColored(DIM, "   moves");
        bool any = false;
        for (int s = 0; s < kSlots; s++) any = any || r.movers[s];
        for (int s : GROUP_LINE_ORDER)
        {
            ImGui::SameLine(0, size * 0.25f);
            bool lit = any ? r.movers[s] : true;
            ImGui::PushStyleColor(ImGuiCol_Button, lit ? Alpha(TEAL, any ? 0.75f : 0.35f) : ImVec4(1, 1, 1, 0.08f));
            ImGui::PushStyleColor(ImGuiCol_Text, lit && any ? DARK : INK);
            ImGui::PushID(s + 300);
            if (ImGui::SmallButton(Lower(SLOT_TITLE[s]).c_str()))
            {
                EdPush();
                r.movers[s] = !r.movers[s];
                if (r.preset.empty()) r.preset = "custom";
                changed();
            }
            ImGui::PopID();
            ImGui::PopStyleColor(2);
            UiRect(rects, std::string("rh.mover.") + SLOT_GROUPKEY[s]);
        }
        ImGui::SameLine(0, size * 0.4f);
        ImGui::TextColored(DIM, any ? "(only the lit rows move)" : "(every row may move: click to choose)");
    }
    if (!r.on)
    {
        ImGui::TextColored(DIM, "   ");
        ImGui::SameLine(0, 0);
        smartBox();
        ImGui::SameLine(0, size);
        ImGui::TextColored(DIM, "near");
        ImGui::SameLine(0, size * 0.25f);
        ImGui::SetNextItemWidth(std::max(fs * 8, ImGui::GetContentRegionAvail().x));
        if (ImGui::InputTextWithHint("##near", "neighbour looks for the walk: A, B, !C (blocked)", L.nearText, sizeof(L.nearText))) changed();
    }
}

void MixerLab::DrawEditor(ImFont* font, float size, float opacity)
{
    auto& L = _led;
    ImGuiIO& io = ImGui::GetIO();
    float W = io.DisplaySize.x, H = io.DisplaySize.y;
    if (_uiDump) _uiRects.clear();
    auto* rects = _uiDump ? &_uiRects : nullptr;
    ImGui::PushFont(font, size);
    float fs = size, pad = size * 0.55f, rowH = size * 1.35f;
    float x0 = W * 0.008f, y0 = H * std::max(0.0f, std::min(0.6f, static_cast<float>(_config->getDouble("editorTop", 0.30)))), w = W - x0 * 2, h = H - y0 - H * 0.008f;
    ImGui::SetNextWindowPos(ImVec2(x0, y0));
    ImGui::SetNextWindowSize(ImVec2(w, h));
    ImGui::SetNextWindowBgAlpha(std::max(0.55f, 0.88f * opacity));
    ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(pad, pad));
    ImGui::PushStyleVar(ImGuiStyleVar_WindowRounding, size * 0.35f);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowBorderSize, 0.0f);
    ImGui::PushStyleVar(ImGuiStyleVar_ItemSpacing, ImVec2(size * 0.3f, size * 0.22f));
    ImGui::PushStyleVar(ImGuiStyleVar_ScrollbarSize, size * 0.55f);
    ImGui::PushStyleVar(ImGuiStyleVar_FrameRounding, size * 0.2f);
    ImGui::PushStyleVar(ImGuiStyleVar_FramePadding, ImVec2(size * 0.35f, size * 0.12f));
    ImGui::PushStyleColor(ImGuiCol_WindowBg, ImVec4(0.03f, 0.03f, 0.04f, 1.0f));
    ImGui::PushStyleColor(ImGuiCol_ChildBg, ImVec4(0, 0, 0, 0));
    ImGui::PushStyleColor(ImGuiCol_Button, ImVec4(1, 1, 1, 0.10f));
    ImGui::PushStyleColor(ImGuiCol_ButtonHovered, ImVec4(1, 1, 1, 0.20f));
    ImGui::PushStyleColor(ImGuiCol_ButtonActive, Alpha(ACCENT, 0.7f));
    ImGui::PushStyleColor(ImGuiCol_FrameBg, ImVec4(1, 1, 1, 0.10f));
    ImGui::PushStyleColor(ImGuiCol_Text, INK);
    ImGui::PushStyleColor(ImGuiCol_PopupBg, ImVec4(0.06f, 0.06f, 0.07f, 0.97f));
    constexpr ImGuiWindowFlags flags = ImGuiWindowFlags_NoTitleBar | ImGuiWindowFlags_NoResize | ImGuiWindowFlags_NoMove | ImGuiWindowFlags_NoSavedSettings |
                                       ImGuiWindowFlags_NoNav | ImGuiWindowFlags_NoScrollbar | ImGuiWindowFlags_NoScrollWithMouse | ImGuiWindowFlags_NoCollapse;
    if (ImGui::Begin("##BogLookEditor", nullptr, flags))
    {
        auto button = [&](const std::string& text, const std::string& tip, const std::string& id, bool lit = false) {
            ImGui::PushStyleColor(ImGuiCol_Button, lit ? Alpha(ACCENT, 0.85f) : ImVec4(1, 1, 1, 0.10f));
            ImGui::PushStyleColor(ImGuiCol_Text, lit ? DARK : INK);
            bool hit = ImGui::Button(text.c_str());
            ImGui::PopStyleColor(2);
            UiRect(rects, id);
            if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("%s", tip.c_str());
            return hit;
        };
        // the top line: the name, the mood tags, save / save as new / undo / pin / cancel / close
        ImGui::TextColored(ACCENT, "LOOK EDITOR");
        ImGui::SameLine(0, size);
        ImGui::TextColored(DIM, "%s", L.editing.empty() ? "new look" : "editing");
        ImGui::SameLine();
        if (L.focusName)
        {
            ImGui::SetKeyboardFocusHere();
            L.focusName = false;
        }
        ImGui::SetNextItemWidth(fs * 13);
        if (ImGui::InputText("##lookname", L.name, sizeof(L.name))) L.dirty = true;
        UiRect(rects, "ed.name");
        // the buttons first (they must be on screen), the mood tags on the next line
        ImGui::SameLine(0, size);
        if (button("SAVE  " + KeyName("ed_enter"), "write it into mixer_groups.txt (a backup first), and take its picture", "ed.save", L.dirty)) EdSave(false);
        ImGui::SameLine(0, size * 0.3f);
        if (button("SAVE AS NEW  " + KeyName("ed_save_new"), "a new look of these ticks (the one edited stays as it was)", "ed.savenew")) EdSave(true);
        ImGui::SameLine(0, size * 0.3f);
        if (button("UNDO  " + KeyName("ed_undo") + (L.undo.empty() ? std::string() : " (" + std::to_string(L.undo.size()) + ")"), "the last tick back (up to 30)", "ed.undo")) EdUndo();
        ImGui::SameLine(0, size * 0.3f);
        if (button(L.pin ? "PINNED  " + KeyName("ed_pin") : "PIN  " + KeyName("ed_pin"),
                   L.pin ? "the preview holds this combination: click to roll again" : "hold the preview still, to tick around it", "ed.pin", L.pin))
            L.pin = !L.pin;
        ImGui::SameLine(0, size * 0.3f);
        if (button("CANCEL", "close without saving: what was on screen comes back", "ed.cancel")) CloseEditor(false);
        ImGui::SameLine(0, size * 0.3f);
        if (button("CLOSE  " + KeyName("look_editor"), "close, keeping what is on screen" + std::string(L.dirty ? " (asks first: unsaved changes)" : ""), "ed.close"))
        {
            if (L.dirty) L.confirm = 2;
            else CloseEditor(true);
        }
        if (L.dirty)
        {
            ImGui::SameLine(0, size * 0.5f);
            ImGui::TextColored(Alpha(ACCENT, 0.9f), "unsaved");
        }
        ImGui::TextColored(DIM, "mood");
        for (int m = 0; m < 5; m++)
        {
            ImGui::SameLine(0, size * 0.2f);
            bool lit = L.cur.mood[m];
            ImGui::PushStyleColor(ImGuiCol_Button, lit ? TEAL : ImVec4(1, 1, 1, 0.08f));
            ImGui::PushStyleColor(ImGuiCol_Text, lit ? DARK : INK);
            ImGui::PushID(m + 200);
            if (ImGui::SmallButton(BogCouture::MoodName(m)))
            {
                EdPush();
                L.cur.mood[m] = !L.cur.mood[m];
            }
            ImGui::PopID();
            ImGui::PopStyleColor(2);
            UiRect(rects, std::string("ed.mood.") + BogCouture::MoodName(m));
            if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort)) ImGui::SetTooltip("the music this look suits (mood=), for chapters and the walk");
        }
        // a question, in the window (never a system dialog)
        if (L.confirm == 2 || L.confirm == 3)
        {
            ImGui::TextColored(RED, L.confirm == 2 ? "Close with unsaved changes to %s?" : "Unsaved changes to %s: leave them?", L.name);
            ImGui::SameLine();
            if (button("save", "save them first", "ed.q.save"))
            {
                int q = L.confirm;
                L.confirm = 0;
                if (EdSave(false))
                {
                    if (q == 2) CloseEditor(true);
                    else { L.sel = L.pending; EdSeed(L.pending, false); }
                }
            }
            ImGui::SameLine();
            if (button(L.confirm == 2 ? "close without saving" : "leave them", "", "ed.q.discard"))
            {
                int q = L.confirm;
                L.confirm = 0;
                if (q == 2) CloseEditor(false);
                else { L.sel = L.pending; EdSeed(L.pending, false); }
            }
            ImGui::SameLine();
            if (button("keep editing", "", "ed.q.keep")) L.confirm = 0;
        }
        // the hint line: the keys for the side in use
        std::string hint = L.focus == 0
                               ? "arrows move  " + KeyName("ed_tick") + " tick  " + KeyName("ed_always") + " ALWAYS  " + KeyName("ed_all") + " " +
                                     KeyName("ed_none") + " " + KeyName("ed_invert") + " all/none/inv  " + KeyName("ed_pane") + " browser  |  click ticks, Shift-click or right click: ALWAYS"
                               : "Up Down look  " + KeyName("ed_enter") + " play  " + KeyName("ed_tick") + " mark  " + KeyName("ed_dup") + " dup  " +
                                     KeyName("ed_rename") + " rename  " + KeyName("ed_delete") + " delete  " + KeyName("ed_merge") + " merge  " + KeyName("ed_filter") +
                                     " filter  " + KeyName("ed_pane") + " columns  |  double click plays";
        if (L.confirm != 2 && L.confirm != 3)
        {
            ImGui::SameLine(0, size * 1.2f);
            ImGui::PushFont(nullptr, size * 0.85f);
            ImGui::TextColored(DIM, "%s", hint.c_str());
            ImGui::PopFont();
        }

        // the body: the browser on the left, the columns on the right, the rhythm under them
        float top = ImGui::GetCursorPosY();
        float rhythmH = rowH * 3.3f;
        float bodyH = h - top - pad - rhythmH;
        float bw = std::max(fs * 15, std::min(fs * 25, w * 0.21f));
        ImGui::BeginGroup();
        DrawBrowser(bw, bodyH + rhythmH, rowH);
        ImGui::EndGroup();
        ImGui::SameLine(0, size * 0.8f);
        ImGui::BeginGroup();
        float cx = ImGui::GetCursorPosX(), avail = w - cx - pad, gap = size * 0.45f;
        float cw = (avail - gap * (ED_COLUMNS - 1)) / ED_COLUMNS;
        for (int col = 0; col < ED_COLUMNS; col++)
        {
            ImGui::SetCursorPos(ImVec2(cx + col * (cw + gap), top));
            ImGui::BeginGroup();
            DrawEdColumn(ED_COLSLOT[col], cw, bodyH - rowH * 2.2f, rowH, col);
            ImGui::EndGroup();
        }
        ImGui::SetCursorPos(ImVec2(cx, top + bodyH + size * 0.25f));
        ImGui::BeginGroup();
        DrawRhythmRow(size);
        ImGui::EndGroup();
        ImGui::EndGroup();
        L.scrollToSel = false;
        _panelHovered = _panelHovered || ImGui::IsWindowHovered(ImGuiHoveredFlags_RootAndChildWindows | ImGuiHoveredFlags_AllowWhenBlockedByActiveItem);
    }
    ImGui::End();
    ImGui::PopStyleColor(8);
    ImGui::PopStyleVar(7);
    ImGui::PopFont();
    if (_uiDump)
    {
        _uiDump = false;
        for (auto& r : _uiRects)
            poco_information(_logger, Poco::format("ui: %s %.0f %.0f %.0f %.0f", r.first, static_cast<double>(r.second[0]), static_cast<double>(r.second[1]),
                                                   static_cast<double>(r.second[2]), static_cast<double>(r.second[3])));
    }
}

void MixerLab::DrawKeyCardOverlay(ImFont* font, float size)
{
    // Shift+I: the essential keys first, big, then everything (the Quick Help card) under them
    ImGuiIO& io = ImGui::GetIO();
    float W = io.DisplaySize.x, H = io.DisplaySize.y;
    ImGui::PushFont(font, size);
    ImGui::SetNextWindowPos(ImVec2(W * 0.06f, H * 0.05f));
    ImGui::SetNextWindowSize(ImVec2(W * 0.88f, H * 0.9f));
    ImGui::SetNextWindowBgAlpha(0.92f);
    ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(size, size * 0.8f));
    ImGui::PushStyleVar(ImGuiStyleVar_WindowRounding, size * 0.4f);
    ImGui::PushStyleColor(ImGuiCol_WindowBg, ImVec4(0.03f, 0.03f, 0.04f, 1.0f));
    ImGui::PushStyleColor(ImGuiCol_Text, INK);
    constexpr ImGuiWindowFlags flags = ImGuiWindowFlags_NoTitleBar | ImGuiWindowFlags_NoResize | ImGuiWindowFlags_NoMove | ImGuiWindowFlags_NoSavedSettings |
                                       ImGuiWindowFlags_NoNav | ImGuiWindowFlags_NoCollapse;
    if (ImGui::Begin("##BogKeyCard", nullptr, flags))
    {
        ImGui::TextColored(ACCENT, "THE KEYS");
        ImGui::SameLine();
        ImGui::TextColored(DIM, "   %s closes this card.  Every key is in keys.txt next to the settings.", KeyName("key_card").c_str());
        auto k = [&](const char* a) { return KeyNames(a); };
        std::vector<std::pair<std::string, std::string>> top = {
            {k("lab"), "Mixer Lab on / off"},
            {k("random"), "a new combination"},
            {k("look_hold"), "hold the look (tap: hold / let go)"},
            {k("drop"), "fire the drop"},
            {k("intensity_less") + "  " + k("intensity_more"), "less / more (and the look's rhythm slower / faster)"},
            {k("combo_back"), "PREVIOUS: the combination before (it holds)"},
            {k("love"), "LOVE: this into the look playing"},
            {k("never"), "NEVER: this source with this look"},
            {k("look_editor"), "the look editor and browser"},
            {k("walk") + "  " + k("walk_next") + "  " + k("walk_stay"), "the walk: on / off, next look now, stay here"},
            {k("bar_one"), "bar 1 of the phrase now"},
            {k("hud"), "the panel (hold: peek)"}};
        ImGui::PushFont(font, size * 1.25f);
        if (ImGui::BeginTable("essentials", 2, ImGuiTableFlags_SizingFixedFit))
        {
            for (auto& r : top)
            {
                ImGui::TableNextRow();
                ImGui::TableSetColumnIndex(0);
                ImGui::TextColored(ACCENT, "%s", r.first.c_str());
                ImGui::TableSetColumnIndex(1);
                ImGui::TextUnformatted(("    " + r.second).c_str());
            }
            ImGui::EndTable();
        }
        ImGui::PopFont();
        ImGui::Separator();
        ImGui::PushFont(font, size * 0.82f);
        DrawKeyCard();
        ImGui::PopFont();
    }
    ImGui::End();
    ImGui::PopStyleColor(2);
    ImGui::PopStyleVar(2);
    ImGui::PopFont();
}

// ------------------------------------------------------------------------------------------ the menu and the help

void MixerLab::DrawMenu()
{
    if (!ImGui::BeginMenu("Mixer"))
    {
        return;
    }
    auto partMenu = [&](const char* label, int slot) {
        if (ImGui::BeginMenu(label, !_parts[slot].empty()))
        {
            for (size_t i = 0; i < _parts[slot].size(); i++)
            {
                bool on = IsPick(slot) ? _on && _c.sel[slot] == static_cast<int>(i) : _on && i < 48 && (_c.on[slot] >> i & 1ull);
                if (ImGui::MenuItem(_parts[slot][i].label.c_str(), "", on))
                {
                    if (!_on) EnterLab();
                    if (_on)
                    {
                        if (IsPick(slot)) SetPart(slot, static_cast<int>(i));
                        else TogglePart(slot, static_cast<int>(i));
                    }
                }
            }
            ImGui::EndMenu();
        }
    };
    if (ImGui::MenuItem("Mixer Lab", KeyName("lab").c_str(), _on)) ToggleLab();
    if (ImGui::MenuItem("Show the Panel", KeyName("hud").c_str(), _hudOn)) _hudOn = !_hudOn;
    if (ImGui::MenuItem("Show Toasts", KeyName("toasts").c_str(), _toastsOn)) DoAction("toasts", false);
    RemoteMenu();
    ImGui::Separator();
    partMenu("Source", kSource);
    partMenu("Motion", kMotion);
    partMenu("Look", kLook);
    partMenu("Folds", kGeom);
    partMenu("Posts", kPost);
    partMenu("Back", kBack);
    partMenu("Back Style", kBackStyle);
    partMenu("Back Swap", kBackSwap);
    partMenu("Back Colour", kBackPal);
    ImGui::Separator();
    if (ImGui::BeginMenu("Groups", !_groups.empty()))
    {
        for (size_t g = 0; g < _groups.size(); g++)
        {
            std::string key = g < 9 ? KeyName("group_" + std::to_string(g + 1)) : "";
            if (ImGui::MenuItem(GroupTag(static_cast<int>(g)).c_str(), key.c_str(), _groupOn[g] != 0))
            {
                if (!_on) EnterLab();
                ToggleGroup(static_cast<int>(g));
            }
        }
        ImGui::Separator();
        if (ImGui::MenuItem("Clear the Set", KeyName("set_clear").c_str())) DoAction("set_clear", false);
        ImGui::EndMenu();
    }
    if (ImGui::BeginMenu("Named Sets", !_sets.empty()))
    {
        for (size_t i = 0; i < _sets.size(); i++)
        {
            if (ImGui::MenuItem(_sets[i].name.c_str(), "", NamedSetNow() == static_cast<int>(i)))
            {
                if (!_on) EnterLab();
                _recalledSet = static_cast<int>(i) - 1;
                RecallSet(+1);
            }
        }
        ImGui::EndMenu();
    }
    if (ImGui::BeginMenu("Playlist"))
    {
        if (!_plLoaded && !_plJob.valid()) StartPlaylistsReload();
        if (ImGui::MenuItem("Play the Playlist", KeyName("playlist").c_str(), _plOn)) DoAction("playlist", false);
        if (ImGui::MenuItem("Next Entry", KeyName("playlist_next").c_str())) DoAction("playlist_next", false);
        if (ImGui::MenuItem("Previous Entry", KeyName("playlist_prev").c_str())) DoAction("playlist_prev", false);
        if (ImGui::MenuItem("Restart This Entry", KeyName("playlist_restart").c_str())) DoAction("playlist_restart", false);
        if (ImGui::MenuItem("Add the Set on Screen", KeyName("playlist_add").c_str())) DoAction("playlist_add", false);
        ImGui::Separator();
        for (size_t i = 0; i < _playlists.size(); i++)
        {
            if (ImGui::MenuItem(_playlists[i].name.c_str(), "", static_cast<int>(i) == _plList)) PlPickIndex(static_cast<int>(i));
        }
        if (_playlists.empty()) ImGui::MenuItem(_plLoaded ? "(none in mixer_playlists.txt)" : "(reading ...)", "", false, false);
        if (!_playlists.empty() && !_playlists[_plList].entries.empty() && ImGui::BeginMenu("Play an Entry"))
        {
            const auto& es = _playlists[_plList].entries;
            for (size_t i = 0; i < es.size(); i++)
            {
                std::string text = std::to_string(i + 1) + "  " + es[i].label;
                if (ImGui::MenuItem(text.c_str(), es[i].ruleText.c_str(), PlCurrentIs(static_cast<int>(i)), es[i].kind != "unknown"))
                {
                    _plAnnounce = !_plOn;
                    PlStart(static_cast<int>(i), +1, "picked in the menu");
                }
            }
            ImGui::EndMenu();
        }
        ImGui::EndMenu();
    }
    if (ImGui::BeginMenu("Cast and Encounters"))
    {
        // the toggle and the share are for this run (the settings window's Save Settings keeps them)
        bool on = _config->getBool("encounters", true);
        auto& user = *ProjectMSDLApplication::instance().UserConfiguration();
        if (ImGui::MenuItem("Encounters", _encounters.empty() ? "(none in the file)" : "", on))
        {
            _config->setBool("encounters", !on);
            user.setBool("bogCouture.encounters", !on); // the settings window agrees
            Toast("ENCOUNTERS", !on ? "on" : "off");
        }
        float share = static_cast<float>(_config->getDouble("encounterShare", 0.33));
        ImGui::SetNextItemWidth(ImGui::GetFontSize() * 9);
        if (ImGui::SliderFloat("Share of Picks", &share, 0.0f, 1.0f, "%.2f"))
        {
            _config->setDouble("encounterShare", share);
            user.setDouble("bogCouture.encounterShare", share);
        }
        if (ImGui::MenuItem("Encounter Now", KeyName("encounter_now").c_str(), false, !_encounters.empty())) DoAction("encounter_now", false);
        if (ImGui::MenuItem("Callback Now", KeyName("callback_now").c_str(), false, !_castVisits.empty())) DoAction("callback_now", false);
        ImGui::Separator();
        std::string tally = std::to_string(_encounters.size()) + " encounters in the file; tonight " + std::to_string(_encountersSeen) +
                            " shown, " + std::to_string(_callbacksSeen) + " callbacks, " + std::to_string(_callbacks.size()) + " waiting";
        ImGui::MenuItem(tally.c_str(), "", false, false);
        if (_encOn) ImGui::MenuItem((std::string("On screen: ") + EncounterText()).c_str(), "", false, false);
        if (ImGui::MenuItem("Open mixer_encounters.txt"))
        {
#ifdef __APPLE__
            std::string cmd = "/usr/bin/open -t " + Shell(_encountersFile) + " &";
#else
            std::string cmd = "xdg-open " + Shell(_encountersFile) + " >/dev/null 2>&1 &";
#endif
            if (system(cmd.c_str()) != 0) Note("Could not open " + _encountersFile);
        }
        ImGui::EndMenu();
    }
    if (ImGui::BeginMenu("Random Rows"))
    {
        // which rows a random pick changes; a row left unticked is locked (kept as it is). Saved in the settings file.
        ImGui::MenuItem("Rows random picks change (unticked: locked)", "", false, false);
        for (int s = 0; s < kSlots; s++)
        {
            bool v = _rollRow[s];
            if (ImGui::Checkbox(SLOT_TITLE[s], &v)) SetRow(s, v, true);
            if (s == kPost) ImGui::Separator(); // then the back layer's four
        }
        ImGui::Separator();
        if (ImGui::MenuItem("All On", "", false, !LockedText().empty())) AllRowsOn();
        float share = static_cast<float>(_config->getDouble("randomBackNoneShare", 0.4));
        ImGui::SetNextItemWidth(ImGui::GetFontSize() * 9);
        if (ImGui::SliderFloat("Back: None Share", &share, 0.0f, 1.0f, "%.2f"))
        {
            _config->setDouble("randomBackNoneShare", share); // this run (the settings window's Save Settings keeps it)
            ProjectMSDLApplication::instance().UserConfiguration()->setDouble("bogCouture.randomBackNoneShare", share);
        }
        if (ImGui::IsItemHovered(ImGuiHoveredFlags_DelayShort))
            ImGui::SetTooltip("With BACK on, how many random picks have no back at all (0.4: about two in five)");
        std::string keys = KeyName("random_row_next") + " next row, " + KeyName("random_row_toggle") + " flip it";
        ImGui::MenuItem(keys.c_str(), "", false, false);
        ImGui::EndMenu();
    }
    if (ImGui::BeginMenu("Looks"))
    {
        if (ImGui::MenuItem("Look Editor and Browser", KeyName("look_editor").c_str(), _led.open)) DoAction("look_editor", false);
        if (ImGui::MenuItem("New Look from the Screen", KeyName("group_save").c_str())) DoAction("group_save", false);
        if (ImGui::MenuItem("Previous Combination", KeyName("combo_back").c_str(), false, !_history.empty())) DoAction("combo_back", false);
        if (ImGui::MenuItem("Love This (into the look playing)", KeyName("love").c_str(), false, _on)) DoAction("love", false);
        if (ImGui::MenuItem("Never This Source with This Look", KeyName("never").c_str(), false, _on)) DoAction("never", false);
        if (ImGui::MenuItem("The Key Card on Screen", KeyName("key_card").c_str(), _keyCard)) DoAction("key_card", false);
        ImGui::Separator();
        bool en = _config->getBool("rhythmEnergy", true);
        if (ImGui::MenuItem("Rhythm Follows the Energy", "", en))
        {
            _config->setBool("rhythmEnergy", !en);
            ProjectMSDLApplication::instance().UserConfiguration()->setBool("bogCouture.rhythmEnergy", !en);
        }
        int rl = -1;
        const Rhythm* rh = RhythmInForce(rl);
        ImGui::MenuItem(rh && rl >= 0 ? ("Rhythm now: " + _groups[rl].name + " " + RhythmText(*rh)).c_str() : "Rhythm now: none (auto-cycle as before)", "", false, false);
        ImGui::Separator();
        const bool sm = SmartOn();
        if (ImGui::MenuItem("Smart Auto-Cycle (stay on what looks good)", "", sm)) SetSmart(!sm, "the menu");
        ImGui::MenuItem(sm ? ("  now: " + SmartText()).c_str() : "  off: auto-cycle and rhythm exactly as before", "", false, false);
        {
            auto& user = *ProjectMSDLApplication::instance().UserConfiguration();
            auto bars = [&](const char* label, const char* key, int lo, int hi, int def) {
                int v = static_cast<int>(std::lround(_config->getDouble(key, def)));
                ImGui::SetNextItemWidth(ImGui::GetFontSize() * 9);
                if (ImGui::SliderInt(label, &v, lo, hi))
                {
                    _config->setInt(key, v);
                    user.setInt(std::string("bogCouture.") + key, v);
                }
            };
            bars("A Dark or Boring One Leaves After (bars)", "stayMinBars", 1, 16, 2);
            bars("The Best Stay (bars; 64 is about 90 s)", "stayMaxBars", 8, 256, 64);
        }
        ImGui::EndMenu();
    }
    if (ImGui::BeginMenu("Walk Between Looks"))
    {
        bool saved = _config->getBool("walk", false);
        if (ImGui::MenuItem("Walk", KeyName("walk").c_str(), _walkOn)) DoAction("walk", false);
        if (ImGui::MenuItem("  Save as Default (at launch)", _walkOn ? "on" : "off")) SaveSetting("walk", _walkOn ? "true" : "false");
        (void)saved;
        if (ImGui::MenuItem("Next Look Now", KeyName("walk_next").c_str(), false, _walkOn)) DoAction("walk_next", false);
        if (ImGui::MenuItem("Stay Here (3 min more)", KeyName("walk_stay").c_str(), false, _walkOn)) DoAction("walk_stay", false);
        ImGui::MenuItem(_walkOn ? WalkText().c_str() : "(off: sets, chapters and auto-cycle as before)", "", false, false);
        auto& user = *ProjectMSDLApplication::instance().UserConfiguration();
        auto slider = [&](const char* label, const char* key, float lo, float hi, float def, const char* fmt) {
            float v = static_cast<float>(_config->getDouble(key, def));
            ImGui::SetNextItemWidth(ImGui::GetFontSize() * 9);
            if (ImGui::SliderFloat(label, &v, lo, hi, fmt))
            {
                _config->setDouble(key, v);
                user.setDouble(std::string("bogCouture.") + key, v);
            }
        };
        slider("A Look Stays at Least (min)", "walkDwellMin", 0.5f, 15.0f, 3.0f, "%.1f");
        slider("A Look Stays at Most (min)", "walkDwellMax", 0.5f, 20.0f, 6.0f, "%.1f");
        slider("Throwbacks After (min)", "walkThrowbackMinutes", 1.0f, 60.0f, 20.0f, "%.0f");
        slider("Throwback Share", "walkThrowbackShare", 0.0f, 1.0f, 0.25f, "%.2f");
        ImGui::EndMenu();
    }
    if (ImGui::MenuItem("Random Combination", KeyName("random").c_str())) DoAction("random", false);
    if (ImGui::MenuItem("Auto-Cycle", KeyName("auto").c_str(), _autoCycle)) DoAction("auto", false);
    if (ImGui::MenuItem("Auto-Cycle: Seconds / 1 2 4 Drops / 8 Bars / Phrase", KeyName("auto_mode").c_str())) DoAction("auto_mode", false);
    if (ImGui::BeginMenu("Tempo and Phrase"))
    {
        ImGui::MenuItem(TempoText().c_str(), "", false, false);
        if (ImGui::MenuItem("Tap the Beat (4 taps)", KeyName("tempo_tap").c_str())) DoAction("tempo_tap", false);
        if (ImGui::MenuItem("Back to the Audio's Tempo", KeyName("tempo_auto").c_str(), false, _tempo.manual || _tempo.octave != 0)) DoAction("tempo_auto", false);
        if (ImGui::MenuItem("Bar 1 Now", KeyName("bar_one").c_str())) DoAction("bar_one", false);
        if (ImGui::MenuItem("Beat 1 Now", KeyName("beat_one").c_str())) DoAction("beat_one", false);
        if (ImGui::MenuItem("Beats Earlier (10 ms)", KeyName("nudge_earlier").c_str())) DoAction("nudge_earlier", false);
        if (ImGui::MenuItem("Beats Later (10 ms)", KeyName("nudge_later").c_str())) DoAction("nudge_later", false);
        if (ImGui::MenuItem("Half the Tempo", KeyName("tempo_halve").c_str(), false, _tempo.octave > -1)) DoAction("tempo_halve", false);
        if (ImGui::MenuItem("Double the Tempo", KeyName("tempo_double").c_str(), false, _tempo.octave < 1)) DoAction("tempo_double", false);
        ImGui::Separator();
        if (ImGui::MenuItem("Beat Gate (black between the beats)", KeyName("gate").c_str(), GateOn())) DoAction("gate", false);
        if (ImGui::MenuItem("Gate Length: Short / Medium / Long", KeyName("gate_length").c_str())) DoAction("gate_length", false);
        ImGui::EndMenu();
    }
    if (ImGui::BeginMenu("Tears and Cuts"))
    {
        // stage 6's tear window: how much the drop and the phrase's last bar may tear and cut (never outside them)
        ImGui::MenuItem("Only on the drop and in the phrase's last bar:", "", false, false);
        // ticked: the amount the lab presets have now; the setting, when it differs, waits for the next lab start
        const double tear = TearAmount();
        const bool pending = std::fabs(tear - _labTear) > 0.0005;
        for (const TearStep& t : TEAR_STEPS)
        {
            const bool next = pending && std::fabs(t.amount - tear) < 0.005;
            if (ImGui::MenuItem(t.name, next ? "next time the lab starts" : Fmt(t.amount).c_str(), std::fabs(t.amount - _labTear) < 0.005))
                SetTear(t.amount, "the menu");
        }
        ImGui::Separator();
        std::string now = "  the lab presets have " + TearName(_labTear);
        if (_labJob.valid()) now = "  making the lab presets again (" + TearName(_labJobTear) + ")...";
        ImGui::MenuItem(now.c_str(), "", false, false);
        if (pending && !_labJob.valid())
            ImGui::MenuItem(("  next time the lab starts: " + TearName(tear)).c_str(), "", false, false);
        ImGui::EndMenu();
    }
    if (ImGui::BeginMenu("Mood and Chapters"))
    {
        ImGui::MenuItem(MoodText(true).c_str(), "", false, false);
        // the toggle is for this run; "Save as Default" writes it in the settings file, so it is on (or off) from launch
        bool drives = _config->getBool("moodDrives", false);
        bool saved = SavedMoodDrives();
        if (ImGui::MenuItem("Mood Drives Chapters", drives == saved ? (saved ? "on (saved)" : "off (saved)") : "this run only", drives))
        {
            _config->setBool("moodDrives", !drives);
            ProjectMSDLApplication::instance().UserConfiguration()->setBool("bogCouture.moodDrives", !drives); // the settings window agrees
            MoodDrivesChanged(!drives, false, "from the menu, this run");
        }
        if (ImGui::MenuItem(drives ? "  Save as Default: On at Launch" : "  Save as Default: Off at Launch", "", false, drives != saved))
        {
            bool ok = SaveMoodDrives(drives);
            Toast("MOOD", ok ? std::string("saved: chapters ") + (drives ? "on" : "off") + " from launch" : "could not save the settings file");
            MoodLog(std::string("mood drives chapters: ") + (drives ? "on" : "off") + " saved as the default" + (ok ? "" : " (FAILED)"));
        }
        if (ImGui::MenuItem("Next Chapter Now", KeyName("chapter_next").c_str(), false, _on)) DoAction("chapter_next", false);
        if (ImGui::MenuItem("Hold the Look", KeyName("look_hold").c_str(), _frozen)) DoAction("look_hold", false);
        if (ImGui::MenuItem("More Folds and Posts", KeyName("intensity_more").c_str())) DoAction("intensity_more", false);
        if (ImGui::MenuItem("Fewer Folds and Posts", KeyName("intensity_less").c_str())) DoAction("intensity_less", false);
        if (ImGui::MenuItem("What the Mood Detector Hears", KeyName("mood_show").c_str())) DoAction("mood_show", false);
        if (ImGui::MenuItem("Forget Tonight's Memory", KeyName("memory_reset").c_str())) DoAction("memory_reset", false);
        ImGui::EndMenu();
    }
    if (ImGui::MenuItem("Save This Combination", KeyName("save").c_str(), false, _on)) DoAction("save", false);
    if (ImGui::MenuItem("Save as a Look (the look editor)", KeyName("group_save").c_str(), false, _on)) DoAction("group_save", false);
    if (ImGui::MenuItem("Fire the Drop", KeyName("drop").c_str(), false, _on)) DoAction("drop", false);
    ImGui::EndMenu();
}

void MixerLab::DrawKeyCard()
{
    auto k = [&](const char* a) { return KeyNames(a); };
    struct Row
    {
        std::string keys, what;
    };
    std::vector<std::pair<std::string, std::vector<Row>>> left = {
        {"EVERYWHERE", {{k("lab"), "Mixer Lab on / off"},
                        {k("hud"), "panel on / off   (hold: peek)"},
                        {k("toasts"), "toasts on / off"},
                        {"Cmd+F", "fullscreen (" + k("fullscreen") + " too, outside the lab)"},
                        {k("audio_next"), "next audio input"},
                        {"Esc", "projectM's menu"}}},
        {"THE LAB: ONE ROW PER SLOT", {{k("source_prev") + "  " + k("source_next"), "SOURCE back / on"},
                                       {k("motion_prev") + "  " + k("motion_next"), "MOTION back / on"},
                                       {k("look_prev") + "  " + k("look_next"), "LOOK back / on"},
                                       {k("palette_prev") + "  " + k("palette_next"), "PALETTE back / on"},
                                       {"Shift + those", "jump past this family, or 5"},
                                       {k("geom_1") + " - " + k("geom_6"), "FOLDS 1-6 on / off"},
                                       {k("post_1") + " - " + k("post_3"), "POSTS 1-3 on / off"},
                                       {k("switch_next") + "  (" + k("switch_prev") + ")", "switch cursor: next (back)"},
                                       {k("switch_flip"), "flip the fold / post under it"}}},
        {"THE BACK LAYER (in the lab)", {{k("back_prev") + "  " + k("back_next"), "BACK back / on (first: none)"},
                                         {k("back_jump_prev") + "  " + k("back_jump_next"), "slogan boards / next family / none"},
                                         {k("backstyle_next") + "  (" + k("backstyle_prev") + ")", "BACK STYLE on (back)"},
                                         {k("back_swap"), "SWAP: still / drop / bar 1 / both"},
                                         {k("back_colour"), "BACK COLOUR: same / darker / compl. / faded"}}},
        {"TEMPO AND PHRASE (everywhere)", {{k("tempo_tap"), "tap the beat (4 taps; the first is beat 1)"},
                                           {k("tempo_auto"), "forget the taps: the audio's tempo"},
                                           {k("bar_one"), "bar 1 of the phrase now"},
                                           {k("beat_one"), "beat 1 of the bar now"},
                                           {k("nudge_earlier") + "  " + k("nudge_later"), "beats 10 ms earlier / later"},
                                           {k("beat_back") + "  " + k("beat_on"), "the count a beat back / on"},
                                           {k("tempo_halve") + "  " + k("tempo_double"), "half / double the tempo"},
                                           {k("gate") + "  " + k("gate_length"), "beat gate on / off, its length"}}},
        {"MOOD AND CHAPTERS", {{k("intensity_less") + "  " + k("intensity_more"), "fewer / more folds and posts"},
                               {k("look_hold"), "hold the look (tap; or hold the key down)"},
                               {k("chapter_next"), "next chapter now (on the bar)"},
                               {k("mood_show"), "what the mood detector hears"},
                               {k("memory_reset"), "forget tonight's memory (no repeats)"}}},
    };
    std::vector<std::pair<std::string, std::vector<Row>>> right = {
        {"PLAYING", {{k("random"), "random pick (from the set)"},
                     {k("encounter_now"), "an encounter now (mixer_encounters.txt)"},
                     {k("callback_now"), "a callback: someone from earlier, somewhere new"},
                     {k("auto"), "auto-cycle on / off"},
                     {k("auto_mode"), "auto-cycle: seconds / 1 2 4 drops / 8 bars / phrase"},
                     {k("drop"), "fire the drop"},
                     {k("save"), "save combination (saved_mixes.txt)"}}},
        {"LOOKS AND THE WALK (30 Nov)", {{k("look_editor"), "the look editor and browser (G: from the screen)"},
                                         {k("combo_back"), "PREVIOUS combination (it holds)"},
                                         {k("love"), "LOVE: into the look playing / Loved tonight"},
                                         {k("never"), "NEVER this source with this look"},
                                         {k("walk") + "  " + k("walk_next") + "  " + k("walk_stay"), "walk on / off, next look, stay here"},
                                         {k("key_card"), "this card on screen"}}},
        {"RANDOM ROWS (which rows a random pick changes)", {{k("random_row_next"), "highlight the next row (a toast says which)"},
                                                            {k("random_row_toggle"), "that row: changed by random / locked"},
                                                            {"click a title", "the same, in the panel ([L] = locked)"}}},
        {"GROUPS AND SETS", {{"Shift 1 - 9", "group 1-9 in / out of the set"},
                             {k("set_clear"), "clear the set (everything)"},
                             {k("group_solo_prev") + "  " + k("group_solo_next"), "solo previous / next group"},
                             {k("group_save"), "the look editor, from the screen"},
                             {k("group_add"), "add last-changed part to the group"},
                             {k("set_prev") + "  " + k("set_next"), "named set back / on"},
                             {k("set_save"), "save the set as a named set"}}},
        {"PLAYLIST (mixer_playlists.txt)", {{k("playlist"), "playlist on / off"},
                                            {k("playlist_prev") + "  " + k("playlist_next"), "previous / next entry (always)"},
                                            {k("playlist_restart"), "restart this entry"},
                                            {k("playlist_pick_prev") + "  " + k("playlist_pick_next"), "previous / next playlist"},
                                            {k("playlist_add"), "add the set on screen to the end"},
                                            {k("playlist_rule"), "this entry's rule: drops / time / until next"},
                                            {k("playlist_up") + "  " + k("playlist_down"), "move this entry earlier / later"},
                                            {k("playlist_remove"), "take this entry out (it plays on)"}}},
    };
    auto column = [&](const std::vector<std::pair<std::string, std::vector<Row>>>& sections) {
        for (auto& sec : sections)
        {
            ImGui::TextColored(ACCENT, "%s", sec.first.c_str());
            if (ImGui::BeginTable(sec.first.c_str(), 2, ImGuiTableFlags_SizingFixedFit))
            {
                for (auto& r : sec.second)
                {
                    ImGui::TableNextRow();
                    ImGui::TableSetColumnIndex(0);
                    ImGui::TextUnformatted(r.keys.c_str());
                    ImGui::TableSetColumnIndex(1);
                    ImGui::TextColored(DIM, "%s", r.what.c_str());
                }
                ImGui::EndTable();
            }
            ImGui::Spacing();
        }
    };
    if (ImGui::BeginTable("keycard", 2, ImGuiTableFlags_SizingStretchSame))
    {
        ImGui::TableNextRow();
        ImGui::TableSetColumnIndex(0);
        column(left);
        ImGui::TableSetColumnIndex(1);
        column(right);
        ImGui::EndTable();
    }
    ImGui::TextColored(DIM, "With groups on (the set), the slot keys step only through what the set allows. Mouse: click parts in the panel;\n"
                            "hover for what each is. A playlist entry is a named set, groups (A + B) or a pack preset, and moves on after a\n"
                            "time (4 min), a number of drops (8 drops), bars or phrases (8 bars, 2 phrases: on the phrase grid, landing on\n"
                            "bar 1) or only by the keys (until next). Keys are in keys.txt next to the settings file.");
}

std::vector<std::pair<std::string, std::string>> MixerLab::ShortcutHelp() const
{
    auto k = [&](const char* a) { return KeyNames(a); };
    return {
        {"Mixer Lab On/Off", k("lab")},
        {"Panel On/Off (hold: peek)", k("hud")},
        {"Toasts On/Off", k("toasts")},
        {"Toggle Fullscreen (not in the lab: there F is the palette)", k("fullscreen")},
        {"Next Audio Input Device", k("audio_next")},
        {"Lock / Next / Previous Preset (not in the lab)", k("lock") + " / " + k("next_preset") + " / " + k("prev_preset")},
        {"Mixer Lab: Source Back / On (Shift: jump)", k("source_prev") + " / " + k("source_next")},
        {"Mixer Lab: Motion Back / On (Shift: jump)", k("motion_prev") + " / " + k("motion_next")},
        {"Mixer Lab: Look Back / On (Shift: jump)", k("look_prev") + " / " + k("look_next")},
        {"Mixer Lab: Palette Back / On (Shift: jump)", k("palette_prev") + " / " + k("palette_next")},
        {"Mixer Lab: Folds 1-6 / Posts 1-3", k("geom_1") + "-" + k("geom_6") + " / " + k("post_1") + "-" + k("post_3")},
        {"Mixer Lab: Switch Cursor / Flip", k("switch_next") + " (" + k("switch_prev") + ") / " + k("switch_flip")},
        {"Mixer Lab: Back Layer Back / On (Shift: jump)", k("back_prev") + " / " + k("back_next")},
        {"Mixer Lab: Back Style On / Back", k("backstyle_next") + " / " + k("backstyle_prev")},
        {"Mixer Lab: Back Swap / Back Colour (round)", k("back_swap") + " / " + k("back_colour")},
        {"Mixer Lab: Random / Auto-Cycle / Drop / Save", k("random") + " / " + k("auto") + " / " + k("drop") + " / " + k("save")},
        {"Mixer Lab: Encounter Now / Callback Now", k("encounter_now") + " / " + k("callback_now")},
        {"Mixer Lab: Random Rows: Next Row / Lock or Unlock It", k("random_row_next") + " / " + k("random_row_toggle")},
        {"Mixer Lab: Auto-Cycle Every Few Seconds / Every Drop / 2 / 4 Drops / 8 Bars / Phrase", k("auto_mode")},
        {"Tempo: Tap (4 taps) / Back to the Audio", k("tempo_tap") + " / " + k("tempo_auto")},
        {"Tempo: Bar 1 of the Phrase Now / Beat 1 of the Bar Now", k("bar_one") + " / " + k("beat_one")},
        {"Tempo: Beats 10 ms Earlier / Later", k("nudge_earlier") + " / " + k("nudge_later")},
        {"Tempo: The Count a Beat Back / On", k("beat_back") + " / " + k("beat_on")},
        {"Tempo: Half / Double", k("tempo_halve") + " / " + k("tempo_double")},
        {"Beat Gate: On/Off / Length (short, medium, long)", k("gate") + " / " + k("gate_length")},
        {"Mood: Fewer / More Folds and Posts", k("intensity_less") + " / " + k("intensity_more")},
        {"Mood: Hold the Look / Next Chapter", k("look_hold") + " / " + k("chapter_next")},
        {"Mood: What It Hears / Forget Tonight's Memory", k("mood_show") + " / " + k("memory_reset")},
        {"Mixer Lab: Group 1-9 In/Out of the Set, Clear", "Shift 1-9, " + k("set_clear")},
        {"Mixer Lab: Solo Previous / Next Group", k("group_solo_prev") + " / " + k("group_solo_next")},
        {"Mixer Lab: New Look from the Screen / Add Part to Group", k("group_save") + " / " + k("group_add")},
        {"Looks: Editor and Browser / Previous / Love / Never", k("look_editor") + " / " + k("combo_back") + " / " + k("love") + " / " + k("never")},
        {"Looks: The Walk On/Off / Next Look / Stay Here", k("walk") + " / " + k("walk_next") + " / " + k("walk_stay")},
        {"The Key Card on Screen", k("key_card")},
        {"Mixer Lab: Named Set Back / On / Save", k("set_prev") + " / " + k("set_next") + " / " + k("set_save")},
        {"Playlist: On/Off, Previous / Next Entry, Restart Entry", k("playlist") + ", " + k("playlist_prev") + " / " + k("playlist_next") + ", " + k("playlist_restart")},
        {"Playlist: Previous / Next Playlist", k("playlist_pick_prev") + " / " + k("playlist_pick_next")},
        {"Playlist: Add the Set on Screen / This Entry's Rule", k("playlist_add") + " / " + k("playlist_rule")},
        {"Playlist: Move This Entry Earlier / Later / Take It Out", k("playlist_up") + " / " + k("playlist_down") + " / " + k("playlist_remove")}};
}

// the phone remote and designer, the lab's side (app/REMOTE.txt)
#include "MixerLabRemote.inc"
