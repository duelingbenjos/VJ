// Bog Couture: the mood of the music, and the chapters it makes. See MoodDetector.h.
#include "MoodDetector.h"

#include <algorithm>
#include <cmath>
#include <complex>
#include <cstdio>
#include <cstdlib>

namespace BogCouture {

namespace {

const double kPi = 3.14159265358979323846;
const double kSilentDb = -55.0;     // below this (full scale = 0) is silence
const double kRefMinutes = 10.0;    // the night's reference level: the loudest tenth of this long
const double kHistory = 1200.0;     // seconds kept

double Clamp01(double x)
{
    return x < 0 ? 0 : x > 1 ? 1 : x;
}

/// 0 at a, 1 at b (either way round), straight between.
double Ramp(double x, double a, double b)
{
    return Clamp01((x - a) / (b - a));
}

double Db(double p)
{
    return 10.0 * std::log10(std::max(p, 1e-12));
}

} // namespace

const char* MoodName(int mood)
{
    static const char* names[] = {"dark", "bright", "sparse", "chaotic", "driving"};
    return mood >= 0 && mood < kMoods ? names[mood] : "-";
}

int MoodFromName(const std::string& raw)
{
    std::string s;
    for (char c : raw)
        if (!isspace(static_cast<unsigned char>(c))) s += static_cast<char>(tolower(static_cast<unsigned char>(c)));
    if (s == "dark" || s == "heavy") return kMoodDark;
    if (s == "bright" || s == "harsh") return kMoodBright;
    if (s == "sparse" || s == "breakdown" || s == "calm") return kMoodSparse;
    if (s == "chaotic" || s == "chaos" || s == "breakcore") return kMoodChaotic;
    if (s == "driving" || s == "steady") return kMoodDriving;
    return kMoodNone;
}

const char* LandingName(int landing)
{
    static const char* names[] = {"at once", "beat", "bar", "4 bars", "phrase"};
    return landing >= 0 && landing <= kLandPhrase ? names[landing] : "?";
}

// ------------------------------------------------------------------------------------------ the detector

MoodDetector::MoodDetector(double sampleRate)
    : _sr(sampleRate > 1000 ? sampleRate : 44100.0)
{
    _frameRate = _sr / _hop;
    _win.assign(_n, 0.0f);
    _hann.resize(_n);
    for (int i = 0; i < _n; i++) _hann[i] = static_cast<float>(0.5 - 0.5 * std::cos(2.0 * kPi * i / _n));
    _re.resize(_n);
    _im.resize(_n);
    _bitrev.resize(_n);
    int bits = 0;
    while ((1 << bits) < _n) bits++;
    for (int i = 0; i < _n; i++)
    {
        int r = 0;
        for (int b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b);
        _bitrev[i] = r;
    }
    auto bin = [&](double hz) { return std::max(1, std::min(_n / 2 - 1, static_cast<int>(std::lround(hz * _n / _sr)))); };
    const double edges[6] = {30, 150, 500, 2500, 8000, 16000};
    for (int i = 0; i < 6; i++) _bin[i] = bin(edges[i]);
    const double det[3][2] = {{40, 130}, {800, 4000}, {7000, 16000}};
    for (int i = 0; i < 3; i++) _odet[i][0] = bin(det[i][0]), _odet[i][1] = bin(det[i][1]);
    _noiseBins[0] = bin(3000);
    _noiseBins[1] = bin(12000);
}

void MoodDetector::Log(const std::string& s)
{
    if (_log.size() > 200) _log.pop_front();
    char b[48];
    snprintf(b, sizeof(b), "[audio %.1f s] ", static_cast<double>(_samples) / _sr);
    _log.push_back(b + s);
}

std::vector<std::string> MoodDetector::TakeLog()
{
    std::lock_guard<std::mutex> l(_m);
    std::vector<std::string> out(_log.begin(), _log.end());
    _log.clear();
    return out;
}

void MoodDetector::SetWindow(double seconds)
{
    std::lock_guard<std::mutex> l(_m);
    _window = std::max(20.0, std::min(120.0, seconds));
}

void MoodDetector::Reset()
{
    std::lock_guard<std::mutex> l(_m);
    _secs.clear();
    _snaps.clear();
    _hits.clear();
    _read = MoodRead();
    _held = _leader = kMoodNone;
    _leadSince = -1;
    _breakdown = _gap = _pendingChange = false;
    _silentSince = _shiftSince = _musicSince = -1;
    _lastChangeover = -1000;
}

void MoodDetector::Feed(const float* samples, unsigned frames, int channels, double)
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
}

void MoodDetector::Frame()
{
    // the spectrum of the last _n samples
    for (int i = 0; i < _n; i++)
    {
        int j = _bitrev[i];
        _re[j] = _win[(_winPos + i) % _n] * _hann[i];
        _im[j] = 0;
    }
    for (int len = 2; len <= _n; len <<= 1)
    {
        double ang = -2.0 * kPi / len;
        float wr = static_cast<float>(std::cos(ang)), wi = static_cast<float>(std::sin(ang));
        for (int i = 0; i < _n; i += len)
        {
            float cr = 1, ci = 0;
            for (int k = 0; k < len / 2; k++)
            {
                int a = i + k, b = a + len / 2;
                float xr = _re[b] * cr - _im[b] * ci, xi = _re[b] * ci + _im[b] * cr;
                _re[b] = _re[a] - xr;
                _im[b] = _im[a] - xi;
                _re[a] += xr;
                _im[a] += xi;
                float t = cr * wr - ci * wi;
                ci = cr * wi + ci * wr;
                cr = t;
            }
        }
    }
    // full scale sine ~ 0 dB: (n/4)^2 for a Hann window
    const double norm = 1.0 / (0.25 * _n * 0.25 * _n) * 2.0;
    double band[5] = {0, 0, 0, 0, 0}, total = 0, cw = 0;
    double flux[3] = {0, 0, 0};
    double nlog = 0, nsum = 0;
    int ncount = 0;
    for (int k = 1; k < _n / 2; k++)
    {
        double p = (static_cast<double>(_re[k]) * _re[k] + static_cast<double>(_im[k]) * _im[k]) * norm;
        if (k >= _bin[0] && k < _bin[5])
        {
            for (int b = 0; b < 5; b++)
                if (k >= _bin[b] && k < _bin[b + 1]) band[b] += p;
            total += p;
            cw += p * k * _sr / _n;
        }
        for (int d = 0; d < 3; d++)
            if (k >= _odet[d][0] && k < _odet[d][1]) flux[d] += p;
        if (k >= _noiseBins[0] && k < _noiseBins[1])
        {
            nlog += std::log(p + 1e-14);
            nsum += p;
            ncount++;
        }
    }
    _frames++;
    double level = Db(total);
    for (int d = 0; d < 3; d++)
    {
        // an onset: the band's level jumps (in dB, over the last 4 frames' lowest) and that jump peaks; kicks and
        // snares need a bigger jump than hats, and a little time before the next one
        double e = Db(flux[d]);
        auto& q = _flux[d];
        q.push_back(static_cast<float>(e));
        while (q.size() > 6) q.pop_front();
        if (q.size() < 6) continue;
        double low1 = std::min({q[0], q[1], q[2], q[3]}), low2 = std::min({q[1], q[2], q[3], q[4]});
        double rPrev = q[4] - low1, rNow = q[5] - low2;
        double& rLast = _fluxMean[d];
        static const double kRise[3] = {6.0, 9.0, 6.0}; // dB (tuned on the test track: about 2 kicks, 4 snares, 7 hats a second)
        static const double refractory[3] = {0.12, 0.09, 0.05};
        if (level > kSilentDb && rPrev > kRise[d] && rPrev >= rNow && rPrev > rLast && (_frames - 1 - _lastOnset[d]) / _frameRate >= refractory[d])
        {
            _lastOnset[d] = _frames - 1;
            _accOn[d]++;
            if (d < 2) _hits.push_back(static_cast<double>(_samples) / _sr - 1.0 / _frameRate);
        }
        rLast = rPrev;
    }
    for (int b = 0; b < 5; b++) _acc[b] += band[b];
    _accTotal += total;
    if (total > 0)
    {
        _accCentroid += cw;
        _accCw += total;
    }
    if (ncount > 0 && nsum > 0) _accNoise += std::exp(nlog / ncount) / (nsum / ncount);
    _accFrames++;
    double t = static_cast<double>(_samples) / _sr;
    while (!_hits.empty() && _hits.front() < t - 60.0) _hits.pop_front();
    if (t - _secondStart >= 1.0) EndSecond();
}

void MoodDetector::EndSecond()
{
    double t = static_cast<double>(_samples) / _sr;
    Second s{};
    s.t = t;
    int n = std::max(1, _accFrames);
    for (int b = 0; b < 5; b++) s.p[b] = _acc[b] / n;
    s.total = _accTotal / n;
    s.loud = Db(s.total);
    s.kicks = _accOn[0];
    s.snares = _accOn[1];
    s.hats = _accOn[2];
    s.noise = _accNoise / n;
    s.centroid = _accCw > 0 ? _accCentroid / _accCw : 0;
    s.bpm = _tBpm;
    s.locked = _tLocked;
    // how well the last 4 s of kicks and snares sit on a sixteenth-note grid at the tracker's tempo: the length of the
    // mean of exp(2 pi i t / sixteenth) (1 = all on one grid, near 0 = anywhere)
    s.irregular = -1;
    if (_tBpm > 60)
    {
        double sixteenth = 15.0 / _tBpm;
        double re = 0, im = 0;
        int k = 0;
        for (auto it = _hits.rbegin(); it != _hits.rend() && *it > t - 4.0; ++it, ++k)
        {
            double a = 2.0 * kPi * (*it / sixteenth);
            re += std::cos(a);
            im += std::sin(a);
        }
        if (k >= 6) s.irregular = 1.0 - std::sqrt(re * re + im * im) / k;
    }
    _secs.push_back(s);
    while (!_secs.empty() && _secs.front().t < t - kHistory) _secs.pop_front();
    for (auto& a : _acc) a = 0;
    _accTotal = _accNoise = _accCentroid = _accCw = 0;
    _accFrames = 0;
    for (auto& a : _accOn) a = 0;
    _secondStart = t;
    Window();
    Changeovers();
}

double MoodDetector::Pct(const std::vector<double>& v0, double q) const
{
    if (v0.empty()) return 0;
    std::vector<double> v = v0;
    size_t i = static_cast<size_t>(std::min<double>(v.size() - 1, std::max(0.0, q * (v.size() - 1))));
    std::nth_element(v.begin(), v.begin() + i, v.end());
    return v[i];
}

void MoodDetector::Window()
{
    double t = _secs.back().t;
    // the night's reference: the loudest tenth of the last ten minutes of music (so the input gain does not matter)
    std::vector<double> louds, bassL;
    for (auto& s : _secs)
        if (s.t > t - kRefMinutes * 60 && s.loud > kSilentDb) louds.push_back(s.loud), bassL.push_back(Db(s.p[0]));
    double ref = louds.size() >= 10 ? Pct(louds, 0.9) : -12.0;
    double bassRef = bassL.size() >= 10 ? Pct(bassL, 0.9) : -15.0;

    // the window
    MoodFeatures f;
    double p[5] = {0, 0, 0, 0, 0}, total = 0, noise = 0, cent = 0, irr = 0;
    int n = 0, kicks = 0, snares = 0, hats = 0, locked = 0, irrN = 0, music = 0;
    std::vector<double> bpms;
    for (auto it = _secs.rbegin(); it != _secs.rend() && it->t > t - _window; ++it)
    {
        n++;
        for (int b = 0; b < 5; b++) p[b] += it->p[b];
        total += it->total;
        kicks += it->kicks;
        snares += it->snares;
        hats += it->hats;
        if (it->loud > kSilentDb)
        {
            music++;
            noise += it->noise;
            cent += it->centroid;
        }
        if (it->locked)
        {
            locked++;
            bpms.push_back(it->bpm);
        }
        if (it->irregular >= 0)
        {
            irr += it->irregular;
            irrN++;
        }
    }
    if (n == 0) return;
    f.loudDb = Db(total / n);
    f.loudRel = f.loudDb - ref;
    double share[5];
    for (int b = 0; b < 5; b++) share[b] = Db(p[b] / std::max(total, 1e-12));
    f.bass = share[0];
    f.low = share[1];
    f.mid = share[2];
    f.high = share[3];
    f.air = share[4];
    f.kicks = static_cast<double>(kicks) / n;
    f.snares = static_cast<double>(snares) / n;
    f.hats = static_cast<double>(hats) / n;
    f.noise = music ? noise / music : 0;
    f.centroid = music ? cent / music : 0;
    f.lockFrac = static_cast<double>(locked) / n;
    f.bpm = bpms.empty() ? 0 : Pct(bpms, 0.5);
    f.bpmSpread = bpms.size() < 4 ? 0 : Pct(bpms, 0.75) - Pct(bpms, 0.25);
    f.irregular = irrN ? irr / irrN : 0.5;
    _read.f = f;
    _read.warm = _secs.size() >= std::max(20.0, _window); // a whole window heard
    _read.audioTime = t;

    // against the night: each value's place among the last 20 minutes of windows (median 0, about +-1 for the middle
    // two thirds), so a night that is all bass still has its darker and brighter stretches
    double tilt = f.bass - 0.5 * (f.high + f.air);
    double hits = f.kicks + f.snares;
    double vals[kRel] = {tilt, f.kicks, f.snares, f.hats, f.noise, f.irregular, hits};
    Snap sn;
    for (int k = 0; k < kRel; k++) sn.v[k] = vals[k];
    sn.t = t;
    sn.music = f.loudRel > -15 && music >= n / 2;
    _snaps.push_back(sn);
    while (!_snaps.empty() && _snaps.front().t < t - kHistory) _snaps.pop_front();
    static const double floors[kRel] = {1.0, 0.25, 0.3, 0.5, 0.02, 0.04, 0.4};
    double z[kRel];
    {
        std::vector<double> col;
        col.reserve(_snaps.size());
        for (int k = 0; k < kRel; k++)
        {
            col.clear();
            for (auto& q : _snaps)
                if (q.music) col.push_back(q.v[k]);
            if (col.size() < 60) // a minute of the night first
            {
                z[k] = 0;
                continue;
            }
            double med = Pct(col, 0.5), lo = Pct(col, 1.0 / 6), hi = Pct(col, 5.0 / 6);
            z[k] = (vals[k] - med) / std::max(floors[k], 0.5 * (hi - lo));
        }
    }
    for (int k = 0; k < kRel; k++) _read.rel[k] = z[k];
    enum { zTilt, zKicks, zSnares, zHats, zNoise, zIrr, zHits };
    auto L = [](double x, double c) { return 1.0 / (1.0 + std::exp(-2.5 * (x - c))); };

    // the moods, each 0..1
    double energy = Ramp(f.loudRel, -11, -4);              // 1 = about as loud as the night gets
    double steady = Ramp(f.lockFrac, 0.5, 0.95) * (1 - Ramp(f.bpmSpread, 1.5, 5));
    double sc[kMoods];
    sc[kMoodDark] = energy * (0.6 * L(z[zTilt], 0.6) + 0.4 * L(z[zKicks], 0.2)) * (0.75 + 0.25 * Ramp(tilt, 8, 18));
    sc[kMoodBright] = energy * (0.45 * L(-z[zTilt], 0.6) + 0.3 * L(z[zNoise], 0.4) + 0.25 * L(z[zHats], 0.4));
    sc[kMoodSparse] = std::max(Ramp(f.loudRel, -6, -12), L(-z[zHits], 1.2) * Ramp(f.loudRel, -2, -7));
    sc[kMoodChaotic] = Ramp(energy, 0.2, 0.7) *
                       std::max(0.5 * L(z[zIrr], 1.0) + 0.5 * L(z[zSnares], 1.0), 0.5 * (1 - f.lockFrac) + 0.5 * Ramp(f.bpmSpread, 1.0, 6.0));
    // driving: full and steady, leaning no way in particular (it wins when nothing else stands out)
    sc[kMoodDriving] = energy * steady * (0.62 - 0.12 * std::min(1.0, std::fabs(z[zTilt]) / 2)) * (1 - 0.5 * L(z[zIrr], 1.2));
    // driving is what full, steady music is unless it leans hard one way
    for (int m = 0; m < kMoods; m++) _read.scores[m] = sc[m];
    int best = 0, second = -1;
    for (int m = 1; m < kMoods; m++)
        if (sc[m] > sc[best]) best = m;
    for (int m = 0; m < kMoods; m++)
        if (m != best && (second < 0 || sc[m] > sc[second])) second = m;
    double margin = sc[best] - (second >= 0 ? sc[second] : 0);

    // steadied: another mood has to lead (by a little) for 8 s to take over the read
    if (!_read.warm)
    {
        _read.mood = kMoodNone;
        _read.confidence = 0;
    }
    else if (_held == kMoodNone)
    {
        _held = best;
    }
    else if (best != _held)
    {
        if (best != _leader)
        {
            _leader = best;
            _leadSince = t;
        }
        if (sc[best] > sc[_held] + 0.05 && t - _leadSince >= 8.0) _held = best;
    }
    else
    {
        _leader = kMoodNone;
    }
    _read.rising = _read.warm && _leader != kMoodNone && _leader != _held ? _leader : kMoodNone;
    if (_read.warm)
    {
        _read.mood = _held;
        double other = 0;
        for (int m = 0; m < kMoods; m++)
            if (m != _held) other = std::max(other, sc[m]);
        _read.confidence = Clamp01(0.5 + (sc[_held] - other));
    }
    (void)margin;

    // a breakdown, over the last few seconds: the bass well down on the night's, the kicks gone
    double b3 = 0;
    int k3 = 0, m3 = 0;
    for (auto it = _secs.rbegin(); it != _secs.rend() && it->t > t - 4.0; ++it, ++m3)
    {
        b3 += it->p[0];
        k3 += it->kicks;
    }
    double bassNow = Db(b3 / std::max(1, m3));
    bool silentNow = _secs.back().loud < kSilentDb;
    if (!_breakdown && !silentNow && bassL.size() >= 20 && bassNow < bassRef - 10 && k3 <= 3)
    {
        _breakdown = true;
        Log("breakdown: the bass is out");
    }
    else if (_breakdown && (silentNow || bassNow > bassRef - 6))
    {
        _breakdown = false;
        Log(silentNow ? "breakdown over: silence" : "breakdown over: the bass is back");
    }
    _read.breakdown = _breakdown;
    _read.silent = silentNow;
}

void MoodDetector::Changeovers()
{
    const Second& now = _secs.back();
    double t = now.t;
    auto fire = [&](const std::string& why) {
        _pendingChange = true;
        _pendingWhy = why;
        _lastChangeover = t;
        _changeovers++;
        _shiftSince = -1;
        Log("CHANGEOVER: " + why);
    };

    // 1. a gap: 1.5 s or more of near silence, then music
    if (now.loud < kSilentDb)
    {
        if (_silentSince < 0) _silentSince = t;
        if (!_gap && t - _silentSince >= 1.5)
        {
            _gap = true;
            _gapStart = _silentSince;
        }
        _musicSince = -1;
        return;
    }
    _silentSince = -1;
    if (_musicSince < 0) _musicSince = t;
    if (_gap)
    {
        _gap = false;
        char b[64];
        snprintf(b, sizeof(b), "a gap of %.1f s, then music", t - _gapStart);
        if (t - _gapStart < 600) fire(b);
        else Log("music after a long silence");
        return;
    }
    if (t - _lastChangeover < 180) return; // one changeover, then three minutes before another can be heard

    // 2. a tempo jump that holds: the tracker's tempo of the last 20 s against the two minutes before the last 30 s
    // (both held steady; a tempo that moves bit by bit, a DJ riding the pitch, is not a jump)
    {
        std::vector<double> before, after;
        int nAfter = 0, nBefore = 0;
        for (auto it = _secs.rbegin(); it != _secs.rend() && it->t > t - 150; ++it)
        {
            double age = t - it->t;
            if (age < 20)
            {
                nAfter++;
                if (it->locked) after.push_back(it->bpm);
            }
            else if (age >= 30)
            {
                nBefore++;
                if (it->locked) before.push_back(it->bpm);
            }
        }
        if (nAfter >= 19 && nBefore >= 100 && after.size() >= 0.8 * nAfter && before.size() >= 0.6 * nBefore)
        {
            double a = Pct(after, 0.5), b = Pct(before, 0.5);
            double spreadA = Pct(after, 0.9) - Pct(after, 0.1), spreadB = Pct(before, 0.75) - Pct(before, 0.25);
            double r = a / b;
            bool octave = std::fabs(r - 2) < 0.04 || std::fabs(r - 0.5) < 0.02 || std::fabs(r - 1.5) < 0.03 || std::fabs(r - 2.0 / 3) < 0.02 ||
                          std::fabs(r - 4.0 / 3) < 0.03 || std::fabs(r - 0.75) < 0.02;
            if (!octave && std::fabs(r - 1) > 0.035 && spreadA < 2.5 && spreadB < 2.5)
            {
                char s[64];
                snprintf(s, sizeof(s), "the tempo went %.1f -> %.1f BPM", b, a);
                fire(s);
                return;
            }
        }
    }

    // 3. a sustained shift in the sound: the last 90 s against the 4 minutes before them, in the bands' shares, the
    // level, the noise and the hits; it must hold for 30 s (one tune changing is not a changeover)
    {
        const double A = 90, B = 240;
        double sa[7] = {}, sb[7] = {}, qa[7] = {}, qb[7] = {};
        int na = 0, nb = 0;
        for (auto it = _secs.rbegin(); it != _secs.rend() && it->t > t - A - B; ++it)
        {
            if (it->loud < kSilentDb) continue;
            double v[7];
            for (int k = 0; k < 5; k++) v[k] = Db(it->p[k] / std::max(it->total, 1e-12));
            v[5] = it->loud;
            v[6] = 20 * it->noise;
            bool inA = t - it->t < A;
            for (int k = 0; k < 7; k++)
            {
                (inA ? sa : sb)[k] += v[k];
                (inA ? qa : qb)[k] += v[k] * v[k];
            }
            (inA ? na : nb)++;
        }
        double d = 0;
        if (na >= 60 && nb >= 150)
        {
            // each difference in units of how much that value moves about within the 4 minutes (at least 1.5 dB)
            for (int k = 0; k < 7; k++)
            {
                double ma = sa[k] / na, mb = sb[k] / nb;
                double sd = std::sqrt(std::max(0.0, qb[k] / nb - mb * mb));
                double z = (ma - mb) / std::max(1.5, sd);
                d += z * z;
            }
            d = std::sqrt(d / 7);
        }
        _read.shift = d;
        if (d > 2.0)
        {
            if (_shiftSince < 0) _shiftSince = t;
            if (t - _shiftSince >= 40 && t - _musicSince > A + B)
            {
                char s[80];
                snprintf(s, sizeof(s), "the sound changed and held (%.1f)", d);
                fire(s);
            }
        }
        else
        {
            _shiftSince = -1;
        }
    }
}

MoodRead MoodDetector::Update(double, const TempoState& tempo)
{
    std::lock_guard<std::mutex> l(_m);
    _tBpm = tempo.everLocked ? tempo.bpm : 0.0;
    _tLocked = tempo.locked;
    MoodRead r = _read;
    r.changeover = _pendingChange;
    r.changeoverWhy = _pendingWhy;
    r.changeovers = _changeovers;
    _pendingChange = false;
    return r;
}

// ------------------------------------------------------------------------------------------ chapters

void ChapterDirector::Reset()
{
    DirectorConfig keep = config;
    *this = ChapterDirector();
    config = keep;
}

int ChapterDirector::Grade(const TempoState& t, bool changeover)
{
    if (!t.everLocked) return kLandNow;
    if (!t.locked) return kLandBeat;            // counting on: the beat, at least
    if (changeover) return kLandBar;
    if (t.anchorsJudged >= 2 && t.phraseTrust >= 0.5) return kLandPhrase;
    if (t.anchorsJudged < 2 || t.barTrust >= 0.5) return kLandFourBars;
    return kLandBar;
}

DirectorEvent ChapterDirector::Tick(double now, const MoodRead& r, const TempoState& t, bool next)
{
    DirectorEvent ev;
    if (!r.warm && !next) return ev;
    int m = r.mood;

    // the first chapter: whatever the music is when the window is full
    if (_mood == kMoodNone && !_pending && m != kMoodNone)
    {
        _pending = true;
        _pendingMood = m == kMoodSparse ? kMoodSparse : m;
        _pendingWhy = "the first read";
        _pendingChange = false;
        _pendingHand = false;
        _pendingAt = now;
        _grade = Grade(t, false);
    }

    // a changeover or the key: a new chapter as soon as it can land
    if (r.changeover || next)
    {
        _pending = true;
        _pendingMood = m != kMoodNone ? m : _mood;
        _pendingWhy = next ? "by hand" : "changeover: " + r.changeoverWhy;
        _pendingChange = r.changeover;
        _pendingHand = next;
        _pendingAt = now;
        _grade = next ? (t.locked ? kLandBar : kLandNow) : Grade(t, true);
    }

    // a new mood, held
    if (_mood != kMoodNone && m != kMoodNone)
    {
        if (m != _mood)
        {
            _offSince = -1;
            if (m != _cand)
            {
                // a few seconds of something else do not start the count again
                if (_cand == kMoodNone || now - _candSeen > 6.0)
                {
                    _cand = m;
                    _candSince = now;
                }
            }
            if (m == _cand) _candSeen = now;
        }
        else
        {
            if (_offSince < 0) _offSince = now;
            if (now - _offSince > 8.0) _cand = kMoodNone;
        }
        double held = _cand != kMoodNone ? now - _candSince : 0;
        double need = _cand == kMoodSparse ? config.sparseHold : config.holdSeconds;
        if (!_pending && _cand != kMoodNone && now - _candSeen < 2.0 && held >= need && now - _start >= config.minChapter)
        {
            _pending = true;
            _pendingMood = _cand;
            char b[64];
            snprintf(b, sizeof(b), "%s held %.0f s", MoodName(_cand), held);
            _pendingWhy = b;
            _pendingChange = _pendingHand = false;
            _pendingAt = now;
            _grade = Grade(t, false);
        }
        // a long chapter: a new one of the same mood (on the phrase)
        if (!_pending && config.maxChapter > 0 && now - _start >= config.maxChapter && !_calm)
        {
            _pending = true;
            _pendingMood = _mood;
            char b[64];
            snprintf(b, sizeof(b), "%.0f:%02.0f in the chapter", std::floor((now - _start) / 60), std::fmod(now - _start, 60.0));
            _pendingWhy = b;
            _pendingChange = _pendingHand = false;
            _pendingAt = now;
            _grade = Grade(t, false);
        }
    }

    // landing: the first boundary of the grade's kind; after that kind's length has gone by without one (the grid
    // moved, or it was never sure), the next finer kind will do
    if (_pending)
    {
        double beat = 60.0 / std::max(60.0, t.bpm), bar = 4 * beat;
        double waited = now - _pendingAt;
        int at = -1;
        int g = _grade;
        // how long each kind may take before a finer one is accepted
        double lim[5] = {0, 1.5 * beat, 1.5 * bar, 4.5 * bar, 16.5 * bar};
        double acc = 0;
        int allowed = g;
        for (int k = g; k > kLandNow; k--)
        {
            acc += lim[k];
            if (waited > acc) allowed = k - 1;
        }
        if (t.phraseStart && allowed <= kLandPhrase) at = kLandPhrase;
        else if (t.barStart && t.barInPhrase % 4 == 0 && allowed <= kLandFourBars) at = kLandFourBars;
        else if (t.barStart && allowed <= kLandBar) at = kLandBar;
        else if (t.beatStart && allowed <= kLandBeat) at = kLandBeat;
        else if (allowed == kLandNow) at = kLandNow;
        if (at >= 0)
        {
            ev.kind = DirectorEvent::kSwitch;
            ev.mood = _pendingMood;
            ev.from = _mood;
            ev.changeover = _pendingChange;
            ev.byHand = _pendingHand;
            ev.why = _pendingWhy;
            char b[120];
            snprintf(b, sizeof(b), "bar %d/16, beat %d (%s%s, after %.1f s)", t.barInPhrase + 1, t.beatInBar + 1, LandingName(at),
                     at < g ? std::string(", wanted ").append(LandingName(g)).c_str() : "", waited);
            ev.landed = b;
            _mood = _pendingMood;
            _start = now;
            _chapters++;
            _pending = false;
            _cand = kMoodNone;
            _calm = false;
            return ev;
        }
    }

    // a breakdown inside a chapter: hold a calm look until the drop
    if (_mood != kMoodNone && _mood != kMoodSparse)
    {
        if (r.breakdown && !_calm)
        {
            _calm = true;
            ev.kind = DirectorEvent::kCalmOn;
            ev.mood = _mood;
            return ev;
        }
        if (!r.breakdown && _calm)
        {
            _calm = false;
            ev.kind = DirectorEvent::kCalmOff;
            ev.mood = _mood;
            return ev;
        }
    }
    else if (_calm)
    {
        _calm = false;
        ev.kind = DirectorEvent::kCalmOff;
        ev.mood = _mood;
    }
    return ev;
}

} // namespace BogCouture
