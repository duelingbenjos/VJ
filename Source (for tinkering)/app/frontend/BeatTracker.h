#pragma once
// Bog Couture: tempo, beat, bar and phrase from the audio input, for Bog Couture.app (and its offline test,
// app/tempo_test). No libraries: our own spectral-flux onsets, a comb over the onsets' autocorrelation for the tempo,
// a phase histogram for where the beats fall, and a beat clock that is steered towards them (so it keeps counting
// through breakdowns, and never jumps back). Bars are 4 beats, phrases 16 bars. Bar 1 of the phrase is put on each
// drop the tracker hears itself (the bass coming back after at least a couple of bars without it, or the music
// starting after silence), as the tunes this is for drop on bar 1 of a 16-bar phrase.
//
// Threads: Feed() is called from the audio callback; Read() and the performer's controls (Tap, BarOne, ...) from the
// render thread. Everything is under one mutex; Feed's work is a few small FFTs per call and, four times a second, a
// comb over 10 s of onsets (well under a millisecond).
//
// Times: Feed and the controls take the wall clock (seconds, any origin, the same for all calls). The tracker counts
// audio in samples and maps that onto the wall clock from when each block arrives.

#include <cstdint>
#include <deque>
#include <mutex>
#include <string>
#include <vector>

namespace BogCouture {

/// What the beat clock says at one moment (BeatTracker::Read).
struct TempoState
{
    bool heard{false};          //!< any audio yet
    bool locked{false};         //!< the tempo is being heard now (else the clock runs on, from the last tempo)
    bool everLocked{false};     //!< a tempo has been found since the start (else bpm is the default, 174)
    bool manual{false};         //!< the tempo came from taps (the audio still steers the phase)
    double bpm{0};              //!< beats a minute (the clock's tempo)
    double confidence{0};       //!< 0..1: how clearly the beat is heard
    double beats{0};            //!< the beat clock: beats counted since the start (continuous)
    long beat{0};               //!< floor(beats)
    double phase{0};            //!< 0..1 within the beat
    int beatInBar{0};           //!< 0..3 (beat 1 = 0)
    int barInPhrase{0};         //!< 0..15 (bar 1 = 0)
    double barPos{0};           //!< 0..4: beats into the bar
    double phrasePos{0};        //!< 0..16: bars into the phrase
    long bars{0};               //!< bars since the phrase anchor (bar 1 of the phrase = a multiple of 16)
    long phrases{0};            //!< phrases since the phrase anchor
    // since the last Read
    int beatsCrossed{0};        //!< beats that started
    bool beatStart{false};      //!< a beat started
    bool barStart{false};       //!< a bar started
    bool phraseStart{false};    //!< a phrase started (bar 1, beat 1)
    bool anchored{false};       //!< the phrase was put on a drop (or by a key)
    int drops{0};               //!< drops the tracker has heard since the start
    double offsetMs{0};         //!< the performer's nudge (+ = the beats show earlier)
    int octave{0};              //!< halve / double: -1, 0, +1
    int taps{0};                //!< taps in the tap run going on (0: none)
    // how far the phrase grid can be trusted: of the last few drops (and music starts) after the first, the share that
    // landed where the count already had bar 1 of the phrase (phraseTrust), or at least a bar line (barTrust)
    double phraseTrust{0};
    double barTrust{0};
    int anchorsJudged{0};       //!< how many drops that is (0..6)
};

class BeatTracker
{
public:
    explicit BeatTracker(double sampleRate = 44100.0);

    /// Audio in (interleaved floats, any number of channels). `now` = the wall clock when the block arrived.
    void Feed(const float* samples, unsigned frames, int channels, double now);

    /// The beat clock at wall time `now` (call once a frame: the start flags are since the last call).
    TempoState Read(double now);

    // The performer's controls (wall time of the key press).
    int Tap(double now);              //!< returns the taps in this run (4 or more set the tempo)
    void BarOne(double now);          //!< the nearest beat is bar 1, beat 1 of the phrase
    void BeatOne(double now);         //!< the nearest beat is beat 1 of its bar (the bar keeps its number)
    void Nudge(double seconds);       //!< + = the beats show earlier
    void ShiftBeat(int beats);        //!< the beat count: +1 = the beat now is one later in the bar
    void Halve();
    void Double();
    void Auto();                      //!< forget the taps (and the halve / double)

    void SetRange(double lowBpm);     //!< tempos are folded into [low, 2 low) (default 120: 120-240, so 87 -> 174)
    void SetDefaultOffset(double seconds) { std::lock_guard<std::mutex> l(_m); _lookahead = seconds; }

    /// Lines for the log (drops, anchors, tempo changes, lock), since the last call.
    std::vector<std::string> TakeLog();

    // ---- for the offline test
    struct Debug
    {
        double audioTime, coarseBpm, comb, sharp, confidence, bassDb, refDb;
        bool inBreak;
    };
    Debug DebugNow();

private:
    void Frame();                         // one analysis frame (hop) from _win
    void Coarse();                        // the tempo: a comb over the onsets' autocorrelation
    void Fine();                          // the exact period, the phase, and steering the clock
    void Drops();                         // the bass coming back after a break
    void Anchor(double audioTime, const char* why, bool onTheBeat = false);
    double ClockAt(double audioTime) const;   // the beat clock at an audio time (no flags)
    double AudioTime(double wallNow) const;
    double FoldLow() const;
    void Log(const std::string& s);
    double Lag(double bpm) const { return 60.0 * _frameRate / bpm; }

    std::mutex _m;
    double _sr;
    int _n{1024}, _hop{256};
    double _frameRate;
    std::vector<float> _win;              // the last _n samples (mono), a ring
    int _winPos{0};
    int _sinceHop{0};
    int64_t _samples{0};                  // samples taken in
    int64_t _frames{0};                   // analysis frames done
    int64_t _segmentStart{0};             // the frame the music started or the bass came back (the tempo is heard from there)
    std::vector<float> _hann, _re, _im, _logMag, _prevLogMag;
    std::vector<int> _bitrev;

    // onsets (one a frame), rings of _cap frames
    int _cap;
    std::vector<float> _onAll, _onLM, _bassFlux, _rawAll, _rawLM;
    double _meanAll{0}, _meanLM{0};

    // tempo
    double _bpm{174.0};                   // the tempo the clock follows
    double _coarseBpm{0};
    double _fineBpm{0};
    double _steadyBpm{0};
    double _tempoTarget{0};               // the comb's tempo (the clock eases towards it)
    double _combNow{0}, _combBest{0};     // the comb at the clock's tempo, and at its best
    double _sharp{0};                     // how much the onsets pile up in one place in the beat                 // the tempo over the last 10 s or so (for breakdowns)
    double _conf{0};                      // smoothed confidence
    double _confRaw{0};
    double _challenger{0};
    double _tempoSince{0};                // audio time the tempo was first found or last changed
    int _challengeCount{0};
    bool _locked{false}, _everLocked{false};
    double _lockSince{-1}, _unlockSince{-1};
    double _lowBpm{120.0};
    int _octave{0};
    bool _manual{false};
    double _manualBpm{0};
    std::vector<double> _taps;            // audio times of the taps in this run

    // the clock: beats at audio time _clockT, period _clockP (seconds a beat)
    double _clockT{0}, _clockB{0}, _clockP{60.0 / 174.0};
    int _farCount{0};
    long _anchor{0};                      // the beat index of a phrase start (bar 1 beat 1)
    bool _anchorSet{false};
    std::deque<int> _agree;               // the last drops: 2 = on bar 1 of the phrase, 1 = on a bar line, 0 = neither
    double _pendingAnchor{-1};            // a drop heard before the tempo was: its audio time
    std::string _pendingWhy;

    // read side
    double _lastReadB{-1e9};
    bool _readStarted{false};
    bool _anchoredFlag{false};
    double _lookahead{0};                 // seconds: + = show the beats earlier
    double _wallOffset{0};                // wall - audio
    bool _wallOffsetSet{false};

    // drops
    double _bassS{-100}, _ref{-100}, _refAtBreak{-100}, _levelS{-100}, _breakLevel{-100};
    bool _inBreak{false};
    double _lowSince{-1}, _breakStart{-1};
    bool _silent{true};
    double _silentSince{0};
    int _drops{0};
    double _lastDrop{-100};

    std::deque<std::string> _log;
};

/// The app's one beat tracker: the audio callback feeds it, MixerLab reads it every frame (defined in MixerLab.cpp).
BeatTracker& AppTempo();

/// The clock the app gives the tracker (seconds, steady; defined in MixerLab.cpp).
double TempoClock();

} // namespace BogCouture
