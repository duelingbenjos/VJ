#pragma once
// Bog Couture: the mood of the music, from the audio input, for Bog Couture.app (and its offline test, app/mood_test).
// No libraries. Like BeatTracker it hears the same audio as projectM: a short spectrum (2048 samples, every 512) gives
// five band levels, kick / snare / hat onsets, how noisy the top end is and where the sound's weight sits. Once a
// second those go into a rolling window (40 s by default) and the window is read as one of five moods:
//
//     dark      bass-heavy, dense kicks: the low end carries it
//     bright    harsh: hats, noise and distortion up top
//     sparse    a breakdown or an ambient stretch: quiet against the night so far, few hits
//     chaotic   irregular hits, the tempo will not settle (breakcore, a messy blend)
//     driving   steady and full: the beat locked, everything going
//
// Levels are judged against the night so far (the loudest tenth of the last ten minutes), so the input gain does not
// matter. It also hears DJ changeovers: a gap (a second and a half of near silence, then music), a tempo jump that holds,
// or a sustained shift in the sound and its level (another DJ's records and mixer). And breakdowns, over a few seconds:
// the bass out, the kicks gone.
//
// ChapterDirector turns the reads into chapters, with brakes: a new mood must hold (40 s), a chapter stays at least
// 4.5 min (unless a changeover), a switch lands on bar 1 of the phrase when the phrase grid has been agreeing with the
// drops (else on a 4-bar line, a bar or a beat), and a breakdown inside a chapter is a calm stretch, not a new chapter.
//
// Threads: Feed() from the audio callback; Update() and the director from the render thread. One mutex.
#include "BeatTracker.h"

#include <cstdint>
#include <deque>
#include <mutex>
#include <string>
#include <vector>

namespace BogCouture {

/// The values the read also judges against the night (MoodRead::rel)
enum { kRel = 7 };

enum Mood
{
    kMoodNone = -1,
    kMoodDark = 0,
    kMoodBright,
    kMoodSparse,
    kMoodChaotic,
    kMoodDriving,
    kMoods
};

/// "dark", "bright", "sparse", "chaotic", "driving" ("-" for none).
const char* MoodName(int mood);

/// The mood a word names (also heavy = dark, harsh = bright, breakdown / calm = sparse, breakcore = chaotic,
/// steady = driving), or kMoodNone.
int MoodFromName(const std::string& name);

/// What the window says (MoodDetector::Update).
struct MoodFeatures
{
    double loudDb{-100};        //!< the window's level (dB, full scale = 0)
    double loudRel{0};          //!< against the night so far (dB, 0 = as loud as the loudest tenth)
    double bass{0}, low{0}, mid{0}, high{0}, air{0}; //!< each band's share of the level (dB): 30-150, 150-500, 500-2.5k, 2.5-8k, 8-16k Hz
    double kicks{0}, snares{0}, hats{0};             //!< onsets a second
    double noise{0};            //!< 0..1: how flat (noise-like) 3-12 kHz is
    double centroid{0};         //!< Hz: where the sound's weight sits
    double lockFrac{0};         //!< the share of the window the beat tracker held the beat
    double bpm{0}, bpmSpread{0};//!< its median tempo, and how far it wandered (BPM, between the quartiles)
    double irregular{0};        //!< 0..1: how badly the kicks and snares sit on a sixteenth-note grid
};

struct MoodRead
{
    bool warm{false};           //!< a window's worth heard (else mood is kMoodNone)
    int mood{kMoodNone};        //!< the mood now (steadied: another must lead for a few seconds to take over)
    double confidence{0};       //!< 0..1: how clearly it leads (under 0.5: another scores higher, see rising)
    int rising{kMoodNone};      //!< another mood leading now, not yet for long enough to take over (kMoodNone: none)
    double scores[kMoods]{};    //!< every mood's score, 0..1
    MoodFeatures f;
    double rel[kRel]{};         //!< against the last 20 minutes (0 = their median): tilt (bass over top), kicks, snares,
                                //!< hats, noise, irregularity, hits
    bool breakdown{false};      //!< over the last few seconds: the bass is out and the kicks are gone
    bool silent{false};         //!< near silence now
    // since the last Update
    bool changeover{false};     //!< a DJ changeover was heard
    std::string changeoverWhy;  //!< "gap of 3.2 s", "tempo 165 -> 174", "the sound changed (...)"
    int changeovers{0};         //!< since the start
    double shift{0};            //!< how far the last 90 s sound from the 4 minutes before (the third changeover test)
    double audioTime{0};
};

class MoodDetector
{
public:
    explicit MoodDetector(double sampleRate = 44100.0);

    /// Audio in (interleaved floats). Called from the audio callback.
    void Feed(const float* samples, unsigned frames, int channels, double now);

    /// The read now. `tempo` is the beat clock (BeatTracker::Read) for the tempo's steadiness. Once a frame.
    MoodRead Update(double now, const TempoState& tempo);

    /// The rolling window, in seconds (20-120; default 40).
    void SetWindow(double seconds);

    /// Forget everything heard (the next read waits for a new window).
    void Reset();

    /// Lines for the log (changeovers, breakdowns), since the last call.
    std::vector<std::string> TakeLog();

private:
    struct Second
    {
        double t;
        double p[5], total;        // band powers, total
        double loud;               // dB
        int kicks, snares, hats;
        double noise, centroid;
        double bpm;
        bool locked;
        double irregular;          // -1: not enough hits to say
    };
    void Frame();
    void EndSecond();
    void Window();
    void Changeovers();
    void Log(const std::string& s);
    double Pct(const std::vector<double>& v, double q) const;

    std::mutex _m;
    double _sr;
    int _n{2048}, _hop{512};
    double _frameRate;
    std::vector<float> _win;
    int _winPos{0}, _sinceHop{0};
    int64_t _samples{0};
    std::vector<float> _hann, _re, _im;
    std::vector<int> _bitrev;
    int _bin[6]{};                 // band edges (bins)
    int _odet[3][2]{};             // onset bands (bins): kick, snare, hat
    int _noiseBins[2]{};

    // onsets
    std::deque<float> _flux[3];
    double _fluxMean[3]{};             // the last frame's rise (dB)
    int64_t _lastOnset[3]{-1000, -1000, -1000};
    int64_t _frames{0};
    std::deque<double> _hits;      // kick and snare onset times (audio s), last 60 s

    // this second
    double _acc[5]{}, _accTotal{0}, _accNoise{0}, _accCentroid{0}, _accCw{0};
    int _accFrames{0}, _accOn[3]{};
    double _secondStart{0};

    // tempo, from the render thread
    double _tBpm{0};
    bool _tLocked{false};

    std::deque<Second> _secs;      // the last 20 minutes
    struct Snap
    {
        double t;
        double v[kRel];
        bool music;
    };
    std::deque<Snap> _snaps;       // the window's values, once a second, for the last 20 minutes
    double _window{40.0};

    // results
    MoodRead _read;
    int _held{kMoodNone};
    double _leadSince{-1};
    int _leader{kMoodNone};

    // breakdowns, silence and changeovers
    bool _breakdown{false};
    double _silentSince{-1};
    bool _gap{false};
    double _gapStart{0};
    double _lastChangeover{-1000};
    bool _pendingChange{false};
    std::string _pendingWhy;
    int _changeovers{0};
    double _shiftSince{-1};
    double _musicSince{-1};

    std::deque<std::string> _log;
};

/// How a chapter switch is meant to land (on the beat clock).
enum Landing
{
    kLandNow = 0,
    kLandBeat,
    kLandBar,
    kLandFourBars,
    kLandPhrase
};

const char* LandingName(int landing);

struct DirectorConfig
{
    double holdSeconds{40};     //!< a new mood must hold this long
    double sparseHold{90};      //!< ... a sparse one this long (a breakdown is not a chapter)
    double minChapter{270};     //!< a chapter stays at least this long (a changeover may cut it short)
    double maxChapter{600};     //!< after this long, a new chapter of the same mood (0: never)
};

/// What the director decided on this tick.
struct DirectorEvent
{
    enum Kind
    {
        kNone = 0,
        kSwitch,                //!< a new chapter: mood (from what), why, landed how
        kCalmOn,                //!< a breakdown inside the chapter: hold a calm look
        kCalmOff                //!< the breakdown is over (the drop)
    };
    int kind{kNone};
    int mood{kMoodNone};
    int from{kMoodNone};
    bool changeover{false};
    bool byHand{false};
    std::string why;            //!< "mood dark held 46 s", "changeover: gap of 3.1 s", "8:00 in the chapter", "by hand"
    std::string landed;         //!< "bar 1/16, beat 1 (phrase)", "bar 6, beat 1 (bar; phrase grid unsure)"
};

class ChapterDirector
{
public:
    DirectorConfig config;

    /// One tick (every frame). `next` = the next-chapter key was pressed.
    DirectorEvent Tick(double now, const MoodRead& read, const TempoState& tempo, bool next = false);

    void Reset();

    int ChapterMood() const { return _mood; }
    double ChapterStart() const { return _start; }
    int Chapters() const { return _chapters; }
    bool Calm() const { return _calm; }
    bool Pending() const { return _pending; }
    int PendingMood() const { return _pendingMood; }
    int Candidate() const { return _cand; }
    double CandidateSince() const { return _candSince; }

    /// How a switch would land now (the beat clock and how well its phrase grid has agreed with the drops).
    static int Grade(const TempoState& t, bool changeover);

private:
    int _mood{kMoodNone};
    double _start{0};
    int _chapters{0};
    int _cand{kMoodNone};
    double _candSince{0}, _candSeen{0};
    double _offSince{-1};
    bool _calm{false};
    bool _pending{false};
    int _pendingMood{kMoodNone};
    bool _pendingChange{false}, _pendingHand{false};
    std::string _pendingWhy;
    double _pendingAt{0};
    int _grade{kLandNow};
};

/// The app's one mood detector: the audio callback feeds it, MixerLab reads it every frame (defined in MixerLab.cpp).
MoodDetector& AppMood();

} // namespace BogCouture
