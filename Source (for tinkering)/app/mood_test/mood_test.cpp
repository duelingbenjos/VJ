// Offline test of the app's mood detector and chapter director (frontend/MoodDetector.cpp, with the beat tracker,
// frontend/BeatTracker.cpp, as the app runs them), on real audio. Build and run with app/mood_test/run.sh.
//
//   mood_test --raw [--rate 44100] [--name X] [--window 40] [--hold 40] [--min 270] [--max 600] [--sparse 90]
//             [--features] [--quiet] < f32le-stereo
//
// The audio is fed in blocks of 735 samples (60 fps, as SDL hands it over), the read and the director ticked 60 times
// a second. Prints the reads, the changeovers, the breakdowns and the chapters (with where each landed on the beat
// clock), a minute-by-minute timeline, and a summary.
#include "../frontend/BeatTracker.h"
#include "../frontend/MoodDetector.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>

using namespace BogCouture;

namespace {

std::string Clock(double s)
{
    char b[32];
    int t = static_cast<int>(s);
    if (t >= 3600) snprintf(b, sizeof(b), "%d:%02d:%02d", t / 3600, t / 60 % 60, t % 60);
    else snprintf(b, sizeof(b), "%d:%02d", t / 60, t % 60);
    return b;
}

} // namespace

int main(int argc, char** argv)
{
    double sr = 44100;
    std::string name = "audio";
    DirectorConfig cfg;
    double window = 40;
    bool features = false, quiet = false;
    for (int i = 1; i < argc; i++)
    {
        std::string a = argv[i];
        auto next = [&]() { return i + 1 < argc ? std::string(argv[++i]) : std::string(); };
        if (a == "--raw") continue;
        else if (a == "--rate") sr = atof(next().c_str());
        else if (a == "--name") name = next();
        else if (a == "--window") window = atof(next().c_str());
        else if (a == "--hold") cfg.holdSeconds = atof(next().c_str());
        else if (a == "--min") cfg.minChapter = atof(next().c_str());
        else if (a == "--max") cfg.maxChapter = atof(next().c_str());
        else if (a == "--sparse") cfg.sparseHold = atof(next().c_str());
        else if (a == "--features") features = true;
        else if (a == "--quiet") quiet = true;
    }

    BeatTracker tr(sr);
    MoodDetector md(sr);
    md.SetWindow(window);
    ChapterDirector dir;
    dir.config = cfg;

    const unsigned block = static_cast<unsigned>(std::lround(sr / 60.0));
    std::vector<float> buf(block * 2);
    double now = 0;
    long frames = 0;
    int lastRead = kMoodNone, readFlips = 0, calmCount = 0;
    double nextLine = 10, nextMinute = 60;
    std::map<int, double> readTime;           // seconds of each read
    std::map<int, double> chapterTime;        // seconds in chapters of each mood
    std::map<std::string, int> landings;
    std::vector<std::string> chapters;
    int changeovers = 0;
    double lastChapterAt = 0;
    std::vector<double> chapterLens;
    int minuteVotes[kMoods + 1] = {};
    std::string timeline;
    if (features)
        printf("time,mood,conf,loudRel,bass,low,mid,high,air,kicks,snares,hats,noise,centroid,lock,bpm,spread,irr,"
               "s_dark,s_bright,s_sparse,s_chaotic,s_driving,breakdown,z_tilt,z_kicks,z_snares,z_hats,z_noise,z_irr,z_hits,shift,bpmnow,locknow\n");
    for (;;)
    {
        size_t got = fread(buf.data(), sizeof(float) * 2, block, stdin);
        if (got == 0) break;
        frames += static_cast<long>(got);
        now = frames / sr;
        tr.Feed(buf.data(), static_cast<unsigned>(got), 2, now);
        md.Feed(buf.data(), static_cast<unsigned>(got), 2, now);
        TempoState st = tr.Read(now);
        MoodRead r = md.Update(now, st);
        DirectorEvent ev = dir.Tick(now, r, st);
        tr.TakeLog();
        for (auto& l : md.TakeLog())
            if (!quiet && !features) printf("  %s  %s\n", Clock(now).c_str(), l.c_str());
        if (r.changeover) changeovers++;
        if (r.warm)
        {
            readTime[r.mood] += got / sr;
            if (r.mood != lastRead && lastRead != kMoodNone) readFlips++;
            lastRead = r.mood;
        }
        if (dir.ChapterMood() != kMoodNone) chapterTime[dir.ChapterMood()] += got / sr;
        if (ev.kind == DirectorEvent::kSwitch)
        {
            char b[300];
            snprintf(b, sizeof(b), "%8s  CHAPTER %-8s (from %-7s) %-44s landed %s", Clock(now).c_str(), MoodName(ev.mood), MoodName(ev.from),
                     ev.why.c_str(), ev.landed.c_str());
            chapters.push_back(b);
            if (!features) printf("%s\n", b);
            std::string kind = ev.landed.substr(ev.landed.find('(') + 1);
            kind = kind.substr(0, kind.find_first_of(",)"));
            landings[kind]++;
            if (ev.from != kMoodNone) chapterLens.push_back(now - lastChapterAt);
            lastChapterAt = now;
        }
        if (ev.kind == DirectorEvent::kCalmOn)
        {
            calmCount++;
            if (!quiet && !features) printf("%8s    calm (breakdown inside the %s chapter)\n", Clock(now).c_str(), MoodName(ev.mood));
        }
        if (r.warm) minuteVotes[r.mood + 1]++;
        if (now >= nextLine)
        {
            nextLine += 10;
            const MoodFeatures& f = r.f;
            if (features)
            {
                printf("%.0f,%s,%.2f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.2f,%.2f,%.2f,%.3f,%.0f,%.2f,%.1f,%.1f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d,"
                       "%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.1f,%d\n",
                       now, MoodName(r.mood), r.confidence, f.loudRel, f.bass, f.low, f.mid, f.high, f.air, f.kicks, f.snares, f.hats, f.noise,
                       f.centroid, f.lockFrac, f.bpm, f.bpmSpread, f.irregular, r.scores[0], r.scores[1], r.scores[2], r.scores[3], r.scores[4],
                       r.breakdown ? 1 : 0, r.rel[0], r.rel[1], r.rel[2], r.rel[3], r.rel[4], r.rel[5], r.rel[6], r.shift, st.bpm, st.locked ? 1 : 0);
            }
            else if (!quiet)
            {
                printf("%8s  read %-7s %.2f  [d %.2f b %.2f s %.2f c %.2f v %.2f]  lvl %+5.1f  bass %5.1f high %5.1f  k %.1f s %.1f h %.1f  "
                       "noise %.2f  lock %.2f %5.1f±%.1f  irr %.2f  chapter %s%s\n",
                       Clock(now).c_str(), MoodName(r.mood), r.confidence, r.scores[0], r.scores[1], r.scores[2], r.scores[3], r.scores[4],
                       f.loudRel, f.bass, f.high, f.kicks, f.snares, f.hats, f.noise, f.lockFrac, f.bpm, f.bpmSpread, f.irregular,
                       MoodName(dir.ChapterMood()), dir.Calm() ? " (calm)" : "");
            }
        }
        if (now >= nextMinute)
        {
            nextMinute += 60;
            int best = 0;
            for (int k = 1; k <= kMoods; k++)
                if (minuteVotes[k] > minuteVotes[best]) best = k;
            static const char letters[] = "-dbscv";
            timeline += letters[best];
            for (auto& v : minuteVotes) v = 0;
        }
    }
    if (features) return 0;
    double hours = now / 3600.0;
    printf("\n== %s: %s of audio\n", name.c_str(), Clock(now).c_str());
    printf("timeline, a letter a minute (the read most of that minute: d dark, b bright, s sparse, c chaotic, v driving):\n");
    for (size_t i = 0; i < timeline.size(); i += 60) printf("  %3zu  %s\n", i, timeline.substr(i, 60).c_str());
    printf("reads:    ");
    double warm = 0;
    for (auto& p : readTime) warm += p.second;
    for (auto& p : readTime) printf("%s %.0f%%  ", MoodName(p.first), 100 * p.second / std::max(1.0, warm));
    printf("\nread changes (unbraked, after the 8 s steadying): %d (%.1f an hour)\n", readFlips, readFlips / std::max(hours, 1e-6));
    printf("chapters:  %zu (%zu changes, %.1f an hour)", chapters.size(), chapters.empty() ? 0 : chapters.size() - 1,
           (chapters.empty() ? 0 : chapters.size() - 1) / std::max(hours, 1e-6));
    if (!chapterLens.empty())
    {
        std::sort(chapterLens.begin(), chapterLens.end());
        printf("; length min %s, median %s, max %s", Clock(chapterLens.front()).c_str(), Clock(chapterLens[chapterLens.size() / 2]).c_str(),
               Clock(chapterLens.back()).c_str());
    }
    printf("\nchapter time: ");
    for (auto& p : chapterTime) printf("%s %.0f%%  ", MoodName(p.first), 100 * p.second / std::max(1.0, now));
    printf("\nchangeovers: %d   calm stretches (breakdowns inside a chapter): %d\nlandings: ", changeovers, calmCount);
    for (auto& p : landings) printf("%s %d  ", p.first.c_str(), p.second);
    printf("\n");
    return 0;
}
