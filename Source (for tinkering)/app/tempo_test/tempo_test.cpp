// Offline test of the app's beat tracker (frontend/BeatTracker.cpp), on real audio or on synthetic tunes whose beats,
// bars and phrases are known. Build and run with app/tempo_test/run.sh (see there and README.txt).
//
//   tempo_test --synth <bpm> [--style dnb|halftime|gabba] [--start-bar N] [--seconds S]   synthetic, scored against the truth
//   tempo_test --raw [--rate 44100] [--name X] < f32le-stereo                            real audio, scored against an
//                                                                                         offline (whole-track) tempo
// The audio is fed in blocks of 735 samples (60 fps, as SDL hands it over), the clock read 60 times a second.
#include "../frontend/BeatTracker.h"

#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <random>
#include <string>
#include <vector>

using BogCouture::BeatTracker;
using BogCouture::TempoState;

namespace {

const double kPi = 3.14159265358979323846;

struct Beat
{
    double t;
    int beatInBar, barInPhrase;
    long bars;
};

struct Run
{
    std::vector<Beat> beats;                 // the beats the tracker counted (time = when its clock crossed)
    std::vector<std::pair<double, double>> bpm;  // (time, bpm) once a second
    std::vector<std::pair<double, int>> lock;    // (time, locked)
    std::vector<std::string> log;
};

bool g_debug = false;
std::vector<double> g_refOnsets; // the reference's onsets, 100 a second

Run Track(const std::vector<float>& stereo, double sr, bool verbose)
{
    BeatTracker tr(sr);
    Run r;
    const unsigned block = static_cast<unsigned>(std::lround(sr / 60.0));
    size_t frames = stereo.size() / 2;
    double nextSec = 1.0;
    for (size_t at = 0; at < frames; at += block)
    {
        unsigned n = static_cast<unsigned>(std::min<size_t>(block, frames - at));
        double now = static_cast<double>(at + n) / sr;   // the wall clock = audio time (no latency)
        tr.Feed(&stereo[at * 2], n, 2, now);
        TempoState st = tr.Read(now);
        if (st.beatStart)
        {
            double tb = now - st.phase * 60.0 / st.bpm;  // when the clock crossed the beat
            r.beats.push_back({tb, st.beatInBar, st.barInPhrase, st.bars});
        }
        if (now >= nextSec)
        {
            if (g_debug)
            {
                auto d = tr.DebugNow();
                printf("    %6.1f s  clock %6.2f  coarse %6.2f  comb %.2f sharp %.2f conf %.2f  %s  bass %5.1f dB ref %5.1f%s  bar %2d.%d\n", now, st.bpm,
                       d.coarseBpm, d.comb, d.sharp, d.confidence, st.locked ? "L" : "-", d.bassDb, d.refDb, d.inBreak ? " BREAK" : "",
                       st.barInPhrase + 1, st.beatInBar + 1);
            }
            r.bpm.push_back({now, st.everLocked ? st.bpm : 0.0});
            r.lock.push_back({now, st.locked ? 1 : 0});
            nextSec += 1.0;
        }
        for (auto& s : tr.TakeLog())
        {
            r.log.push_back(s);
            if (verbose) printf("  %s\n", s.c_str());
        }
    }
    return r;
}

// ------------------------------------------------------------------------------------------ synthetic tunes

struct Synth
{
    std::vector<float> audio;
    std::vector<double> beatTimes;   // every true beat
    double t0;                       // time of the true phrase start (bar 1 beat 1) at or before the audio starts
    double period;
    std::vector<double> dropTimes;
};

Synth MakeSynth(double bpm, const std::string& style, int startBar, double seconds, unsigned seed)
{
    const double sr = 44100;
    Synth s;
    s.period = 60.0 / bpm;
    double bar = 4 * s.period;
    // arrangement in bars from the phrase grid's start: 0-31 drums+bass, 32-47 breakdown (pads), 48-79 drums+bass,
    // 80-95 breakdown with a riser, 96- drums+bass. The audio starts at startBar.
    auto section = [&](double barNo) {
        int b = static_cast<int>(std::floor(barNo));
        if (b >= 32 && b < 48) return 1;
        if (b >= 80 && b < 96) return 2;
        return 0;
    };
    double offset = startBar * bar;           // audio time 0 = grid time offset
    s.t0 = -offset;
    size_t n = static_cast<size_t>(seconds * sr);
    std::vector<double> mono(n, 0.0);
    std::mt19937 rng(seed);
    std::normal_distribution<double> noise(0, 1);
    auto add = [&](double t, auto fn, double len) {
        long i0 = static_cast<long>(std::floor((t) * sr));
        long i1 = i0 + static_cast<long>(len * sr);
        for (long i = std::max(0L, i0); i < std::min<long>(i1, static_cast<long>(n)); i++)
        {
            double u = i / sr - t;
            if (u >= 0) mono[i] += fn(u);
        }
    };
    double tGrid = 0;
    int beatNo = 0;
    std::uniform_real_distribution<double> uni(0, 1);
    while (tGrid - offset < seconds)
    {
        double barNo = beatNo / 4.0;
        int sec = section(barNo);
        int inBar = beatNo % 4;
        double ta = tGrid - offset;
        if (ta >= 0) s.beatTimes.push_back(ta);
        if (beatNo % 4 == 0 && (beatNo / 4) % 16 == 0 && ta >= 0 && (beatNo / 4 == 48 || beatNo / 4 == 96)) s.dropTimes.push_back(ta);
        if (sec == 0)
        {
            auto kick = [&](double t) {
                add(t, [&](double u) {
                    double f = 45 + 80 * std::exp(-u / 0.03);
                    double ph = 2 * kPi * (45 * u + 80 * 0.03 * (1 - std::exp(-u / 0.03)));
                    (void)f;
                    double v = std::sin(ph) * std::exp(-u / 0.18);
                    return style == "gabba" ? 0.9 * std::tanh(3.0 * v) : 0.8 * v;
                }, 0.6);
            };
            auto snare = [&](double t, double amp) {
                add(t, [&, amp](double u) { return amp * (0.6 * noise(rng) * std::exp(-u / 0.07) + 0.4 * std::sin(2 * kPi * 190 * u) * std::exp(-u / 0.05)); }, 0.3);
            };
            if (style == "gabba")
            {
                kick(ta);
            }
            else if (style == "halftime")
            {
                if (inBar == 0) kick(ta);
                if (inBar == 2) snare(ta, 0.55);
                if (inBar == 3 && uni(rng) < 0.5) kick(ta + 0.5 * s.period);
            }
            else
            {
                if (inBar == 0) kick(ta);
                if (inBar == 2) kick(ta + 0.5 * s.period);
                if (inBar == 1 || inBar == 3) snare(ta, 0.5);
                if (uni(rng) < 0.25) snare(ta + 0.75 * s.period, 0.15); // ghost notes
            }
            for (int h = 0; h < 2; h++)
            {
                double th = ta + h * 0.5 * s.period;
                add(th, [&](double u) { return 0.12 * noise(rng) * std::exp(-u / 0.015) * (u < 0.002 ? u / 0.002 : 1.0); }, 0.08);
            }
            // sub bass under the beat
            add(ta, [&](double u) { return 0.25 * std::sin(2 * kPi * 52 * u) * std::min(1.0, u / 0.02); }, s.period);
        }
        else
        {
            // pads (and in the second breakdown a riser of noise and a snare roll in its last 2 bars)
            add(ta, [&](double u) {
                double tt = ta + u;
                return 0.06 * (std::sin(2 * kPi * 220 * tt) + std::sin(2 * kPi * 277.2 * tt) + std::sin(2 * kPi * 329.6 * tt));
            }, s.period);
            if (sec == 2)
            {
                double prog = (barNo - 80) / 16.0;
                add(ta, [&, prog](double u) { return 0.05 * prog * noise(rng); }, s.period);
                if (barNo >= 94)
                {
                    for (int q = 0; q < 4; q++)
                        add(ta + q * 0.25 * s.period, [&](double u) { return 0.3 * noise(rng) * std::exp(-u / 0.04); }, 0.1);
                }
            }
        }
        tGrid += s.period;
        beatNo++;
    }
    s.audio.resize(n * 2);
    for (size_t i = 0; i < n; i++)
    {
        float v = static_cast<float>(std::max(-1.0, std::min(1.0, 0.7 * mono[i])));
        s.audio[2 * i] = s.audio[2 * i + 1] = v;
    }
    return s;
}

void ScoreSynth(const Synth& s, const Run& r, double bpm)
{
    // tempo
    int ok = 0, total = 0;
    double firstLock = -1;
    for (auto& p : r.bpm)
    {
        if (p.second > 0 && firstLock < 0) firstLock = p.first;
        if (p.first < 8) continue;
        total++;
        if (std::fabs(p.second - bpm) < 0.5) ok++;
    }
    // beats: each counted beat against the nearest true beat; and the bar / phrase labels against the truth
    std::vector<double> err;
    int labelled = 0, rightBeat = 0, rightBar = 0, afterDrop = 0, rightAfterDrop = 0;
    double firstDrop = s.dropTimes.empty() ? 1e9 : s.dropTimes[0];
    for (auto& b : r.beats)
    {
        if (b.t < 10) continue;
        double k = (b.t - s.t0) / s.period;
        long kn = std::lround(k);
        double e = (k - kn) * s.period * 1000.0;
        err.push_back(e);
        long inPhrase = ((kn % 64) + 64) % 64;
        labelled++;
        bool beatOk = b.beatInBar == inPhrase % 4, barOk = b.barInPhrase == inPhrase / 4;
        rightBeat += beatOk;
        rightBar += beatOk && barOk;
        if (b.t > firstDrop + 1.0)
        {
            afterDrop++;
            rightAfterDrop += beatOk && barOk;
        }
    }
    std::vector<double> ae;
    for (double e : err) ae.push_back(std::fabs(e));
    std::sort(ae.begin(), ae.end());
    double mean = 0;
    for (double e : err) mean += e;
    mean /= std::max<size_t>(1, err.size());
    printf("  tempo within 0.5 BPM: %d/%d s (first tempo at %.1f s); beats: median |error| %.1f ms, 90%% %.1f ms, mean %+.1f ms\n",
           ok, total, firstLock, ae.empty() ? -1 : ae[ae.size() / 2], ae.empty() ? -1 : ae[ae.size() * 9 / 10], mean);
    printf("  beat in bar right %d/%d, beat+bar in phrase right %d/%d; after the first drop (%.1f s): %d/%d\n", rightBeat,
           labelled, rightBar, labelled, firstDrop, rightAfterDrop, afterDrop);
}

// ------------------------------------------------------------------------------------------ real audio: an offline reference

struct Ref
{
    double t, bpm, strength, phaseT; // centre time, tempo, how clear, a beat time near the centre
};

// The reference: for every 5 s, the tempo of the 30 s around it from the whole track at once (looking ahead, no
// clock, 0.02 BPM steps), from its own onsets (band energy rises, 100 frames a second, not the tracker's flux).
std::vector<Ref> Reference(const std::vector<float>& stereo, double sr, double lo)
{
    const int hop = static_cast<int>(sr / 100);
    size_t frames = stereo.size() / 2;
    int nf = static_cast<int>(frames / hop);
    // band energies with one-pole filters: low < 150 Hz, mid 150-3000 Hz
    std::vector<double> low(nf), mid(nf);
    double a1 = std::exp(-2 * kPi * 150 / sr), a2 = std::exp(-2 * kPi * 3000 / sr);
    double l1 = 0, l2 = 0, el = 0, em = 0;
    for (size_t i = 0; i < frames; i++)
    {
        double x = 0.5 * (stereo[2 * i] + stereo[2 * i + 1]);
        l1 = a1 * l1 + (1 - a1) * x;
        l2 = a2 * l2 + (1 - a2) * x;
        el += l1 * l1;
        em += (l2 - l1) * (l2 - l1);
        if ((i + 1) % hop == 0)
        {
            int f = static_cast<int>(i / hop);
            if (f < nf)
            {
                low[f] = std::log(1e-9 + el / hop);
                mid[f] = std::log(1e-9 + em / hop);
            }
            el = em = 0;
        }
    }
    std::vector<double> on(nf, 0.0);
    for (int f = 1; f < nf; f++) on[f] = std::max(0.0, low[f] - low[f - 1]) + std::max(0.0, mid[f] - mid[f - 1]);
    g_refOnsets = on;
    std::vector<Ref> out;
    const double fr = 100.0;
    for (double c = 15; c < nf / fr - 15; c += 5)
    {
        int f0 = static_cast<int>((c - 15) * fr), f1 = static_cast<int>((c + 15) * fr);
        double sum = 0;
        for (int f = f0; f < f1; f++) sum += on[f];
        double best = -1, bb = 0, bphase = 0;
        auto eval = [&](double b) {
            double om = 2 * kPi * b / 60.0;
            std::complex<double> z1 = 0, z2 = 0;
            std::complex<double> r1 = std::polar(1.0, -om * f0 / fr), d1 = std::polar(1.0, -om / fr);
            std::complex<double> r2 = r1 * r1, d2 = d1 * d1;
            for (int f = f0; f < f1; f++)
            {
                z1 += on[f] * r1;
                z2 += on[f] * r2;
                r1 *= d1;
                r2 *= d2;
            }
            double m = std::abs(z1) + 0.5 * std::abs(z2);
            if (m > best)
            {
                best = m;
                bb = b;
                bphase = std::arg(z1);
            }
        };
        for (double b = lo; b < 2 * lo; b += 0.25) eval(b);
        // The phasor alone likes 3:2 (a triplet or dotted riff): of the tempo and its 2:3, 3:2, 3:4 and 4:3, keep the
        // one whose bars (4 and 8 beats) repeat best.
        auto acLag = [&](double secs) {
            double L = secs * fr;
            int li = static_cast<int>(L);
            double fl = L - li, a = 0, b2 = 0;
            for (int f = f0 + li + 1; f < f1; f++)
            {
                a += on[f] * on[f - li];
                b2 += on[f] * on[f - li - 1];
            }
            return (a * (1 - fl) + b2 * fl);
        };
        double cand[5] = {bb, bb * 2 / 3, bb * 1.5, bb * 0.75, bb * 4 / 3}, pick = bb, pickScore = -1e300;
        for (double c2 : cand)
        {
            while (c2 < lo) c2 *= 2;
            while (c2 >= 2 * lo) c2 /= 2;
            double p2 = 60.0 / c2;
            double sc2 = acLag(4 * p2) + acLag(8 * p2) + 0.5 * acLag(2 * p2);
            if (sc2 > pickScore)
            {
                pickScore = sc2;
                pick = c2;
            }
        }
        best = -1;
        for (double b = pick - 0.5; b <= pick + 0.5; b += 0.02) eval(b);
        double p = 60.0 / bb;
        double tau = -bphase / (2 * kPi * bb / 60.0); // beats at tau + k p
        double k = std::round((c - tau) / p);
        out.push_back({c, bb, sum > 0 ? best / sum : 0, tau + k * p});
    }
    return out;
}

void ScoreReal(const Run& r, const std::vector<Ref>& ref, const std::string& name)
{
    int n = 0, w05 = 0, w1 = 0, w2pc = 0, octave = 0, lockedSecs = 0, total = 0;
    for (auto& p : r.bpm)
    {
        total++;
        for (auto& l : r.lock)
            if (l.first == p.first && l.second) lockedSecs++;
        // the reference nearest in time
        const Ref* best = nullptr;
        for (auto& x : ref)
            if (!best || std::fabs(x.t - p.first) < std::fabs(best->t - p.first)) best = &x;
        if (!best || std::fabs(best->t - p.first) > 3 || p.second <= 0 || best->strength < 0.15) continue;
        n++;
        double e = p.second - best->bpm;
        if (std::fabs(e) < 0.5) w05++;
        if (std::fabs(e) < 1.0) w1++;
        if (std::fabs(e) / best->bpm < 0.02) w2pc++;
        double r2 = p.second / best->bpm;
        if (std::fabs(r2 - 2) < 0.04 || std::fabs(r2 - 0.5) < 0.02 || std::fabs(r2 - 1.5) < 0.03 || std::fabs(r2 - 2.0 / 3) < 0.02) octave++;
    }
    // beat phase: each counted beat against the reference grid of its 5 s
    std::vector<double> err;
    for (auto& b : r.beats)
    {
        const Ref* best = nullptr;
        for (auto& x : ref)
            if (!best || std::fabs(x.t - b.t) < std::fabs(best->t - b.t)) best = &x;
        if (!best || std::fabs(best->t - b.t) > 2.5 || best->strength < 0.15) continue;
        double p = 60.0 / best->bpm;
        double k = (b.t - best->phaseT) / p;
        err.push_back((k - std::round(k)) * p * 1000.0);
    }
    std::vector<double> ae;
    for (double e : err) ae.push_back(std::fabs(e));
    std::sort(ae.begin(), ae.end());
    int within40 = 0;
    for (double e : ae) within40 += e < 40;
    int half = 0;
    for (double e : err)
    {
        double p = 0;
        (void)p;
        if (std::fabs(e) > 120) half++;
    }
    printf("%s: tempo against the reference: within 0.5 BPM %d/%d s, within 1 BPM %d/%d, within 2%% %d/%d, half/double/3:2 %d; "
           "locked %d/%d s\n",
           name.c_str(), w05, n, w1, n, w2pc, n, octave, lockedSecs, total);
    std::vector<double> se = err;
    std::sort(se.begin(), se.end());
    // where the onsets really are around the counted beats: the mean onset strength 150 ms either side of them (in
    // 10 ms steps); its peak says how far the counted beats sit from the hits, its width how much they wander
    {
        double prof[31] = {0};
        int cnt = 0;
        for (auto& b : r.beats)
        {
            int f = static_cast<int>(std::lround(b.t * 100.0));
            if (f < 20 || f + 20 >= static_cast<int>(g_refOnsets.size())) continue;
            for (int d = -15; d <= 15; d++) prof[d + 15] += g_refOnsets[f + d];
            cnt++;
        }
        int pk = 0;
        double mean = 0;
        for (int d = 0; d < 31; d++)
        {
            if (prof[d] > prof[pk]) pk = d;
            mean += prof[d] / 31;
        }
        printf("%s: onsets around the counted beats (10 ms steps, -150..+150 ms): ", name.c_str());
        for (int d = 0; d < 31; d++) printf("%c", " .:-=+*#%@"[std::min(9, static_cast<int>(9.0 * prof[d] / std::max(1e-9, prof[pk])))]);
        printf("  peak at %+d ms, %.1fx the mean\n", (pk - 15) * 10, prof[pk] / std::max(1e-9, mean));
    }
    printf("%s: beats against the reference grid: median |error| %.1f ms (median signed %+.1f ms), %d/%zu within 40 ms, %d more than 120 ms off\n",
           name.c_str(), ae.empty() ? -1.0 : ae[ae.size() / 2], se.empty() ? 0.0 : se[se.size() / 2], within40, ae.size(), half);
}

} // namespace

int main(int argc, char** argv)
{
    std::string mode, style = "dnb", name = "track";
    double bpm = 174, seconds = 0, rate = 44100;
    int startBar = 5;
    bool verbose = false, timeline = false;
    for (int i = 1; i < argc; i++)
    {
        std::string a = argv[i];
        auto next = [&]() { return i + 1 < argc ? std::string(argv[++i]) : std::string(); };
        if (a == "--synth") { mode = "synth"; bpm = atof(next().c_str()); }
        else if (a == "--raw") mode = "raw";
        else if (a == "--style") style = next();
        else if (a == "--start-bar") startBar = atoi(next().c_str());
        else if (a == "--seconds") seconds = atof(next().c_str());
        else if (a == "--rate") rate = atof(next().c_str());
        else if (a == "--name") name = next();
        else if (a == "-v") verbose = true;
        else if (a == "--timeline") timeline = true;
        else if (a == "--debug") g_debug = true;
    }
    if (mode == "synth")
    {
        if (seconds <= 0) seconds = 4 * 60;
        Synth s = MakeSynth(bpm, style, startBar, seconds, 7);
        printf("synthetic %s at %.2f BPM, starting at bar %d of the grid, %.0f s; drops at", style.c_str(), bpm, startBar, seconds);
        for (double d : s.dropTimes) printf(" %.2f", d);
        printf(" s\n");
        Run r = Track(s.audio, 44100, verbose);
        ScoreSynth(s, r, bpm);
        return 0;
    }
    if (mode == "raw")
    {
        std::vector<float> audio;
        float buf[8192];
        size_t got;
        while ((got = fread(buf, sizeof(float), 8192, stdin)) > 0) audio.insert(audio.end(), buf, buf + got);
        if (seconds > 0 && audio.size() > static_cast<size_t>(seconds * rate * 2)) audio.resize(static_cast<size_t>(seconds * rate * 2));
        printf("%s: %.1f s of audio\n", name.c_str(), audio.size() / 2 / rate);
        Run r = Track(audio, rate, verbose);
        auto ref = Reference(audio, rate, 120);
        if (timeline)
        {
            for (auto& x : ref)
            {
                double tb = 0;
                for (auto& p : r.bpm)
                    if (std::fabs(p.first - x.t) < 0.5) tb = p.second;
                printf("  %7.1f s  reference %6.2f BPM (clarity %.2f)   tracker %6.2f\n", x.t, x.bpm, x.strength, tb);
            }
        }
        ScoreReal(r, ref, name);
        return 0;
    }
    fprintf(stderr, "usage: tempo_test --synth <bpm> [--style dnb|halftime|gabba] [--start-bar N] [--seconds S] [-v]\n"
                    "       tempo_test --raw [--rate 44100] [--name X] [--seconds S] [--timeline] [-v] < f32le stereo\n");
    return 2;
}
