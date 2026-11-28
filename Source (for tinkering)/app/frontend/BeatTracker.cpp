// Bog Couture: tempo, beat, bar and phrase from the audio input. See BeatTracker.h.
#include "BeatTracker.h"

#include <algorithm>
#include <cmath>
#include <cstdio>

namespace BogCouture {

namespace {

const double kPi = 3.14159265358979323846;

// Where a beat really is, against where the onsets put it: the flux of a 1024-sample window rises while an attack
// moves into the window, so it peaks a little before the attack reaches the window's centre. Measured on synthetic
// kicks and snares (app/tempo_test --synth): about 6 ms.
const double kOnsetLead = 0.001;

const double kCoarseWindow = 10.0;   // seconds of onsets for the tempo
const double kFineWindow = 8.0;      // seconds of onsets for the exact period and the phase
const double kFineAge = 4.0;         // their weight halves every kFineAge * ln 2 seconds
const int kBins = 48;                // phase histogram

double Frac(double x)
{
    return x - std::floor(x);
}

double WrapHalf(double x)
{
    return x - std::floor(x + 0.5);
}

long FloorDiv(long a, long b)
{
    long q = a / b;
    if ((a % b != 0) && ((a < 0) != (b < 0))) q--;
    return q;
}

long Mod(long a, long b)
{
    long r = a % b;
    return r < 0 ? r + b : r;
}

/// The peak of three neighbours (y0, y1, y2) as an offset from the middle one, -0.5..0.5.
double Parabola(double y0, double y1, double y2)
{
    double d = y0 - 2.0 * y1 + y2;
    if (std::fabs(d) < 1e-12) return 0.0;
    return std::max(-0.5, std::min(0.5, 0.5 * (y0 - y2) / d));
}

} // namespace

BeatTracker::BeatTracker(double sampleRate)
    : _sr(sampleRate > 1000 ? sampleRate : 44100.0)
{
    _frameRate = _sr / _hop;
    _win.assign(_n, 0.0f);
    _hann.resize(_n);
    for (int i = 0; i < _n; i++) _hann[i] = static_cast<float>(0.5 - 0.5 * std::cos(2.0 * kPi * i / _n));
    _re.resize(_n);
    _im.resize(_n);
    _logMag.assign(_n / 2, 0.0f);
    _prevLogMag.assign(_n / 2, 0.0f);
    _bitrev.resize(_n);
    int bits = 0;
    while ((1 << bits) < _n) bits++;
    for (int i = 0; i < _n; i++)
    {
        int r = 0;
        for (int b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b);
        _bitrev[i] = r;
    }
    _cap = static_cast<int>(std::ceil(16.0 * _frameRate));
    _onAll.assign(_cap, 0.0f);
    _onLM.assign(_cap, 0.0f);
    _bassFlux.assign(_cap, 0.0f);
    _rawAll.assign(_cap, 0.0f);
    _rawLM.assign(_cap, 0.0f);
}

void BeatTracker::Log(const std::string& s)
{
    if (_log.size() > 200) _log.pop_front();
    char b[48];
    snprintf(b, sizeof(b), "[audio %.3f s] ", static_cast<double>(_samples) / _sr);
    _log.push_back(b + s);
}

std::vector<std::string> BeatTracker::TakeLog()
{
    std::lock_guard<std::mutex> l(_m);
    std::vector<std::string> out(_log.begin(), _log.end());
    _log.clear();
    return out;
}

double BeatTracker::FoldLow() const
{
    return _lowBpm * std::pow(2.0, _octave);
}

double BeatTracker::AudioTime(double wallNow) const
{
    return wallNow - _wallOffset;
}

double BeatTracker::ClockAt(double audioTime) const
{
    return _clockB + (audioTime - _clockT) / _clockP;
}

// ------------------------------------------------------------------------------------------ audio in

void BeatTracker::Feed(const float* samples, unsigned frames, int channels, double now)
{
    if (!samples || channels < 1) return;
    std::lock_guard<std::mutex> l(_m);
    for (unsigned i = 0; i < frames; i++)
    {
        float m = 0;
        for (int c = 0; c < channels; c++) m += samples[i * channels + c];
        _win[_winPos] = m / static_cast<float>(channels);
        _winPos = (_winPos + 1) % _n;
        _samples++;
        if (++_sinceHop >= _hop)
        {
            _sinceHop = 0;
            Frame();
        }
    }
    // wall clock against audio time: the end of this block arrived now
    double off = now - static_cast<double>(_samples) / _sr;
    if (!_wallOffsetSet || std::fabs(off - _wallOffset) > 0.3)
    {
        _wallOffset = off;
        _wallOffsetSet = true;
    }
    else
    {
        _wallOffset += 0.02 * (off - _wallOffset);
    }
}

void BeatTracker::Frame()
{
    // the window, oldest first, under the Hann window
    for (int i = 0; i < _n; i++)
    {
        int src = (_winPos + i) % _n;
        _re[_bitrev[i]] = _win[src] * _hann[i];
        _im[_bitrev[i]] = 0.0f;
    }
    double sumSq = 0;
    for (int i = 0; i < _n; i++) sumSq += static_cast<double>(_win[i]) * _win[i];
    // FFT (radix 2, in place)
    for (int len = 2; len <= _n; len <<= 1)
    {
        double ang = -2.0 * kPi / len;
        float wr = static_cast<float>(std::cos(ang)), wi = static_cast<float>(std::sin(ang));
        for (int i = 0; i < _n; i += len)
        {
            float cr = 1.0f, ci = 0.0f;
            for (int j = 0; j < len / 2; j++)
            {
                int a = i + j, b = i + j + len / 2;
                float tr = _re[b] * cr - _im[b] * ci;
                float ti = _re[b] * ci + _im[b] * cr;
                _re[b] = _re[a] - tr;
                _im[b] = _im[a] - ti;
                _re[a] += tr;
                _im[a] += ti;
                float ncr = cr * wr - ci * wi;
                ci = cr * wi + ci * wr;
                cr = ncr;
            }
        }
    }
    // log magnitudes and the flux of three bands: low (43-172 Hz, kicks and sub), mid (215 Hz-2 kHz, snares, stabs),
    // high (2-12 kHz, hats)
    const float norm = 4.0f / _n;
    int kLowEnd = std::max(2, static_cast<int>(180.0 * _n / _sr));
    int kMidEnd = static_cast<int>(2000.0 * _n / _sr);
    int kHighEnd = std::min(_n / 2 - 1, static_cast<int>(12000.0 * _n / _sr));
    double fl = 0, fm = 0, fh = 0, bassPow = 0;
    for (int k = 1; k <= kHighEnd; k++)
    {
        float mag = std::sqrt(_re[k] * _re[k] + _im[k] * _im[k]) * norm;
        float lm = std::log(1.0f + 100.0f * mag);
        float d = lm - _prevLogMag[k];
        _prevLogMag[k] = lm;
        if (d < 0) d = 0;
        if (k <= kLowEnd)
        {
            fl += d;
            bassPow += static_cast<double>(mag) * mag;
        }
        else if (k <= kMidEnd) fm += d;
        else fh += d;
    }
    fl /= kLowEnd;
    fm /= (kMidEnd - kLowEnd);
    fh /= (kHighEnd - kMidEnd);
    double rawAll = fl + fm + 0.5 * fh;
    double rawLM = fl + fm;
    // take away the local mean (sustained noise, rolls of sub), keep what sticks out
    double a = 1.0 - std::exp(-1.0 / (0.25 * _frameRate));
    _meanAll += a * (rawAll - _meanAll);
    _meanLM += a * (rawLM - _meanLM);
    int at = static_cast<int>(_frames % _cap);
    _rawAll[at] = static_cast<float>(rawAll);
    _rawLM[at] = static_cast<float>(rawLM);
    _onAll[at] = static_cast<float>(std::max(0.0, rawAll - _meanAll));
    _onLM[at] = static_cast<float>(std::max(0.0, rawLM - _meanLM));
    _bassFlux[at] = static_cast<float>(fl);
    _frames++;

    // levels for the drop detector
    double dt = 1.0 / _frameRate;
    double bassDb = 10.0 * std::log10(bassPow + 1e-12);
    double levelDb = 10.0 * std::log10(sumSq / _n + 1e-12);
    double sa = 1.0 - std::exp(-dt / 0.15);
    _bassS = _bassS < -99 ? bassDb : _bassS + sa * (bassDb - _bassS);
    _levelS = _levelS < -99 ? levelDb : _levelS + sa * (levelDb - _levelS);
    Drops();

    double seconds = static_cast<double>(_frames) / _frameRate;
    if (_frames % 43 == 0 && seconds > 4.0) Coarse();
    if (_frames % 17 == 0 && seconds > 4.0) Fine();
}

// ------------------------------------------------------------------------------------------ tempo

void BeatTracker::Coarse()
{
    // the last 10 s, but only since the music started or the bass came back (so a breakdown's riser, often at 4:3 of
    // the tempo, does not set the tempo of the drop after it); nothing new with under 3 s of it
    int w = static_cast<int>(std::min<double>(_frames - _segmentStart, kCoarseWindow * _frameRate));
    if (w < 3.0 * _frameRate) return;
    std::vector<double> x(w);
    double mean = 0;
    for (int i = 0; i < w; i++)
    {
        x[i] = _onAll[static_cast<int>((_frames - w + i) % _cap)];
        mean += x[i];
    }
    mean /= w;
    double e0 = 0;
    for (auto& v : x)
    {
        v -= mean;
        e0 += v * v;
    }
    e0 /= w;
    if (e0 < 1e-9) return;
    double lo = FoldLow(), hi = 2.0 * lo;
    int lmin = std::max(1, static_cast<int>(std::floor(Lag(hi))) - 1);
    int lmax = std::min(w / 2, static_cast<int>(std::ceil(4.0 * Lag(lo))) + 2);
    std::vector<double> ac(lmax + 2, 0.0);
    for (int L = lmin; L <= lmax + 1 && L < w; L++)
    {
        double s = 0;
        for (int i = L; i < w; i++) s += x[i] * x[i - L];
        ac[L] = s / (w - L) / e0;
    }
    auto acAt = [&](double lag) {
        int i = static_cast<int>(lag);
        if (i < lmin || i + 1 > lmax + 1) return 0.0;
        double f = lag - i;
        return ac[i] * (1 - f) + ac[i + 1] * f;
    };
    const double wk[4] = {1.0, 0.9, 0.8, 0.7};
    auto comb = [&](double bpm) {
        double L = Lag(bpm), s = 0, ws = 0;
        for (int k = 1; k <= 4; k++)
        {
            if (k * L > lmax) break;
            s += wk[k - 1] * acAt(k * L);
            ws += wk[k - 1];
        }
        return ws > 0 ? s / ws : 0.0;
    };
    // a lean towards the middle of 160-200 (the tunes this is for): within a third of an octave of 177 a tempo loses
    // little, 4:3 of 165 (220) about a quarter
    double centre = lo * 1.475; // 177 for 120-240
    auto score = [&](double bpm) {
        double o = std::log2(bpm / centre) / 0.22;
        return comb(bpm) * (0.6 + 0.4 * std::exp(-0.5 * o * o));
    };
    double from = lo, to = hi;
    if (_manual)
    {
        from = std::max(lo, _manualBpm * 0.96);
        to = std::min(hi, _manualBpm * 1.04);
        if (from >= to) from = lo, to = hi;
    }
    const double step = 0.2;
    int n = static_cast<int>((to - from) / step);
    if (n < 3) return;
    std::vector<double> sc(n);
    int best = 0;
    for (int i = 0; i < n; i++)
    {
        sc[i] = score(from + i * step);
        if (sc[i] > sc[best]) best = i;
    }
    double b = from + best * step;
    if (best > 0 && best < n - 1) b += step * Parabola(sc[best - 1], sc[best], sc[best + 1]);
    _coarseBpm = b;
    double bestScore = sc[best];
    double cur = score(_bpm);
    _combNow = comb(_bpm);          // how clearly the clock's tempo is in the onsets (the confidence)
    _combBest = bestScore;

    if (!_everLocked)
    {
        // the first tempo: not from a breakdown (a riser or a pad alone often reads as 4:3 of the tempo), and the
        // same for 1.5 s running
        if (bestScore > 0.1 && !_inBreak && !_silent)
        {
            if (_challengeCount > 0 && std::fabs(b / _challenger - 1.0) < 0.01) _challengeCount++;
            else
            {
                _challenger = b;
                _challengeCount = 1;
            }
            if (_challengeCount >= 6 && std::fabs(b / _bpm - 1.0) > 0.005)
            {
                _bpm = b;
                _clockP = 60.0 / b;
                _steadyBpm = b;
            }
        }
        return;
    }
    if (std::fabs(b / _bpm - 1.0) < 0.03)
    {
        // the same tempo, heard more exactly
        _challengeCount = 0;
        if (bestScore > 0.1 && !_manual) _tempoTarget = b;
        return;
    }
    // Another tempo. Only one clearly there may take over, and only after a while: in a breakdown (pads, a riser) the
    // comb finds "tempos" in almost nothing, and in a fill or a dotted riff 4:3 or 3:2 of the tempo can win for a
    // few seconds. The clock keeps the old tempo meanwhile.
    double r = b / _bpm;
    bool tricky = std::fabs(r - 4.0 / 3) < 0.03 || std::fabs(r - 0.75) < 0.02 || std::fabs(r - 1.5) < 0.03 || std::fabs(r - 2.0 / 3) < 0.02;
    bool heard = bestScore > 0.15 && !_inBreak && !_silent;   // never in a breakdown: the bass and drums are out
    if (heard && bestScore > 1.15 * cur)
    {
        if (_challengeCount > 0 && std::fabs(b / _challenger - 1.0) < 0.02) _challengeCount++;
        else
        {
            _challenger = b;
            _challengeCount = 1;
        }
        // 8 s, or 3 s (four a second); in the first 20 s of a tempo (it may have been caught from a fill) 2 s
        double heardFor = static_cast<double>(_frames) / _frameRate - _tempoSince;
        int need = heardFor < 20.0 ? 8 : tricky ? 32 : 12;
        if (cur < 0.06) need /= 2;              // the old tempo is not in there at all any more
        if (_challengeCount >= need)
        {
            char s[128];
            snprintf(s, sizeof(s), "tempo: %.1f -> %.1f BPM (comb %.2f against %.2f)", _bpm, b, bestScore, cur);
            Log(s);
            _bpm = b;
            _tempoTarget = b;
            _clockP = 60.0 / b;
            _steadyBpm = b;
            _challengeCount = 0;
            _tempoSince = static_cast<double>(_frames) / _frameRate;
        }
    }
    else if (_challengeCount > 0)
    {
        _challengeCount--;   // a moment where it is not better: it counts down, it does not start again
    }
}

void BeatTracker::Fine()
{
    int w = static_cast<int>(std::min<double>(_frames, kFineWindow * _frameRate));
    double dt = 1.0 / _frameRate;
    double tEnd = (static_cast<double>(_samples) - _n / 2) / _sr;   // the newest frame's centre
    double t0 = tEnd - (w - 1) * dt;
    double now = tEnd;
    // the tempo: towards what the comb hears (slowly, so the beat does not wobble)
    // (the comb's tempo is biased a little towards whole frames of lag, about 0.2%: within 0.6% of it the clock's own
    // drift against the beats sets the last digit, below)
    if (_tempoTarget > 0 && !_manual && _combNow > 0.1 && std::fabs(_tempoTarget / _bpm - 1.0) > 0.006)
        _bpm += 0.15 * (_tempoTarget - _bpm);
    double pf = 60.0 / _bpm;

    // the phase: where in the beat the onsets pile up (the last 8 s, the newest counting most)
    double hist[kBins] = {0};
    double total = 0;
    for (int i = 0; i < w; i++)
    {
        int at = static_cast<int>((_frames - w + i) % _cap);
        double v = (_onAll[at] + _onLM[at]) * std::exp(-(w - 1 - i) * dt / kFineAge);
        double ph = Frac((t0 + i * dt) / pf) * kBins;
        int b0 = static_cast<int>(ph) % kBins;
        double f = ph - std::floor(ph);
        hist[b0] += v * (1 - f);
        hist[(b0 + 1) % kBins] += v * f;
        total += v;
    }
    if (total < 1e-9)
    {
        _confRaw = 0;
        _conf += 0.2 * (0 - _conf);
        return;
    }
    double sm[kBins], mean = 0;
    for (int b = 0; b < kBins; b++)
    {
        sm[b] = 3 * hist[b] + 2 * (hist[(b + 1) % kBins] + hist[(b + kBins - 1) % kBins]) +
                (hist[(b + 2) % kBins] + hist[(b + kBins - 2) % kBins]);
        mean += sm[b] / kBins;
    }
    int pb = 0;
    for (int b = 0; b < kBins; b++)
        if (sm[b] > sm[pb]) pb = b;
    double peak = (pb + Parabola(sm[(pb + kBins - 1) % kBins], sm[pb], sm[(pb + 1) % kBins])) / kBins;
    double tau = peak * pf + kOnsetLead;   // a beat is at tau + k * pf
    _sharp = (sm[pb] - mean) / (sm[pb] + mean);   // 0: onsets anywhere in the beat; towards 1: all in one place
    _fineBpm = _bpm;
    // confidence: the tempo in the comb, and the beats in one place
    _confRaw = std::min(1.0, _combNow / 0.3) * std::min(1.0, _sharp / 0.35);
    _conf += 0.2 * (_confRaw - _conf);

    // lock: the beat clearly heard for 1 s; lost after 2 s without it
    const double on = 0.45, offT = 0.25;
    if (_conf > on)
    {
        _unlockSince = -1;
        if (_lockSince < 0) _lockSince = now;
        if (!_locked && now - _lockSince >= 1.0)
        {
            _locked = true;
            char s[96];
            snprintf(s, sizeof(s), "tempo: locked at %.1f BPM (confidence %.2f)", _bpm, _conf);
            Log(s);
        }
    }
    else if (_conf < offT)
    {
        _lockSince = -1;
        if (_unlockSince < 0) _unlockSince = now;
        if (_locked && now - _unlockSince >= 2.0)
        {
            _locked = false;
            Log("tempo: lost the beat (counting on at " + std::to_string(static_cast<int>(std::lround(_bpm))) + " BPM)");
        }
    }

    // steer the clock towards the beats heard
    bool steer = _confRaw > 0.35 && (_locked || _conf > on) && (_everLocked || (!_inBreak && !_silent));
    double bPred = ClockAt(now);
    if (steer)
    {
        double target = Frac((now - tau) / pf);
        double delta = WrapHalf(Frac(bPred) - target);
        double g;
        if (!_everLocked)
        {
            g = 1.0;
            _everLocked = true;
            _challengeCount = 0;
            _tempoSince = now;
            char s[96];
            snprintf(s, sizeof(s), "tempo: first beat found, %.1f BPM", _bpm);
            Log(s);
        }
        else
        {
            _farCount = std::fabs(delta) > 0.15 ? _farCount + 1 : 0;
            g = _farCount >= 10 ? 0.5 : 0.1;
            if (_farCount == 10)
            {
                char s[96];
                snprintf(s, sizeof(s), "beat: the clock is %+.2f of a beat off the beats heard: moving it", delta);
                Log(s);
            }
            // a clock that keeps running ahead (or behind) of the beats: its tempo is a little off
            if (std::fabs(delta) < 0.15) _bpm *= 1.0 - 0.002 * delta;
            // ... but only the last digit: within 0.4% of what the comb hears
            if (_tempoTarget > 0 && !_manual && _combNow > 0.1)
                _bpm = std::max(_tempoTarget * 0.996, std::min(_tempoTarget * 1.004, _bpm));
        }
        _clockB = bPred - g * delta;
        _clockT = now;
        if (_manual) _bpm = std::max(_manualBpm * 0.97, std::min(_manualBpm * 1.03, _bpm));
        _clockP = 60.0 / _bpm;
        // the tempo over the last 10 s or so, for counting on through a breakdown (the last few estimates, as the
        // drums fade out, are the least sure)
        if (_confRaw > 0.5)
        {
            if (_steadyBpm <= 0 || std::fabs(_bpm / _steadyBpm - 1.0) > 0.03) _steadyBpm = _bpm;
            else _steadyBpm += 0.01 * (_bpm - _steadyBpm);
        }
    }
    else
    {
        _clockB = bPred;
        _clockT = now;
        if (_steadyBpm > 0 && !_manual)
        {
            // counting on at the last steady tempo; a weak but steady comb near it (a long blend, a filtered
            // section) still moves it, slowly
            if (_combBest > 0.1 && !_inBreak && std::fabs(_coarseBpm / _steadyBpm - 1.0) < 0.03)
                _steadyBpm += 0.02 * (_coarseBpm - _steadyBpm);
            _bpm = _steadyBpm;
            _clockP = 60.0 / _bpm;
        }
    }

    // a drop heard before the first beat was: put the phrase on it now
    if (_pendingAnchor >= 0 && _everLocked)
    {
        if (now - _pendingAnchor < 20.0) Anchor(_pendingAnchor, _pendingWhy.c_str());
        _pendingAnchor = -1;
    }
}

// ------------------------------------------------------------------------------------------ drops and the phrase

void BeatTracker::Drops()
{
    double dt = 1.0 / _frameRate;
    double t = (static_cast<double>(_samples) - _n / 2) / _sr;
    // where in the last 0.35 s the bass hit hardest (the drop's first kick)
    auto hitTime = [&]() {
        // the first strong bass hit of the last 1.5 s (or since the break began): the level can take a second to
        // rise far enough after it, with sparse kicks (half-time)
        double span = _inBreak ? std::min(1.5, t - _breakStart) : 0.6;
        int back = static_cast<int>(std::min<int64_t>(static_cast<int64_t>(span * _frameRate), _frames));
        if (back < 1) return t;
        std::vector<double> v(back);
        double mx = 0;
        for (int i = 0; i < back; i++)
        {
            int at = static_cast<int>((_frames - back + i) % _cap);
            v[i] = _bassFlux[at] + 0.25 * _rawAll[at];
            mx = std::max(mx, v[i]);
        }
        int first = back - 1;
        for (int i = 0; i < back; i++)
        {
            if (v[i] >= 0.5 * mx && (i + 1 >= back || v[i] >= v[i + 1]))
            {
                first = i;
                break;
            }
        }
        return t - (back - 1 - first) * dt + kOnsetLead;
    };

    // silence, then music: the start of a tune (bar 1)
    if (_levelS < -55.0)
    {
        if (_silentSince < 0) _silentSince = t;
        if (!_silent && t - _silentSince >= 1.0)
        {
            _silent = true;
            _inBreak = false;
            _lowSince = -1;
        }
        return;
    }
    _silentSince = -1;
    if (_silent)
    {
        if (_levelS < -45.0) return;
        _silent = false;
        _segmentStart = _frames;
        _ref = _bassS;
        _inBreak = false;
        _lowSince = -1;
        _lastDrop = t;
        Anchor(hitTime(), "music starting");
        return;
    }

    if (!_inBreak)
    {
        _ref = std::max(_bassS, _ref - 0.3 * dt);
        if (_bassS < _ref - 10.0)
        {
            if (_lowSince < 0) _lowSince = t;
            if (t - _lowSince >= 1.0)
            {
                _inBreak = true;
                _refAtBreak = _ref;
                _breakStart = _lowSince;
                _breakLevel = _bassS;
            }
        }
        else
        {
            _lowSince = -1;
        }
        return;
    }
    _breakLevel += (1.0 - std::exp(-dt / 2.0)) * (_bassS - _breakLevel);
    if (_bassS > _refAtBreak - 6.0 || (_bassS > _breakLevel + 12.0 && _bassS > _refAtBreak - 12.0))
    {
        double hit = hitTime();
        double len = t - _breakStart;
        if (len > 4.0) _segmentStart = _frames; // a breakdown is over: the tempo is heard again from here
        _inBreak = false;
        _lowSince = -1;
        _ref = std::max(_ref, _bassS);
        double bars = len / (4.0 * _clockP);
        // A break of a bar or two is a fill (and the DJ's bass swaps): it counts as a drop, but only one after a
        // real breakdown (3.5 bars or more) puts bar 1 of the phrase on it. On a 2 h set (28 Nov) the short ones landed
        // anywhere in the phrase.
        if (bars >= 1.75 && t - _lastDrop > 4.0)
        {
            _drops++;
            _lastDrop = t;
            bool breakdown = bars >= 3.5;
            char s[128];
            snprintf(s, sizeof(s), "drop %d, after %.1f s (%.1f bars) without the bass%s", _drops, len, bars,
                     breakdown ? "" : " (a fill: the phrase is left as it is)");
            Log(s);
            if (breakdown) Anchor(hit, "drop", true);
        }
    }
    else if (t - _breakStart > 120.0)
    {
        _inBreak = false; // two minutes "without the bass": the level changed (another tune); start again from here
        _ref = _bassS;
        _lowSince = -1;
    }
}

void BeatTracker::Anchor(double audioTime, const char* why, bool onTheBeat)
{
    if (!_everLocked)
    {
        _pendingAnchor = audioTime;
        _pendingWhy = why;
        return;
    }
    double b = ClockAt(audioTime);
    long k = std::lround(b);
    if (onTheBeat)
    {
        // a drop lands on the beat: if the clock drifted (a long breakdown), it is put back on it at once
        _clockB += k - b;
    }
    long shift = Mod(k - _anchor, 64);
    if (shift >= 32) shift -= 64;
    char s[200];
    snprintf(s, sizeof(s), "phrase: bar 1 on the %s at %.3f s, beat %ld (%+.2f off the clock's beat; the count was %s%ld beats off)", why,
             audioTime, k, b - k, shift > 0 ? "+" : "", shift);
    Log(s);
    if (_anchorSet)
    {
        _agree.push_back(shift == 0 ? 2 : Mod(shift, 4) == 0 ? 1 : 0);
        if (_agree.size() > 6) _agree.pop_front();
    }
    if (!_anchorSet || shift != 0)
    {
        _anchor = k;
        _anchoredFlag = true;
    }
    _anchorSet = true;
}

// ------------------------------------------------------------------------------------------ reading

TempoState BeatTracker::Read(double now)
{
    std::lock_guard<std::mutex> l(_m);
    TempoState st;
    st.heard = _samples > 0;
    double b = ClockAt(AudioTime(now) + _lookahead);
    if (!_readStarted)
    {
        _lastReadB = b;
        _readStarted = true;
    }
    if (b < _lastReadB) b = _lastReadB;     // the clock never runs back (a steer back waits for it)
    if (b - _lastReadB > 16) _lastReadB = b - Frac(b) - 1e-9; // a long stall: no burst of beats
    long k0 = static_cast<long>(std::floor(_lastReadB)), k1 = static_cast<long>(std::floor(b));
    st.beatsCrossed = static_cast<int>(std::min(16L, std::max(0L, k1 - k0)));
    for (long k = k1; k > k0 && k > k1 - 16; k--)
    {
        st.beatStart = true;
        if (Mod(k - _anchor, 4) == 0) st.barStart = true;
        if (Mod(k - _anchor, 64) == 0) st.phraseStart = true;
    }
    _lastReadB = b;
    st.beats = b;
    st.beat = k1;
    st.phase = Frac(b);
    long rel = k1 - _anchor;
    st.beatInBar = static_cast<int>(Mod(rel, 4));
    st.bars = FloorDiv(rel, 4);
    st.barInPhrase = static_cast<int>(Mod(st.bars, 16));
    st.phrases = FloorDiv(st.bars, 16);
    st.barPos = st.beatInBar + st.phase;
    st.phrasePos = st.barInPhrase + st.barPos / 4.0;
    st.locked = _locked;
    st.everLocked = _everLocked;
    st.manual = _manual;
    st.bpm = 60.0 / _clockP;
    st.confidence = std::max(0.0, std::min(1.0, _conf));
    st.anchored = _anchoredFlag;
    _anchoredFlag = false;
    st.drops = _drops;
    st.offsetMs = _lookahead * 1000.0;
    st.octave = _octave;
    st.taps = static_cast<int>(_taps.size());
    int on1 = 0, onBar = 0;
    for (int a : _agree) on1 += a == 2, onBar += a >= 1;
    st.anchorsJudged = static_cast<int>(_agree.size());
    st.phraseTrust = _agree.empty() ? 0.0 : static_cast<double>(on1) / _agree.size();
    st.barTrust = _agree.empty() ? 0.0 : static_cast<double>(onBar) / _agree.size();
    return st;
}

BeatTracker::Debug BeatTracker::DebugNow()
{
    std::lock_guard<std::mutex> l(_m);
    return Debug{static_cast<double>(_samples) / _sr, _coarseBpm, _combNow, _sharp, _conf, _bassS, _inBreak ? _refAtBreak : _ref, _inBreak};
}

// ------------------------------------------------------------------------------------------ the performer's keys

int BeatTracker::Tap(double now)
{
    std::lock_guard<std::mutex> l(_m);
    double t = AudioTime(now);
    if (!_taps.empty() && (t - _taps.back() > 2.0 || t <= _taps.back())) _taps.clear();
    _taps.push_back(t);
    if (_taps.size() > 16) _taps.erase(_taps.begin());
    int n = static_cast<int>(_taps.size());
    if (n < 4) return n;
    // the period: a straight line through the taps (least squares)
    double sx = 0, sy = 0, sxx = 0, sxy = 0;
    for (int i = 0; i < n; i++)
    {
        sx += i;
        sy += _taps[i];
        sxx += static_cast<double>(i) * i;
        sxy += i * _taps[i];
    }
    double pTap = (n * sxy - sx * sy) / (n * sxx - sx * sx);
    if (pTap < 0.15 || pTap > 1.5) return n;
    double bpm = 60.0 / pTap, lo = FoldLow();
    int per = 1; // beats per tap
    while (bpm < lo)
    {
        bpm *= 2;
        per *= 2;
    }
    while (bpm >= 2 * lo) bpm /= 2;
    _manual = true;
    _manualBpm = bpm;
    _bpm = bpm;
    _steadyBpm = bpm;
    // the last tap is on a beat, and the first tap of the run is beat 1 of its bar
    double tLast = sy / n + pTap * (n - 1 - sx / n);   // the fitted time of the last tap
    long k = std::lround(ClockAt(tLast));
    _clockP = 60.0 / bpm;
    _clockT = tLast;
    _clockB = static_cast<double>(k);
    long kFirst = k - static_cast<long>(n - 1) * per;
    _anchor = kFirst - 4 * FloorDiv(kFirst - _anchor, 4);
    _anchorSet = true;
    _everLocked = true;
    _challengeCount = 0;
    _tempoSince = static_cast<double>(_frames) / _frameRate;
    char s[96];
    snprintf(s, sizeof(s), "tempo: tapped %.1f BPM (%d taps)", bpm, n);
    Log(s);
    return n;
}

void BeatTracker::BarOne(double now)
{
    std::lock_guard<std::mutex> l(_m);
    double t = AudioTime(now) - 0.02; // the key comes a little after the beat heard
    double b = ClockAt(t);
    long k = std::lround(b);
    if (!_everLocked)
    {
        _clockB += k - b; // no tempo yet: a beat is now
    }
    _anchor = k;
    _anchorSet = true;
    _anchoredFlag = true;
    _pendingAnchor = -1;
    Log("phrase: bar 1 set by hand");
}

void BeatTracker::BeatOne(double now)
{
    std::lock_guard<std::mutex> l(_m);
    double t = AudioTime(now) - 0.02;
    double b = ClockAt(t);
    long k = std::lround(b);
    if (!_everLocked) _clockB += k - b;
    _anchor += Mod(k - _anchor, 4);
    _anchorSet = true;
    Log("phrase: beat 1 set by hand");
}

void BeatTracker::Nudge(double seconds)
{
    std::lock_guard<std::mutex> l(_m);
    _lookahead = std::max(-0.5, std::min(0.5, _lookahead + seconds));
}

void BeatTracker::ShiftBeat(int beats)
{
    std::lock_guard<std::mutex> l(_m);
    _anchor -= beats;
}

void BeatTracker::Halve()
{
    std::lock_guard<std::mutex> l(_m);
    if (_octave <= -1) return;
    _octave--;
    double t = _clockT, b = ClockAt(t);
    _clockB = _anchor + (b - _anchor) * 0.5;
    _lastReadB = _anchor + (_lastReadB - _anchor) * 0.5;
    _clockP *= 2.0;
    _bpm *= 0.5;
    _steadyBpm *= 0.5;
    _manualBpm *= 0.5;
    _challengeCount = 0;
    Log("tempo: halved by hand");
}

void BeatTracker::Double()
{
    std::lock_guard<std::mutex> l(_m);
    if (_octave >= 1) return;
    _octave++;
    double t = _clockT, b = ClockAt(t);
    _clockB = _anchor + (b - _anchor) * 2.0;
    _lastReadB = _anchor + (_lastReadB - _anchor) * 2.0;
    _clockP *= 0.5;
    _bpm *= 2.0;
    _steadyBpm *= 2.0;
    _manualBpm *= 2.0;
    _challengeCount = 0;
    Log("tempo: doubled by hand");
}

void BeatTracker::Auto()
{
    std::lock_guard<std::mutex> l(_m);
    _manual = false;
    _taps.clear();
    if (_octave != 0)
    {
        double f = std::pow(2.0, -_octave);
        double t = _clockT, b = ClockAt(t);
        _clockB = _anchor + (b - _anchor) * f;
        _lastReadB = _anchor + (_lastReadB - _anchor) * f;
        _clockP /= f;
        _bpm *= f;
        _steadyBpm *= f;
        _octave = 0;
    }
    _challengeCount = 0;
    _tempoSince = static_cast<double>(_frames) / _frameRate; // a new tempo from the audio may take over quickly
    Log("tempo: back to the audio alone");
}

void BeatTracker::SetRange(double lowBpm)
{
    std::lock_guard<std::mutex> l(_m);
    _lowBpm = std::max(60.0, std::min(200.0, lowBpm));
}

} // namespace BogCouture
