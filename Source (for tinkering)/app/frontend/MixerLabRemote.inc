// The phone remote and designer, the lab's side (app/REMOTE.txt). Included at the end of MixerLab.cpp (so it can use
// that file's helpers); RemoteServer.cpp is the web server. Everything here runs on the render thread, between frames:
// RemoteTick (BeforeRender, next to the control file) takes the commands the server queued, runs them through the
// lab's own functions (the same ones the keys, the panel and the look editor use) and replies, then publishes the state.
//
// Settings: bogCouture.remote (on), bogCouture.remotePort (8766), bogCouture.remotePin (made on the first run and
// written to the settings file), bogCouture.remoteHost (the Bonjour name; "" = from the app's name), remoteToasts
// (false: what the phone does makes no toast on the screen, which the projector shows).

#include <SDL2/SDL_filesystem.h>

namespace {

/// A small, fast JSON writer (the state goes out ten times a second; Poco's Var objects are too slow for that).
class JsonOut
{
public:
    std::string s;

    JsonOut& Obj() { Sep(); s += '{'; _first.push_back(true); return *this; }
    JsonOut& EndObj() { s += '}'; _first.pop_back(); return *this; }
    JsonOut& Arr() { Sep(); s += '['; _first.push_back(true); return *this; }
    JsonOut& EndArr() { s += ']'; _first.pop_back(); return *this; }
    JsonOut& Key(const char* k)
    {
        Sep();
        Quote(k);
        s += ':';
        _skip = true;
        return *this;
    }
    JsonOut& Str(const std::string& v) { Sep(); Quote(v); return *this; }
    JsonOut& Num(double v)
    {
        Sep();
        if (!std::isfinite(v)) { s += "null"; return *this; }
        char b[32];
        if (v == std::floor(v) && std::fabs(v) < 1e15) snprintf(b, sizeof(b), "%.0f", v);
        else snprintf(b, sizeof(b), "%.4g", v);
        s += b;
        return *this;
    }
    JsonOut& Bool(bool v) { Sep(); s += v ? "true" : "false"; return *this; }
    JsonOut& Null() { Sep(); s += "null"; return *this; }
    JsonOut& Raw(const std::string& v) { Sep(); s += v; return *this; }
    // key: value
    JsonOut& KS(const char* k, const std::string& v) { return Key(k).Str(v); }
    JsonOut& KN(const char* k, double v) { return Key(k).Num(v); }
    JsonOut& KB(const char* k, bool v) { return Key(k).Bool(v); }
    JsonOut& StrArr(const std::vector<std::string>& v)
    {
        Arr();
        for (auto& x : v) Str(x);
        return EndArr();
    }

private:
    void Sep()
    {
        if (_skip)
        {
            _skip = false;
            return;
        }
        if (_first.empty()) return;
        if (!_first.back()) s += ',';
        _first.back() = false;
    }
    void Quote(const std::string& v)
    {
        s += '"';
        for (unsigned char c : v)
        {
            if (c == '"') s += "\\\"";
            else if (c == '\\') s += "\\\\";
            else if (c == '\n') s += "\\n";
            else if (c == '\r') s += "\\r";
            else if (c == '\t') s += "\\t";
            else if (c < 0x20)
            {
                char b[8];
                snprintf(b, sizeof(b), "\\u%04x", c);
                s += b;
            }
            else s += static_cast<char>(c);
        }
        s += '"';
    }
    std::vector<bool> _first;
    bool _skip{false};
};

/// A slot from its name in the API: source motion folds look palette posts back backstyle backswap backpal (or the
/// lab.json names, sources, geoms ...). -1: none.
int RemoteSlot(const std::string& key)
{
    std::string w = Lower(Trim(key));
    for (int s = 0; s < MixerLab::kSlots; s++)
        if (w == SLOT_GROUPKEY[s] || w == SLOT_JSON[s]) return s;
    if (w == "fold" || w == "geom") return MixerLab::kGeom;
    if (w == "post") return MixerLab::kPost;
    if (w == "swap" || w == "backswaps") return MixerLab::kBackSwap;
    if (w == "backcolour" || w == "backcolor" || w == "backcolours") return MixerLab::kBackPal;
    if (w == "style") return MixerLab::kBackStyle;
    return -1;
}

/// The settings the remote may read and change (bogCouture.<key>): number, bool or text.
struct RemoteSettingDef
{
    const char* key;
    char type; // n number, b bool, s text
    double lo, hi;
};
const RemoteSettingDef REMOTE_SETTINGS[] = {
    {"autoSeconds", 'n', 1, 600},          {"autoUsesSet", 'b', 0, 0},          {"randomBackNoneShare", 'n', 0, 1},
    {"encounters", 'b', 0, 0},             {"encounterShare", 'n', 0, 1},       {"handoverShare", 'n', 0, 1},
    {"intensityRamp", 'b', 0, 0},          {"rampMinutes", 'n', 0.1, 60},       {"backRamp", 'b', 0, 0},
    {"noRepeat", 'b', 0, 0},               {"noRepeatMinutes", 'n', 1, 240},    {"phraseAccents", 'b', 0, 0},
    {"rhythmEnergy", 'b', 0, 0},           {"rhythmMinGap", 'n', 0.25, 8},      {"walkRhythm", 's', 0, 0},
    {"walkDwellMin", 'n', 0.05, 60},       {"walkDwellMax", 'n', 0.05, 120},    {"walkThrowbackShare", 'n', 0, 1},
    {"walkThrowbackMinutes", 'n', 1, 240}, {"moodDrives", 'b', 0, 0},           {"chapterMinMinutes", 'n', 0.5, 60},
    {"chapterMaxMinutes", 'n', 0, 120},    {"costBudget", 'n', -1, 50},         {"toasts", 'b', 0, 0},
    {"remoteToasts", 'b', 0, 0},           {"castRestMinutes", 'n', 0, 240},    {"callbackMinMinutes", 'n', 0.1, 240},
    {"callbackMaxMinutes", 'n', 0.1, 240}, {"scoreDrives", 'b', 0, 0},          {"scorePicks", 'b', 0, 0},
    {"stayMinBars", 'n', 1, 64},           {"stayMaxBars", 'n', 4, 512},        {"scoreDud", 'n', 0, 1},
    {"scoreGood", 'n', 0, 1},
};

const char* REACT_NAMES[] = {"kick", "snare", "hats", "bass"};

double ArgNum(Poco::JSON::Object::Ptr o, const std::string& k, double def)
{
    if (!o || !o->has(k)) return def;
    try
    {
        return o->getValue<double>(k);
    }
    catch (...)
    {
        return def;
    }
}

std::string ArgStr(Poco::JSON::Object::Ptr o, const std::string& k, const std::string& def = "")
{
    if (!o || !o->has(k)) return def;
    try
    {
        return o->getValue<std::string>(k);
    }
    catch (...)
    {
        return def;
    }
}

bool ArgBool(Poco::JSON::Object::Ptr o, const std::string& k, bool def)
{
    if (!o || !o->has(k)) return def;
    try
    {
        auto v = o->get(k);
        if (v.isString()) return Truthy(v.convert<std::string>());
        return v.convert<bool>();
    }
    catch (...)
    {
        return def;
    }
}

std::vector<std::string> ArgList(Poco::JSON::Object::Ptr o, const std::string& k)
{
    std::vector<std::string> v;
    if (!o || !o->has(k)) return v;
    auto x = o->get(k);
    if (x.isString())
    {
        // "a,b,c" as well as ["a","b","c"]
        std::string t = x.convert<std::string>();
        std::istringstream in(t);
        std::string w;
        while (std::getline(in, w, ',')) if (!Trim(w).empty()) v.push_back(Trim(w));
        return v;
    }
    Poco::JSON::Array::Ptr a = o->getArray(k);
    if (a)
        for (size_t i = 0; i < a->size(); i++) v.push_back(a->get(static_cast<unsigned>(i)).convert<std::string>());
    return v;
}

} // namespace

// ------------------------------------------------------------------------------------------ start, stop, the menu

std::string MixerLab::RemoteHostName() const
{
    std::string h = Trim(_config->getString("remoteHost", ""));
    if (h.empty())
    {
        // the app's name: "Bog Couture" -> bogcouture (kept after the rename to VJ, so phones' saved links still work)
        std::string app = Lower(Poco::Util::Application::instance().config().getString("application.baseName", "Bog Couture"));
        size_t at = app.find("bog couture");
        if (at != std::string::npos) app.replace(at, 11, "bogcouture");
        for (char ch : app) h += isalnum(static_cast<unsigned char>(ch)) ? ch : '-';
    }
    return h;
}

void MixerLab::RemoteStart()
{
    // the reactivity gains kept in the settings file (bogCouture.react = kick=1 snare=0.6 hats=1 bass=1)
    {
        std::istringstream in(_config->getString("react", ""));
        std::string w;
        while (in >> w)
        {
            size_t eq = w.find('=');
            if (eq == std::string::npos) continue;
            for (int i = 0; i < 4; i++)
                if (w.substr(0, eq) == REACT_NAMES[i]) projectm_bc_set_react(i, atof(w.c_str() + eq + 1));
        }
    }
    if (!_remote) _remote = std::make_unique<BogRemote::Server>();
    if (_remote->Running()) _remote->Stop();
    _remoteError.clear();
    if (!_config->getBool("remote", true))
    {
        poco_information(_logger, "remote: off (bogCouture.remote = false)");
        return;
    }
    std::string pin = Trim(_config->getString("remotePin", ""));
    if (pin.empty())
    {
        // the first run: a new PIN, kept in the settings file (Esc > Mixer > Phone Remote shows it, and the log)
        std::uniform_int_distribution<int> d(0, 999999);
        char b[8];
        snprintf(b, sizeof(b), "%06d", d(_rng));
        pin = b;
        _config->setString("remotePin", pin);
        if (!SaveSetting("remotePin", pin)) poco_warning(_logger, "remote: could not write the PIN to the settings file");
    }
    BogRemote::Options o;
    o.port = std::max(1024, std::min(65535, _config->getInt("remotePort", 8766)));
    o.pin = pin;
    char* base = SDL_GetBasePath(); // the bundle's Contents/Resources/
    o.webRoot = std::string(base ? base : "") + "remote";
    if (base) SDL_free(base);
    if (const char* w = getenv("BOG_REMOTE_WEB")) o.webRoot = w; // tests: the page from the source folder
    std::string thumb = ThumbPath("x");
    o.thumbDir = thumb.substr(0, thumb.find_last_of('/'));
    o.layoutFile = BogCouture::SupportDir() + "remote_layout.json";
    o.service = "VJ"; // the name phones list (renamed 9 Dec 2026; the .local address keeps the old name, see RemoteHost)
    o.host = RemoteHostName();
    o.metaCmd = Shell(_python) + " " + Shell(_mixer.substr(0, _mixer.find_last_of('/')) + "/designer_meta.py") + " 2>/dev/null";
    std::string err;
    if (!_remote->Start(o, err))
    {
        _remoteError = err;
        poco_error(_logger, "remote: could not start on port " + std::to_string(o.port) + ": " + err);
        return;
    }
    // the address and the PIN: in the log and the Esc menu only, never a toast (the projector shows the screen)
    poco_information(_logger, "remote: listening on port " + std::to_string(o.port) + ": " + Join(_remote->Urls(), "  or  ") + "  PIN " + pin +
                                  "  (page: " + o.webRoot + ")");
}

void MixerLab::RemoteStop()
{
    if (_remote) _remote->Stop();
}

void MixerLab::RemoteMenu()
{
    if (!ImGui::BeginMenu("Phone Remote"))
    {
        return;
    }
    bool running = _remote && _remote->Running();
    if (running)
    {
        ImGui::TextDisabled("On a phone or tablet on this network, open:");
        for (auto& u : _remote->Urls()) ImGui::Text("    %s", u.c_str());
        ImGui::Text("PIN  %s", _config->getString("remotePin", "").c_str());
        ImGui::TextDisabled("%d connected now, %ld commands so far%s", _remote->Sockets(), _remote->Commands(),
                            _remote->BadPins() > 0 ? (", " + std::to_string(_remote->BadPins()) + " wrong PINs").c_str() : "");
        std::string bj = _remote->BonjourState();
        if (!bj.empty()) ImGui::TextDisabled("Bonjour: %s", bj.c_str());
        ImGui::Separator();
        if (ImGui::MenuItem("New PIN (paired phones must enter it again)"))
        {
            std::uniform_int_distribution<int> d(0, 999999);
            char b[8];
            snprintf(b, sizeof(b), "%06d", d(_rng));
            _config->setString("remotePin", b);
            SaveSetting("remotePin", b);
            _remote->SetPin(b);
            poco_information(_logger, std::string("remote: new PIN ") + b);
        }
        bool toasts = _config->getBool("remoteToasts", false);
        if (ImGui::MenuItem("Toasts for What the Phone Does", "", toasts)) _config->setBool("remoteToasts", !toasts);
        if (ImGui::MenuItem("Stop the Remote (this run)")) RemoteStop();
    }
    else
    {
        ImGui::TextDisabled("%s", _remoteError.empty() ? "The remote is off." : ("Could not start: " + _remoteError).c_str());
        if (ImGui::MenuItem("Start the Remote"))
        {
            _config->setBool("remote", true);
            RemoteStart();
        }
    }
    ImGui::EndMenu();
}

// ------------------------------------------------------------------------------------------ every frame

void MixerLab::RemoteTick()
{
    // frame times (the log every 10 s while a phone is connected, and the live state)
    auto t = std::chrono::steady_clock::now();
    if (_remoteFrameAt.time_since_epoch().count() != 0)
    {
        double ms = std::chrono::duration<double, std::milli>(t - _remoteFrameAt).count();
        _remoteWorstMs = std::max(_remoteWorstMs, ms);
        _remoteFrames++;
        _remoteMsSum += ms;
    }
    _remoteFrameAt = t;
    double now = Now();
    if (now - _remoteFrameSince >= 1.0)
    {
        _remoteLastWorst = _remoteWorstMs;
        _remoteLastMean = _remoteFrames > 0 ? _remoteMsSum / _remoteFrames : 0.0;
        _remoteWorstMs = 0;
        _remoteFrames = 0;
        _remoteMsSum = 0;
        _remoteFrameSince = now;
        // the capped flashes in the last second (q10 counts them in every lab and pack preset)
        double q10 = projectm_bc_get_q(_projectM, 10);
        _remoteFlashes = q10 >= _remoteQ10 ? q10 - _remoteQ10 : 0.0;
        _remoteQ10 = q10;
        if (_remote && _remote->Sockets() > 0 && now - _remoteLogAt >= 10.0)
        {
            _remoteLogAt = now;
            char b[160];
            snprintf(b, sizeof(b), "remote: %d connected; frames over the last second: mean %.1f ms, worst %.1f ms (%.0f fps)", _remote->Sockets(),
                     _remoteLastMean, _remoteLastWorst, _fps);
            poco_information(_logger, b);
        }
    }
    if (!_remote || !_remote->Running()) return;

    // the commands, in order
    for (auto& r : _remote->Take())
    {
        auto t0 = std::chrono::steady_clock::now();
        std::string reply = RemoteCommand(r.body);
        double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count();
        if (ms > 30) poco_information(_logger, Poco::format("remote: that command took %.0f ms", ms));
        _remote->Reply(r.id, reply);
        _remoteLiveAt = -1; // the change goes out at once
    }

    // the state: the library when it changes (or a new client wants it), what plays about ten times a second
    bool wanted = _remote->Sockets() > 0 || _remote->WantLibrary();
    if (!wanted) return;
    // the designer shows the looks, sets, playlists and the never list even before the lab was turned on
    if (!_parts[kSource].empty())
    {
        if (_groupsStamp.empty() && !_groupsJob.valid()) StartGroupsReload();
        if (_plStamp.empty() && !_plJob.valid()) StartPlaylistsReload();
        if (now - _remoteLibCheck >= 1.0) LoadBans();
    }
    if (_remote->WantLibrary() || now - _remoteLibCheck >= 1.0)
    {
        _remoteLibCheck = now;
        std::string sig = RemoteLibrarySig();
        if (sig != _remoteLibSig || _remote->WantLibrary())
        {
            _remoteLibSig = sig;
            _remote->PublishLibrary(RemoteLibrary());
        }
    }
    if (_remoteLiveAt < 0 || now - _remoteLiveAt >= 0.1)
    {
        _remoteLiveAt = now;
        std::string live = RemoteLive();
        if (live != _remoteLiveLast)
        {
            _remoteLiveLast = live;
            _remote->PublishLive(live);
        }
    }
}

// ------------------------------------------------------------------------------------------ the state

std::string MixerLab::RemoteLibrarySig() const
{
    // cheap: what the library is made of, hashed (rebuilt only when it changes)
    std::string s = _groupsStamp + "|" + _plStamp + "|" + _manifestStamp + "|";
    for (int k = 0; k < kSlots; k++) s += std::to_string(_parts[k].size()) + ",";
    for (auto& g : _groups) s += g.name + "\x01" + g.text + "\x02";
    for (auto& st : _sets) s += st.text + "\x02";
    for (auto& pl : _playlists)
    {
        s += pl.name + "\x01";
        for (auto& e : pl.entries) s += e.text + "\x02";
    }
    for (auto& b : _bans) s += b.text + "\x03";
    s += std::to_string(_encounters.size()) + "|" + std::to_string(_groupProblems.size()) + "|" + std::to_string(_plProblems.size());
    return std::to_string(std::hash<std::string>()(s));
}

std::string MixerLab::RemoteLibrary() const
{
    JsonOut j;
    j.Obj().KS("type", "library");
    j.KS("app", "VJ");
    j.KB("ready", _ready);
    j.Key("slots").Arr();
    for (int s = 0; s < kSlots; s++)
    {
        j.Obj().KS("key", SLOT_GROUPKEY[s]).KS("title", SLOT_TITLE[s]).KB("multi", !IsPick(s));
        j.Key("parts").Arr();
        for (auto& p : _parts[s])
        {
            j.Obj().KS("name", p.name).KS("label", p.label);
            if (!p.about.empty()) j.KS("about", p.about);
            if (!p.family.empty()) j.KS("family", p.family);
            if (!p.origin.empty()) j.KS("origin", p.origin);
            j.KN("cost", std::round(p.cost * 100) / 100); // information only: nothing in the designer picks by it
            if (!p.requires.empty())
            {
                j.Key("requires").Obj();
                for (int rs = 0; rs < kSlots; rs++)
                {
                    std::vector<std::string> names;
                    for (auto& r : p.requires)
                        if (r.first == rs && r.second >= 0 && r.second < static_cast<int>(_parts[rs].size())) names.push_back(_parts[rs][r.second].name);
                    if (!names.empty()) j.Key(SLOT_GROUPKEY[rs]).StrArr(names);
                }
                j.EndObj();
            }
            if (!p.stops.empty())
            {
                j.Key("stops").Arr();
                for (auto& c : p.stops)
                {
                    char b[16];
                    auto v = [](float f) { return static_cast<int>(std::lround(std::min(1.0f, std::max(0.0f, f)) * 255)); };
                    snprintf(b, sizeof(b), "#%02x%02x%02x", v(c[0]), v(c[1]), v(c[2]));
                    j.Str(b);
                }
                j.EndArr();
                if (p.steps) j.KB("steps", true);
            }
            j.EndObj();
        }
        j.EndArr().EndObj();
    }
    j.EndArr();
    auto specOut = [&](const Spec& sp, int s) {
        j.Obj().KB("given", sp.given).KB("any", sp.any);
        if (!sp.raw.empty()) j.KS("raw", sp.raw);
        j.Key("allowed").Arr();
        for (size_t i = 0; i < sp.allowed.size() && i < _parts[s].size(); i++)
            if (sp.allowed[i]) j.Str(_parts[s][i].name);
        j.EndArr();
        j.Key("always").Arr();
        for (size_t i = 0; i < sp.always.size() && i < _parts[s].size(); i++)
            if (sp.always[i]) j.Str(_parts[s][i].name);
        j.EndArr().EndObj();
    };
    auto rhythmOut = [&](const Rhythm& r) {
        j.Obj().KB("on", r.on).KS("preset", r.preset).KS("text", RhythmText(r)).KS("fields", RhythmFields(r));
        j.KS("pace", RHYTHM_PACES[std::max(0, std::min(6, r.pace))]).KN("size", r.size).KS("drop", r.drop);
        j.KB("bar1Fold", r.bar1Fold).KB("lastStutter", r.lastStutter).KB("energy", r.energy);
        j.Key("movers").Arr();
        for (int s = 0; s < kSlots; s++)
            if (r.movers[s]) j.Str(SLOT_GROUPKEY[s]);
        j.EndArr().EndObj();
    };
    auto sections = DesignerSections();
    j.Key("looks").Arr();
    for (auto& g : _groups)
    {
        j.Obj().KS("name", g.name).KS("text", g.text).KN("line", g.line).KS("thumb", SafeName(g.name) + ".png");
        j.KS("section", sections.count(Lower(g.name)) ? sections[Lower(g.name)] : std::string());
        j.Key("moods").Arr();
        for (int m : g.moods) j.Str(BogCouture::MoodName(m));
        j.EndArr();
        j.Key("rhythm");
        rhythmOut(g.rhythm);
        j.Key("near").StrArr(g.nearNames);
        j.Key("nearBlock").StrArr(g.nearBlock);
        j.Key("slots").Obj();
        for (int s = 0; s < kSlots; s++)
        {
            if (!g.slots[s].given) continue;
            j.Key(SLOT_GROUPKEY[s]);
            specOut(g.slots[s], s);
        }
        j.EndObj().EndObj();
    }
    j.EndArr();
    j.Key("sets").Arr();
    for (auto& st : _sets)
    {
        j.Obj().KS("name", st.name).KS("text", st.text).KN("line", st.line);
        j.Key("groups").StrArr(st.groups);
        j.Key("auto").Obj().KB("given", st.hasAuto).KN("seconds", st.autoSeconds).KN("drops", st.autoDrops).KN("bars", st.autoBars).EndObj();
        j.Key("moods").Arr();
        for (int m : st.moods) j.Str(BogCouture::MoodName(m));
        j.EndArr().EndObj();
    }
    j.EndArr();
    j.Key("playlists").Arr();
    for (auto& pl : _playlists)
    {
        j.Obj().KS("name", pl.name).KS("text", pl.text).KN("line", pl.line).KS("rule", pl.ruleText);
        j.KS("then", pl.thenKind + (pl.thenName.empty() ? "" : " " + pl.thenName));
        j.Key("entries").Arr();
        for (auto& e : pl.entries)
        {
            j.Obj().KS("label", e.label).KS("what", e.what).KS("text", e.text).KS("kind", e.kind).KS("rule", e.ruleText).KB("ownRule", e.ownRule).KN("line", e.line);
            if (!e.problem.empty()) j.KS("problem", e.problem);
            j.EndObj();
        }
        j.EndArr().EndObj();
    }
    j.EndArr();
    j.Key("encounters").Arr();
    for (auto& e : _encounters) j.Str(e.g.name);
    j.EndArr();
    // the never list: pairs no random pick puts together (the designer's generator keeps to it too)
    j.Key("never").Arr();
    for (auto& b : _bans)
    {
        auto nm = [&](int s, int i) { return i >= 0 && i < static_cast<int>(_parts[s].size()) ? _parts[s][i].name : std::string(); };
        j.Obj().KS("text", b.text).Key("a").Obj().KS("slot", SLOT_GROUPKEY[b.slotA]).KS("part", nm(b.slotA, b.a)).EndObj();
        j.Key("b").Obj().KS("slot", SLOT_GROUPKEY[b.slotB]).KS("part", nm(b.slotB, b.b)).EndObj().EndObj();
    }
    j.EndArr();
    j.Key("files").Obj().KS("groups", BaseName(_groupsFile)).KS("sets", BaseName(_setsFile)).KS("playlists", BaseName(_playlistsFile));
    j.KB("groupsRead", _groupsLoaded).KB("playlistsRead", _plLoaded).EndObj();
    j.Key("problems").Obj();
    j.Key("groups").StrArr(_groupProblems);
    j.Key("playlists").StrArr(_plProblems);
    j.EndObj();
    j.Key("moods").Arr();
    for (int m = 0; m < BogCouture::kMoods; m++) j.Str(BogCouture::MoodName(m));
    j.EndArr();
    j.Key("rhythmChoices").Obj();
    j.Key("presets").Arr();
    for (auto* p : RHYTHM_PRESETS) j.Str(p);
    j.EndArr().Key("paces").Arr();
    for (auto* p : RHYTHM_PACES) j.Str(p);
    j.EndArr().Key("sizes").Arr();
    for (auto* p : RHYTHM_SIZES) j.Str(p);
    j.EndArr().Key("drops").Arr();
    for (auto* p : RHYTHM_DROPS) j.Str(p);
    j.EndArr().EndObj();
    j.Key("react").StrArr({"kick", "snare", "hats", "bass"});
    j.EndObj();
    return j.s;
}

std::string MixerLab::RemoteLive() const
{
    JsonOut j;
    j.Obj().KS("type", "live");
    j.Key("lab").Obj().KB("on", _on).KB("ready", _ready).KS("preset", _currentPreset).KS("labPreset", _loadedFile).EndObj();
    auto name = [&](int s, int i) { return i >= 0 && i < static_cast<int>(_parts[s].size()) ? _parts[s][i].name : std::string(); };
    j.Key("combo").Obj();
    for (int s = 0; s < kSlots; s++)
    {
        j.Key(SLOT_GROUPKEY[s]);
        if (IsPick(s)) j.Str(name(s, _c.sel[s]));
        else
        {
            j.Arr();
            for (size_t i = 0; i < _parts[s].size() && i < 48; i++)
                if (_c.on[s] >> i & 1ull) j.Str(_parts[s][i].name);
            j.EndArr();
        }
    }
    j.EndObj();
    j.KS("text", _ready && _on ? Label(kSource, _c.sel[kSource]) + " / " + Label(kMotion, _c.sel[kMotion]) + " / " + Label(kLook, _c.sel[kLook]) +
                                     (_c.sel[kPalette] > 0 ? " / " + Label(kPalette, _c.sel[kPalette]) : "") +
                                     (_c.sel[kBack] > 0 ? "  over " + Label(kBack, _c.sel[kBack]) : "")
                               : _currentPreset);
    j.KS("from", _fromGroup);
    int lif = LookInForce();
    j.KS("lookInForce", lif >= 0 && lif < static_cast<int>(_groups.size()) ? _groups[lif].name : std::string());
    j.Key("encounter").Obj().KB("on", _encOn).KB("callback", _encCallback).KS("name", _encName).EndObj();
    j.Key("rows").Obj();
    for (int s = 0; s < kSlots; s++) j.KB(SLOT_GROUPKEY[s], _rollRow[s]);
    j.EndObj();
    j.Key("set").Arr();
    for (int g : ActiveGroups()) j.Str(_groups[g].name);
    j.EndArr();
    int ns = NamedSetNow();
    j.KS("namedSet", ns >= 0 ? _sets[ns].name : std::string());
    j.Key("auto").Obj().KB("on", _autoCycle).KS("mode", _autoDrops > 0 ? "drops" : _autoBars > 0 ? "bars" : "seconds");
    j.KN("seconds", AutoPeriod()).KN("drops", _autoDrops).KN("bars", _autoBars).KS("text", AutoText()).EndObj();
    j.Key("walk").Obj().KB("on", _walkOn).KS("look", _walkLook).KS("next", _walkNext).KN("elapsed", std::round(_walkElapsed));
    j.KN("dwell", std::round(_walkDwell)).KS("text", _walkOn ? WalkText() : std::string()).EndObj();
    j.KB("hold", _frozen);
    j.KB("calm", _calm);
    {
        int rl = -1;
        const Rhythm* r = RhythmInForce(rl);
        j.Key("rhythm").Obj().KB("on", r != nullptr).KS("look", rl >= 0 && rl < static_cast<int>(_groups.size()) ? _groups[rl].name : rl == -2 ? "the editor" : "");
        j.KS("text", r ? RhythmText(*r) : std::string()).KN("push", _rhythmPush).KN("energy", _energySeen).EndObj();
    }
    // smart auto-cycle: the switch, the score of what is on screen, its stay (bars since its source, look or back changed)
    j.Key("smart").Obj().KB("on", SmartOn()).KB("readOff", _sm.readOff).KB("valid", _sm.have && _sm.valid).KN("score", std::round(_sm.score * 100) / 100);
    j.KN("light", std::round(_sm.light * 100) / 100).KN("life", std::round(_sm.life * 100) / 100);
    j.KN("bars", _sm.have ? static_cast<double>(_barStarts - _sm.startBars) : 0.0).KN("stay", _sm.stayBars).KB("holding", SmartHolding());
    j.KS("text", SmartText()).EndObj();
    // Tears and Cuts: the amount, its step's name, what the lab presets were made with, and whether they are being made
    // active: what the lab presets have; next: the setting, when it waits for the next lab start ("" = none)
    {
        const bool pending = std::fabs(TearAmount() - _labTear) > 0.0005;
        j.Key("tear").Obj().KN("amount", TearAmount()).KS("name", TearName(TearAmount())).KN("lab", _labTear).KB("remaking", _labJob.valid());
        j.KS("active", TearName(_labTear)).KS("next", pending ? TearName(TearAmount()) : std::string()).EndObj();
    }
    const auto& t = _tempo;
    j.Key("tempo").Obj().KN("bpm", std::round(t.bpm * 10) / 10).KB("locked", t.locked).KB("found", t.everLocked).KB("tapped", t.manual);
    j.KN("beat", t.beatInBar + 1).KN("bar", t.barInPhrase + 1).KN("phase", std::round(t.phase * 100) / 100).KN("taps", t.taps);
    j.KN("confidence", std::round(t.confidence * 100) / 100).KN("octave", t.octave).KN("offsetMs", t.offsetMs).KS("text", TempoText()).EndObj();
    j.Key("gate").Obj().KB("on", GateOn()).KN("length", GateLength()).KS("name", GateLengthName()).EndObj(); // the beat gate
    j.Key("mood").Obj().KB("warm", _mood.warm).KS("mood", BogCouture::MoodName(_mood.mood)).KN("confidence", std::round(_mood.confidence * 100) / 100);
    j.KS("rising", BogCouture::MoodName(_mood.rising)).KB("breakdown", _mood.breakdown).KB("silent", _mood.silent);
    j.Key("scores").Obj();
    for (int m = 0; m < BogCouture::kMoods; m++) j.KN(BogCouture::MoodName(m), std::round(_mood.scores[m] * 100) / 100);
    j.EndObj();
    j.KB("drives", _config->getBool("moodDrives", false)).KS("chapter", _chapterName).KS("chapterMood", BogCouture::MoodName(_chapterMood));
    j.KB("chapterOnScreen", _chapterApplied).KS("text", MoodText(false)).EndObj();
    j.Key("intensity").Obj().KN("value", std::round(Intensity() * 100) / 100).KN("offset", _intensityOffset).KB("ramp", _config->getBool("intensityRamp", true)).EndObj();
    j.Key("levels").Obj();
    j.KN("kick", std::round(projectm_bc_get_q(_projectM, 1) * 100) / 100);
    j.KN("snare", std::round(projectm_bc_get_q(_projectM, 19) * 100) / 100);
    j.KN("hats", std::round(projectm_bc_get_q(_projectM, 21) * 100) / 100);
    j.KN("bass", std::round(projectm_bc_get_q(_projectM, 8) * 100) / 100);
    j.KN("energy", std::round(projectm_bc_get_q(_projectM, 22) * 100) / 100);
    j.KN("drop", std::round(projectm_bc_get_q(_projectM, 23) * 100) / 100);
    j.KN("rush", std::round(projectm_bc_get_q(_projectM, 25) * 100) / 100);
    j.KN("loudDb", std::round(_mood.f.loudDb));
    j.EndObj();
    j.Key("react").Obj();
    for (int i = 0; i < 4; i++) j.KN(REACT_NAMES[i], std::round(projectm_bc_get_react(i) * 100) / 100);
    j.EndObj();
    j.Key("flash").Obj().KN("lastSecond", _remoteFlashes).KN("cap", 2).KB("ok", _remoteFlashes <= 2.0).KN("drops", static_cast<double>(_drops)).EndObj();
    j.Key("frames").Obj().KN("fps", std::round(_fps)).KN("meanMs", std::round(_remoteLastMean * 10) / 10).KN("worstMs", std::round(_remoteLastWorst * 10) / 10).EndObj();
    j.Key("cost").Obj().KN("ms", std::round(CostOf(_c) * 10) / 10).KN("budget", CostBudget()).EndObj();
    {
        const bool hasPl = !_playlists.empty() && _plList >= 0 && _plList < static_cast<int>(_playlists.size());
        j.Key("playlist").Obj().KB("on", _plOn).KN("list", _plList).KS("name", hasPl ? _playlists[_plList].name : std::string());
        j.KN("index", _plIndex).KS("entry", _plOn ? _plCur.label : std::string()).KS("left", _plOn ? PlLeft() : std::string()).EndObj();
    }
    j.Key("pool").Obj().KB("on", _poolOn);
    j.Key("slots").Obj();
    if (_poolOn)
        for (int s = 0; s < kSlots; s++)
        {
            const Spec& sp = _pool.slots[s];
            if (!sp.given) continue;
            j.Key(SLOT_GROUPKEY[s]).Arr();
            for (size_t i = 0; i < _parts[s].size(); i++)
            {
                if (i < sp.always.size() && sp.always[i] && !IsPick(s)) j.Str("+" + _parts[s][i].name);
                else if (i < sp.allowed.size() && sp.allowed[i]) j.Str(_parts[s][i].name);
            }
            j.EndArr();
        }
    j.EndObj().EndObj();
    j.Key("toast").Obj().KS("label", _lastToastLabel).KS("value", _lastToastValue).KN("seq", static_cast<double>(_toastSeq)).EndObj();
    j.Key("settings").Obj();
    for (auto& d : REMOTE_SETTINGS)
    {
        if (d.type == 'n') j.KN(d.key, _config->getDouble(d.key, 0.0));
        else if (d.type == 'b') j.KB(d.key, _config->getBool(d.key, std::string(d.key) == "encounters" || std::string(d.key) == "noRepeat" ||
                                                                       std::string(d.key) == "intensityRamp" || std::string(d.key) == "backRamp" ||
                                                                       std::string(d.key) == "phraseAccents" || std::string(d.key) == "rhythmEnergy" ||
                                                                       std::string(d.key) == "autoUsesSet" || std::string(d.key) == "toasts" ||
                                                                       std::string(d.key) == "scoreDrives" || std::string(d.key) == "scorePicks"));
        else j.KS(d.key, _config->getString(d.key, ""));
    }
    j.EndObj();
    j.KB("editorOpen", _led.open);
    j.EndObj();
    return j.s;
}

// ------------------------------------------------------------------------------------------ the commands

int MixerLab::RemotePart(int slot, const Poco::Dynamic::Var& v) const
{
    if (slot < 0 || slot >= kSlots) return -1;
    int n = static_cast<int>(_parts[slot].size());
    if (v.isNumeric())
    {
        int i = v.convert<int>();
        return i >= 0 && i < n ? i : -1;
    }
    std::string w = Trim(v.convert<std::string>());
    for (int i = 0; i < n; i++)
        if (_parts[slot][i].name == w) return i;
    std::string lw = Lower(w);
    for (int i = 0; i < n; i++)
        if (Lower(_parts[slot][i].name) == lw || Lower(_parts[slot][i].label) == lw) return i;
    if ((slot == kBack || slot == kPalette) && (lw == "none" || lw == "original")) return 0;
    return -1;
}

bool MixerLab::RemoteSpec(int slot, const std::vector<std::string>& tokens, Spec& sp, std::string& error) const
{
    // the groups' own syntax, as a list: a name, * (every part), owl* (every part starting owl), !name (not this one),
    // +name (folds and posts: always on). An empty list: folds / posts none at all, a pick slot left open.
    size_t n = _parts[slot].size();
    sp = Spec();
    sp.allowed.assign(n, 0);
    sp.always.assign(n, 0);
    sp.raw = Join(tokens, ",");
    if (tokens.empty())
    {
        sp.given = !IsPick(slot);
        return true;
    }
    sp.given = true;
    for (auto tok : tokens)
    {
        tok = Trim(tok);
        if (tok.empty()) continue;
        bool no = tok[0] == '!', always = tok[0] == '+';
        if (no || always) tok = tok.substr(1);
        std::vector<size_t> hit;
        if (tok == "*") for (size_t i = 0; i < n; i++) hit.push_back(i);
        else if (tok.size() > 1 && tok.back() == '*')
        {
            std::string pre = Lower(tok.substr(0, tok.size() - 1));
            for (size_t i = 0; i < n; i++)
                if (Lower(_parts[slot][i].name).rfind(pre, 0) == 0) hit.push_back(i);
        }
        else
        {
            int i = RemotePart(slot, Poco::Dynamic::Var(tok));
            if (i < 0)
            {
                error = std::string("no ") + SLOT_GROUPKEY[slot] + " called " + tok;
                return false;
            }
            hit.push_back(static_cast<size_t>(i));
        }
        for (size_t i : hit)
        {
            if (no) sp.allowed[i] = sp.always[i] = 0;
            else
            {
                sp.allowed[i] = 1;
                if (always && !IsPick(slot)) sp.always[i] = 1;
            }
        }
    }
    sp.any = std::all_of(sp.allowed.begin(), sp.allowed.end(), [](char c) { return c != 0; }) &&
             std::none_of(sp.always.begin(), sp.always.end(), [](char c) { return c != 0; });
    if (IsPick(slot) && std::none_of(sp.allowed.begin(), sp.allowed.end(), [](char c) { return c != 0; }))
    {
        error = std::string("nothing left for ") + SLOT_GROUPKEY[slot];
        return false;
    }
    return true;
}

bool MixerLab::RemoteGroup(Poco::JSON::Object::Ptr slots, Group& g, std::string& error) const
{
    // {"source": ["puca","owl*"], "folds": ["+tape","mirror"], "palette": "*"} -> a group (a look) not in any file
    g = Group();
    g.name = "Phone pool";
    for (int s = 0; s < kSlots; s++)
    {
        g.slots[s].allowed.assign(_parts[s].size(), 0);
        g.slots[s].always.assign(_parts[s].size(), 0);
    }
    if (!slots) return true;
    std::vector<std::string> keys;
    slots->getNames(keys);
    for (auto& k : keys)
    {
        int s = RemoteSlot(k);
        if (s < 0)
        {
            error = "no slot called " + k;
            return false;
        }
        if (slots->isNull(k)) continue; // left open
        if (!RemoteSpec(s, ArgList(slots, k), g.slots[s], error)) return false;
    }
    return true;
}

void MixerLab::RemotePoolPick(const Group& pool, bool forAuto)
{
    // the lab's own pick (the set rule, locked rows, the intensity, the night's memory, the cost budget, NEVER pairs),
    // with this one group as the whole set for the moment
    std::vector<char> on = _groupOn;
    _groups.push_back(pool);
    _groupOn.assign(_groups.size(), 0);
    _groupOn.back() = 1;
    bool noEnc = _pickNoEncounter;
    _pickNoEncounter = true;
    _inPoolPick = true;
    Pick(forAuto);
    _inPoolPick = false;
    _pickNoEncounter = noEnc;
    _groups.pop_back();
    _groupOn = on;
}

std::string MixerLab::RemoteCommand(const std::string& body)
{
    JsonOut out;
    Poco::JSON::Object::Ptr o;
    std::string rid;
    auto fail = [&](const std::string& why) {
        JsonOut e;
        e.Obj().KS("type", "result").KB("ok", false).KS("error", why);
        if (!rid.empty()) e.Key("rid").Raw(rid);
        e.EndObj();
        poco_information(_logger, "remote: refused: " + why);
        return e.s;
    };
    try
    {
        o = Poco::JSON::Parser().parse(body).extract<Poco::JSON::Object::Ptr>();
    }
    catch (...)
    {
        return fail("not JSON");
    }
    if (!o) return fail("not a JSON object");
    if (o->has("rid"))
    {
        auto v = o->get("rid");
        rid = v.isString() ? "\"" + v.convert<std::string>() + "\"" : v.convert<std::string>();
        for (char c : rid)
            if (!isalnum(static_cast<unsigned char>(c)) && c != '"' && c != '-' && c != '_' && c != '.') return fail("bad rid");
    }
    std::string cmd = ArgStr(o, "cmd");
    long toastsBefore = _toastSeq;
    _remoteQuiet = !_config->getBool("remoteToasts", false);
    std::string error, said;
    JsonOut extra; // anything a command returns
    bool hasExtra = false;
    auto needLab = [&]() -> bool {
        if (!_on) EnterLab();
        if (!_on || !_ready)
        {
            error = "the lab is not ready yet";
            return false;
        }
        return true;
    };
    auto slotArg = [&](const char* k) -> int {
        int s = RemoteSlot(ArgStr(o, k));
        if (s < 0) error = "no slot called " + ArgStr(o, k) + " (source motion folds look palette posts back backstyle backswap backpal)";
        return s;
    };
    poco_information(_logger, "remote: " + (body.size() > 300 ? body.substr(0, 300) + "..." : body));
    // the first write of a run from the phone or the designer: a copy of every one of his files first
    static const std::set<std::string> writers = {"save", "set.save", "look.save", "look.delete", "look.rename", "look.duplicate",
                                                  "look.merge", "look.move", "looks.add", "never", "love"};
    if (writers.count(cmd) || cmd.rfind("set.", 0) == 0 || cmd.rfind("playlist.", 0) == 0 || cmd.rfind("never.", 0) == 0)
        if (cmd != "set.recall" && cmd != "set.clear") DesignerSessionBackup();

    if (cmd == "state")
    {
        _remoteLibSig.clear(); // the library goes out again too
        extra.Obj().Key("live").Raw(RemoteLive()).Key("library").Raw(RemoteLibrary()).EndObj();
        hasExtra = true;
    }
    else if (cmd == "lab")
    {
        bool want = ArgBool(o, "on", !_on);
        if (want && !_on) EnterLab();
        else if (!want && _on) LeaveLab(true);
    }
    else if (cmd == "set" || cmd == "toggle")
    {
        // one slot: a pick slot to a part, or folds / posts: "on": [names] (exactly those), or one part on / off / flipped
        int s = slotArg("slot");
        if (s >= 0 && needLab())
        {
            if (IsPick(s) || cmd == "toggle" || o->has("part"))
            {
                int i = RemotePart(s, o->has("part") ? o->get("part") : Poco::Dynamic::Var(""));
                if (i < 0) error = std::string("no ") + SLOT_GROUPKEY[s] + " called " + ArgStr(o, "part");
                else if (IsPick(s)) SetPart(s, i);
                else
                {
                    bool isOn = i < 48 && (_c.on[s] >> i & 1ull);
                    bool want = cmd == "toggle" ? !isOn : ArgBool(o, "on", !isOn);
                    if (want != isOn) TogglePart(s, i);
                }
            }
            else
            {
                Poco::JSON::Object::Ptr c = new Poco::JSON::Object;
                c->set(SLOT_GROUPKEY[s], o->get("on"));
                o->set("combo", c);
                cmd = "combo";
            }
        }
    }
    if (cmd == "combo" && error.empty())
    {
        // several slots at once: {"combo": {"source": "puca", "folds": ["mirror"], "back": "none"}}
        if (needLab())
        {
            Poco::JSON::Object::Ptr c = o->getObject("combo");
            if (!c) error = "combo: an object of slot: part";
            Combo nc = _c;
            std::vector<std::string> keys;
            if (c) c->getNames(keys);
            bool backTouched = false, sourceTouched = false;
            for (auto& k : keys)
            {
                int s = RemoteSlot(k);
                if (s < 0) { error = "no slot called " + k; break; }
                if (IsPick(s))
                {
                    int i = RemotePart(s, c->get(k));
                    if (i < 0) { error = std::string("no ") + SLOT_GROUPKEY[s] + " called " + c->get(k).convert<std::string>(); break; }
                    nc.sel[s] = i;
                }
                else
                {
                    nc.on[s] = 0;
                    for (auto& name : ArgList(c, k))
                    {
                        int i = RemotePart(s, Poco::Dynamic::Var(name));
                        if (i < 0 || i >= 48) { error = std::string("no ") + SLOT_GROUPKEY[s] + " called " + name; break; }
                        nc.on[s] |= 1ull << i;
                    }
                }
                backTouched = backTouched || IsBackSlot(s);
                sourceTouched = sourceTouched || s == kSource;
            }
            if (error.empty())
            {
                RequiresFix(nc, -1, -1, true);
                _c = nc;
                _fromGroup.clear();
                if (sourceTouched) _encOn = false;
                if (backTouched) EndEncounter(false), _encRestore = false;
                for (int s = 0; s < kSlots; s++) _scrollTo[s] = true;
                FitToLab(-1, -1);
                Push();
                Remember();
                poco_information(_logger, "remote: combination " + Combo2Text());
            }
        }
    }
    else if (cmd == "step")
    {
        int s = slotArg("slot");
        if (s >= 0 && needLab())
        {
            if (IsPick(s)) Step(s, ArgNum(o, "dir", 1) < 0 ? -1 : +1, ArgBool(o, "jump", false));
            else error = "step: a pick slot (folds and posts: set or toggle)";
        }
    }
    else if (cmd == "random" || cmd == "next")
    {
        if (needLab())
        {
            if (o->has("slots"))
            {
                Group g;
                if (RemoteGroup(o->getObject("slots"), g, error))
                {
                    g.name = "Phone pick";
                    RemotePoolPick(g, false);
                }
            }
            else
            {
                // smart auto-cycle: Random soon after the picture changed by itself counts against what was on screen
                if (Now() - _sm.autoAt < 20.0)
                {
                    ScoreMark(0.1, 3.0, "the phone's Random within 20 s of an automatic change");
                    _sm.autoAt = -100; // once: its own pick is not automatic
                }
                Pick(false); // R (from the pool, while it is on)
            }
        }
    }
    else if (cmd == "previous") { if (needLab()) PreviousCombo(); }
    else if (cmd == "pool")
    {
        // a pool of allowed parts every random pick draws from (R, auto-cycle, the phone), until it is turned off
        if (!ArgBool(o, "on", true))
        {
            _poolOn = false;
            poco_information(_logger, "remote: the pool is off");
        }
        else if (needLab())
        {
            Group g;
            if (RemoteGroup(o->getObject("slots"), g, error))
            {
                _pool = g;
                _poolOn = true;
                if (_walkOn) WalkToggle(false, "the phone's pool");
                _groupOn.assign(_groups.size(), 0); // the pool is the set now (a look's rhythm would hold auto-cycle)
                _recalledSet = -1;
                NewChapterRamp();
                poco_information(_logger, "remote: the pool is on");
                if (ArgBool(o, "pick", true)) RemotePoolPick(_pool, false);
            }
        }
    }
    else if (cmd == "look.play")
    {
        std::string n = ArgStr(o, "name");
        if (needLab())
        {
            if (GroupIndex(n) < 0) error = "no look called " + n;
            else
            {
                _poolOn = false;
                PlayLook(n, "the phone");
            }
        }
    }
    else if (cmd == "group.toggle" || cmd == "group.solo")
    {
        int g = GroupIndex(ArgStr(o, "name"));
        if (g < 0) error = "no look called " + ArgStr(o, "name");
        else if (needLab())
        {
            _poolOn = false;
            if (cmd == "group.solo")
            {
                _groupOn.assign(_groups.size(), 0);
                _recalledSet = -1;
            }
            if (cmd == "group.solo" || o->has("on") == false || ArgBool(o, "on", true) != (_groupOn[g] != 0)) ToggleGroup(g);
            if (ArgBool(o, "pick", cmd == "group.solo")) Pick(false);
        }
    }
    else if (cmd == "set.clear") { _poolOn = false; ClearSet(); }
    else if (cmd == "set.recall")
    {
        std::string n = Lower(ArgStr(o, "name"));
        int idx = -1;
        for (size_t i = 0; i < _sets.size(); i++)
            if (Lower(_sets[i].name) == n) idx = static_cast<int>(i);
        if (o->has("dir")) { _poolOn = false; RecallSet(ArgNum(o, "dir", 1) < 0 ? -1 : +1); }
        else if (idx < 0) error = "no named set called " + ArgStr(o, "name");
        else
        {
            // RecallSet steps from the set recalled last: start it one before this one
            _poolOn = false;
            _groupOn.assign(_groups.size(), 0);
            _recalledSet = idx - 1;
            RecallSet(+1);
        }
        if (error.empty() && ArgBool(o, "pick", true) && needLab()) Pick(false);
    }
    else if (cmd == "set.save")
    {
        std::string n = SaveSetAsNamed();
        if (n.empty()) error = "turn some looks on first";
        else extra.Obj().KS("name", n).EndObj(), hasExtra = true;
    }
    else if (cmd == "playlist")
    {
        static const std::map<std::string, std::string> acts = {{"toggle", "playlist"}, {"next", "playlist_next"}, {"prev", "playlist_prev"},
                                                                 {"previous", "playlist_prev"}, {"restart", "playlist_restart"},
                                                                 {"pick_next", "playlist_pick_next"}, {"pick_prev", "playlist_pick_prev"},
                                                                 {"add", "playlist_add"}, {"rule", "playlist_rule"}, {"up", "playlist_up"},
                                                                 {"down", "playlist_down"}, {"remove", "playlist_remove"}};
        std::string a = ArgStr(o, "action");
        if (o->has("list"))
        {
            int li = -1;
            auto v = o->get("list");
            if (v.isNumeric()) li = v.convert<int>();
            else
                for (size_t i = 0; i < _playlists.size(); i++)
                    if (Lower(_playlists[i].name) == Lower(v.convert<std::string>())) li = static_cast<int>(i);
            if (li < 0 || li >= static_cast<int>(_playlists.size())) error = "no such playlist";
            else if (li != _plList) PlPickIndex(li);
        }
        if (error.empty() && o->has("entry"))
        {
            int e = static_cast<int>(ArgNum(o, "entry", 0));
            if (_playlists.empty() || e < 0 || e >= static_cast<int>(_playlists[_plList].entries.size())) error = "no such entry";
            else
            {
                if (!_plOn) _plAnnounce = true;
                PlStart(e, +1, "the phone");
            }
        }
        else if (error.empty() && (a == "on" || a == "off"))
        {
            if ((a == "on") != _plOn) PlaylistAction("playlist");
        }
        else if (error.empty() && !a.empty())
        {
            auto it = acts.find(a);
            if (it == acts.end()) error = "playlist: no action " + a;
            else PlaylistAction(it->second);
        }
    }
    else if (cmd == "chapter")
    {
        std::string m = ArgStr(o, "mood");
        if (m.empty() || m == "next") MoodAction("chapter_next");
        else
        {
            int mood = BogCouture::MoodFromName(m);
            if (mood < 0) error = "no mood called " + m;
            else if (needLab()) ApplyChapter(mood, "the phone", true);
        }
    }
    else if (cmd == "drop") { if (needLab()) DoAction("drop", false); }
    else if (cmd == "rows")
    {
        if (ArgStr(o, "all") == "on" || ArgBool(o, "allOn", false)) AllRowsOn();
        else
        {
            int s = slotArg("slot");
            if (s >= 0) SetRow(s, !ArgBool(o, "locked", _rollRow[s]), true);
        }
    }
    else if (cmd == "auto")
    {
        std::string mode = ArgStr(o, "mode");
        if (ArgBool(o, "cycle", false)) CycleAutoMode();
        if (mode == "seconds") _autoDrops = 0, _autoBars = 0;
        else if (mode == "drops") _autoDrops = std::max(1, std::min(16, static_cast<int>(ArgNum(o, "value", 1)))), _autoBars = 0;
        else if (mode == "bars") _autoBars = std::max(1, std::min(64, static_cast<int>(ArgNum(o, "value", 8)))), _autoDrops = 0;
        else if (!mode.empty()) error = "auto: mode is seconds, drops or bars";
        if (o->has("seconds"))
        {
            double sec = std::max(1.0, std::min(600.0, ArgNum(o, "seconds", 8)));
            _config->setDouble("autoSeconds", sec);
            if (ArgBool(o, "save", false)) SaveSetting("autoSeconds", Fmt(sec));
        }
        if (o->has("on") || !mode.empty())
        {
            _autoCycle = ArgBool(o, "on", true);
            _lastAuto = Now();
            _autoDropCount = 0;
            poco_information(_logger, std::string("remote: auto-cycle ") + (_autoCycle ? "on, " + AutoText() : "off"));
        }
    }
    else if (cmd == "walk")
    {
        std::string a = ArgStr(o, "action");
        if (a == "next") DoAction("walk_next", false);
        else if (a == "stay") DoAction("walk_stay", false);
        else
        {
            bool on = ArgBool(o, "on", !_walkOn);
            if (on) _poolOn = false;
            WalkToggle(on, "the phone");
        }
    }
    else if (cmd == "smart")
    {
        // smart auto-cycle on / off ({"on": true}, or {} to flip it); kept in the settings file like the panel's button
        SetSmart(ArgBool(o, "on", !SmartOn()), "the phone");
    }
    else if (cmd == "tear")
    {
        // Tears and Cuts: {"step": "A lot"} (Off, A little, Some, A lot, Full) or {"amount": 0.65}; the lab is made again
        const std::string step = ArgStr(o, "step");
        double amount = -1;
        for (const TearStep& t : TEAR_STEPS)
            if (step == t.name) amount = t.amount;
        if (amount < 0 && !step.empty()) error = "tear: the steps are Off, A little, Some, A lot and Full";
        else SetTear(amount >= 0 ? amount : ArgNum(o, "amount", TearAmount()), "the phone");
    }
    else if (cmd == "hold")
    {
        bool want = ArgBool(o, "on", !_frozen);
        if (want != _frozen)
        {
            MoodAction("look_hold");
            _holdHeld = false; // not a key held down
        }
    }
    else if (cmd == "tempo")
    {
        static const std::map<std::string, std::string> acts = {{"tap", "tempo_tap"}, {"auto", "tempo_auto"}, {"halve", "tempo_halve"},
                                                                 {"double", "tempo_double"}, {"bar1", "bar_one"}, {"beat1", "beat_one"},
                                                                 {"earlier", "nudge_earlier"}, {"later", "nudge_later"},
                                                                 {"beat_back", "beat_back"}, {"beat_on", "beat_on"}};
        auto it = acts.find(ArgStr(o, "action"));
        if (it == acts.end()) error = "tempo: tap auto halve double bar1 beat1 earlier later beat_back beat_on";
        else TempoAction(it->second);
    }
    else if (cmd == "gate.toggle") SetGate(ArgBool(o, "on", !GateOn()), GateLength()); // the beat gate: {"on": true / false}, or the other way
    else if (cmd == "gate.length")
    {
        // the gate's length: {"length": "short" / "medium" / "long", or 0.05 .. 1}; without one, the next of the three
        if (!o->has("length")) GateAction("gate_length");
        else
        {
            std::string n = Lower(ArgStr(o, "length"));
            double v = ArgNum(o, "length", 0);
            for (size_t i = 0; i < sizeof(GATE_LENGTHS) / sizeof(GATE_LENGTHS[0]); i++)
                if (n == GATE_LENGTH_NAMES[i]) v = GATE_LENGTHS[i];
            if (v < 0.05 || v > 1.0) error = "gate.length: short, medium, long, or 0.05 to 1";
            else SetGate(GateOn(), v);
        }
    }
    else if (cmd == "intensity")
    {
        if (o->has("dir")) MoreLess(ArgNum(o, "dir", 1) < 0 ? -1 : +1);
        else if (o->has("value"))
        {
            // where the ramp is now, moved to this (0 .. 1.5); the ramp keeps rising under it
            double want = std::max(0.0, std::min(1.5, ArgNum(o, "value", 1.0)));
            _intensityOffset = 0;
            _intensityOffset = std::max(-1.5, std::min(1.5, want - Intensity()));
            poco_information(_logger, Poco::format("remote: intensity %.2f", Intensity()));
        }
        else error = "intensity: value (0-1.5) or dir (+1 / -1)";
    }
    else if (cmd == "react")
    {
        // the reactivity gains (0..1): what the picture sees of the kick, snare, hats and bass (libprojectM patch)
        for (int i = 0; i < 4; i++)
            if (o->has(REACT_NAMES[i])) projectm_bc_set_react(i, ArgNum(o, REACT_NAMES[i], 1.0));
        std::vector<std::string> v;
        for (int i = 0; i < 4; i++) v.push_back(std::string(REACT_NAMES[i]) + "=" + Fmt(projectm_bc_get_react(i)));
        poco_information(_logger, "remote: react " + Join(v, " "));
        if (ArgBool(o, "save", false)) SaveSetting("react", Join(v, " "));
    }
    else if (cmd == "setting")
    {
        std::string k = ArgStr(o, "key");
        const RemoteSettingDef* d = nullptr;
        for (auto& x : REMOTE_SETTINGS)
            if (k == x.key) d = &x;
        if (!d) error = "setting: not one the remote may change: " + k;
        else if (!o->has("value")) error = "setting: a value";
        else
        {
            std::string v;
            if (d->type == 'n') v = Fmt(std::max(d->lo, std::min(d->hi, ArgNum(o, "value", 0))));
            else if (d->type == 'b') v = ArgBool(o, "value", false) ? "true" : "false";
            else v = ArgStr(o, "value");
            _config->setString(k, v); // the lab reads its settings as it goes (moodDrives: ReadMood sees the change)
            if (ArgBool(o, "save", false)) SaveSetting(k, v);
            poco_information(_logger, "remote: setting " + k + " = " + v);
        }
    }
    else if (cmd == "save")
    {
        if (needLab()) DoAction("save", false); // saved_mixes.txt, as Return
    }
    else if (cmd == "look.save")
    {
        // the look editor's own save (EdSeed, the ticks, EdSave: backups, thumbnail, rewrites a line or appends one),
        // without opening the editor on the screen. base: the look to edit (else a new one from the screen); slots: the
        // rows to set, as the groups' syntax in a list (null: the row left open); moods; rhythm; near; asNew.
        if (_led.open) error = "the look editor is open on the laptop: close it first";
        else if (needLab())
        {
            std::string base = ArgStr(o, "base");
            if (!base.empty() && GroupIndex(base) < 0) error = "no look called " + base;
            else
            {
                LookEd keep = _led;
                EdSeed(base, base.empty());
                std::string name = ArgStr(o, "name");
                if (!name.empty()) snprintf(_led.name, sizeof(_led.name), "%s", name.c_str());
                Poco::JSON::Object::Ptr slots = o->getObject("slots");
                std::vector<std::string> keys;
                if (slots) slots->getNames(keys);
                for (auto& k : keys)
                {
                    int s = RemoteSlot(k);
                    if (s < 0) { error = "no slot called " + k; break; }
                    LookSnap& c = _led.cur;
                    c.touched[s] = true;
                    if (slots->isNull(k))
                    {
                        std::fill(c.tick[s].begin(), c.tick[s].end(), 0);
                        c.given[s] = false;
                        continue;
                    }
                    Spec sp;
                    if (!RemoteSpec(s, ArgList(slots, k), sp, error)) break;
                    for (size_t i = 0; i < c.tick[s].size(); i++) c.tick[s][i] = sp.always[i] ? 2 : sp.allowed[i] ? 1 : 0;
                    c.given[s] = sp.given;
                }
                if (o->has("moods"))
                {
                    for (bool& m : _led.cur.mood) m = false;
                    for (auto& m : ArgList(o, "moods"))
                    {
                        int mi = BogCouture::MoodFromName(m);
                        if (mi < 0) { error = "no mood called " + m; break; }
                        _led.cur.mood[mi] = true;
                    }
                }
                if (o->has("rhythm"))
                {
                    Rhythm& r = _led.cur.rh;
                    auto rv = o->get("rhythm");
                    Poco::JSON::Object::Ptr ro = rv.type() == typeid(Poco::JSON::Object::Ptr) ? rv.extract<Poco::JSON::Object::Ptr>() : nullptr;
                    std::string preset = ro ? ArgStr(ro, "preset", "custom") : rv.isEmpty() ? std::string("none") : rv.convert<std::string>();
                    PresetInto(r, preset == "custom" ? std::string("custom") : preset);
                    if (preset == "custom") r.on = true;
                    if (ro)
                    {
                        std::string pace = ArgStr(ro, "pace");
                        for (int i = 0; i < 7; i++)
                            if (pace == RHYTHM_PACES[i]) r.pace = i;
                        std::string size = ArgStr(ro, "size");
                        for (int i = 0; i < 4; i++)
                            if (size == RHYTHM_SIZES[i]) r.size = i + 1;
                        if (ro->has("drop")) r.drop = ArgStr(ro, "drop") == "nothing" ? "" : ArgStr(ro, "drop");
                        if (ro->has("movers"))
                        {
                            for (bool& m : r.movers) m = false;
                            for (auto& m : ArgList(ro, "movers"))
                                if (RemoteSlot(m) >= 0) r.movers[RemoteSlot(m)] = true;
                        }
                        r.bar1Fold = ArgBool(ro, "bar1Fold", r.bar1Fold);
                        r.lastStutter = ArgBool(ro, "lastStutter", r.lastStutter);
                        r.energy = ArgBool(ro, "energy", r.energy);
                    }
                }
                if (o->has("near")) snprintf(_led.nearText, sizeof(_led.nearText), "%s", Join(ArgList(o, "near"), ",").c_str());
                if (error.empty())
                {
                    std::string line = EdLine();
                    if (EdSave(ArgBool(o, "asNew", base.empty())))
                    {
                        std::string saved = Trim(_led.name), setErr;
                        if (!ArgBool(o, "thumb", true)) _thumbWant.clear(); // the screen is not this look (made off screen)
                        // the designer: into a named set as well
                        std::string into = Trim(ArgStr(o, "set"));
                        if (!into.empty()) DesignerSetAdd(into, {saved}, setErr);
                        extra.Obj().KS("name", saved).KS("line", line);
                        if (!setErr.empty()) extra.KS("warning", setErr);
                        extra.EndObj();
                        hasExtra = true;
                    }
                    else error = "not saved: " + _lastToastValue;
                }
                _led = keep; // the editor as it was (closed)
            }
        }
    }
    else if (cmd == "look.delete") { if (!DeleteLook(ArgStr(o, "name"))) error = "not deleted: " + ArgStr(o, "name"); }
    else if (cmd == "look.rename") { if (!RenameLook(ArgStr(o, "name"), ArgStr(o, "to"))) error = "not renamed: " + _lastToastValue; }
    else if (cmd == "look.duplicate") { if (!DuplicateLook(ArgStr(o, "name"))) error = "not duplicated"; }
    else if (cmd == "look.merge") { if (!MergeLooks(ArgList(o, "names"), ArgStr(o, "to"))) error = "not merged: " + _lastToastValue; }
    else if (cmd == "love") { if (needLab()) LoveNow(); }
    else if (cmd == "never") { if (needLab()) NeverNow(); }
    else if (cmd == "encounter") { if (needLab()) EncounterAction(ArgBool(o, "callback", false) ? "callback_now" : "encounter_now"); }
    else if (cmd == "memory.reset") MoodAction("memory_reset");
    else if (cmd == "action")
    {
        // any action in keys.txt, as if its key were pressed (except the ones that open windows on the screen)
        std::string a = ArgStr(o, "name");
        bool known = _keys.count(a) > 0;
        if (!known || a == "hud" || a == "peek" || a == "look_editor" || a == "group_save" || a == "key_card" || a == "fullscreen" ||
            a.rfind("ed_", 0) == 0)
            error = "action: not one the remote may press: " + a;
        else DoAction(a, ArgBool(o, "shift", false));
    }
    else if (cmd.rfind("set.", 0) == 0 || cmd.rfind("playlist.", 0) == 0 || cmd.rfind("never.", 0) == 0 || cmd == "looks.add" ||
             cmd == "look.move" || cmd == "design.backup")
    {
        // the browser designer (MixerLabDesigner.inc)
        std::string x = DesignerCommand(cmd, o, error);
        if (!x.empty()) extra.s = x, hasExtra = true;
    }
    else if (cmd != "combo" && cmd != "set" && cmd != "toggle" && cmd != "state" && cmd != "lab")
        error = cmd.empty() ? "no cmd" : "no command called " + cmd;

    _remoteQuiet = false;
    _remoteQuietUntil = Now() + 0.3; // a toast from the frames right after (the drop's) stays off the screen too
    if (_toastSeq != toastsBefore) said = _lastToastLabel + (_lastToastValue.empty() ? "" : "  " + _lastToastValue);
    if (!error.empty()) return fail(error);
    JsonOut r;
    r.Obj().KS("type", "result").KB("ok", true).KS("cmd", cmd);
    if (!rid.empty()) r.Key("rid").Raw(rid);
    if (!said.empty()) r.KS("said", said);
    if (hasExtra) r.Key("data").Raw(extra.s);
    r.EndObj();
    return r.s;
}

#include "MixerLabDesigner.inc"
