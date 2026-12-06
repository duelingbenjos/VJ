// The browser designer's writes (app/REMOTE.txt, DESIGNER). Included at the end of MixerLabRemote.inc; runs on the
// render thread like every remote command. Named sets (mixer_sets.txt), playlists (mixer_playlists.txt), many looks at
// once (mixer_groups.txt) and the never list (mixer_never.txt): each write finds its lines by NAME in the file as it is
// now (never by a line number read earlier, so a file edited by hand or a reload still running cannot shift it), keeps
// a timestamped copy first (backups/, and once a run the whole lot in backups/session_<time>/), and writes the whole
// file to a .tmp that is renamed into place. Deleting needs "confirm": true (the page asks first).

namespace {

std::vector<std::string> DLines(const std::string& text)
{
    std::vector<std::string> v;
    std::istringstream in(text);
    std::string l;
    while (std::getline(in, l))
    {
        if (!l.empty() && l.back() == '\r') l.pop_back();
        v.push_back(l);
    }
    return v;
}

/// The line without its # comment.
std::string DBody(const std::string& line)
{
    size_t h = line.find('#');
    return h == std::string::npos ? line : line.substr(0, h);
}

std::string DComment(const std::string& line)
{
    size_t h = line.find('#');
    return h == std::string::npos ? std::string() : Trim(line.substr(h));
}

bool DIndented(const std::string& line)
{
    return !line.empty() && (line[0] == ' ' || line[0] == '\t');
}

/// "Name: ..." (a look in mixer_groups.txt, a set in mixer_sets.txt): the name, or "".
std::string DName(const std::string& line)
{
    if (DIndented(line)) return "";
    std::string b = DBody(line);
    size_t c = b.find(':');
    if (Trim(b).empty() || c == std::string::npos) return "";
    return Trim(b.substr(0, c));
}

int DFindNamed(const std::vector<std::string>& lines, const std::string& name)
{
    std::string want = Lower(Trim(name));
    for (size_t i = 0; i < lines.size(); i++)
        if (!DName(lines[i]).empty() && Lower(DName(lines[i])) == want) return static_cast<int>(i);
    return -1;
}

/// A playlist's name line ("Warm-up:" then a space or the end; mixer.py parse_playlists).
bool DPlHeader(const std::string& line, std::string* name = nullptr)
{
    std::string b = DBody(line);
    while (!b.empty() && isspace(static_cast<unsigned char>(b.back()))) b.pop_back();
    if (b.empty() || isspace(static_cast<unsigned char>(b[0])) || b[0] == ':') return false;
    size_t c = b.find(':');
    if (c == std::string::npos || (c + 1 < b.size() && !isspace(static_cast<unsigned char>(b[c + 1])))) return false;
    std::string lw = Lower(b);
    for (const char* f : {"set", "groups", "preset"})
    {
        std::string k = f;
        if (lw.rfind(k, 0) == 0 && Trim(lw.substr(k.size())).rfind("=", 0) == 0) return false;
    }
    if (name) *name = Trim(b.substr(0, c));
    return true;
}

int DFindPl(const std::vector<std::string>& lines, const std::string& name)
{
    std::string want = Lower(Trim(name)), n;
    for (size_t i = 0; i < lines.size(); i++)
        if (DPlHeader(lines[i], &n) && Lower(n) == want) return static_cast<int>(i);
    return -1;
}

/// A playlist's lines: its name line, its first and last entries (-1: none).
struct DBlock
{
    int head{-1}, first{-1}, last{-1};
    int End() const { return last >= 0 ? last : head; }
};

DBlock DPlBlock(const std::vector<std::string>& lines, int head)
{
    DBlock b;
    b.head = head;
    for (size_t i = static_cast<size_t>(head) + 1; i < lines.size(); i++)
    {
        if (DPlHeader(lines[i])) break;
        if (Trim(DBody(lines[i])).empty()) continue;
        if (b.first < 0) b.first = static_cast<int>(i);
        b.last = static_cast<int>(i);
    }
    return b;
}

std::vector<int> DPlHeads(const std::vector<std::string>& lines)
{
    std::vector<int> v;
    for (size_t i = 0; i < lines.size(); i++)
        if (DPlHeader(lines[i])) v.push_back(static_cast<int>(i));
    return v;
}

std::vector<int> DSetLines(const std::vector<std::string>& lines)
{
    std::vector<int> v;
    for (size_t i = 0; i < lines.size(); i++)
        if (!DName(lines[i]).empty()) v.push_back(static_cast<int>(i));
    return v;
}

/// A name for a look, a set or a playlist: no : # + (the files' own syntax), no new lines, and no "bog" (it can show
/// on the screen: the on-screen rule).
bool DNameOk(const std::string& name, const std::string& what, std::string& error)
{
    if (Trim(name).empty()) error = what + ": a name, please";
    else if (name.find_first_of(":#+\n\r\t") != std::string::npos) error = what + ": a name without : # + in it";
    else if (Lower(name).find("bog") != std::string::npos) error = what + ": no \"bog\" in a name (it can show on the screen)";
    else if (name.size() > 120) error = what + ": a shorter name";
    else return true;
    return false;
}

/// auto= as mixer.py's parse_auto reads it: off, 8 (seconds), drop, 2drops, bar, 8bars, phrase, 2phrases.
bool DAutoOk(const std::string& vIn)
{
    std::string v;
    for (char c : Lower(vIn))
        if (c != ' ') v += c;
    if (v == "off" || v == "0" || v == "no" || v == "none") return true;
    size_t i = 0;
    while (i < v.size() && (isdigit(static_cast<unsigned char>(v[i])) || v[i] == '.')) i++;
    std::string num = v.substr(0, i), unit = v.substr(i);
    if (unit.empty() || unit == "s" || unit == "sec" || unit == "secs" || unit == "second" || unit == "seconds")
        return !num.empty() && atof(num.c_str()) > 0;
    if (num.find('.') != std::string::npos) return false;
    if (!num.empty() && atoi(num.c_str()) <= 0) return false;
    return unit == "drop" || unit == "drops" || unit == "bar" || unit == "bars" || unit == "phrase" || unit == "phrases";
}

/// A named set's line, taken apart: "Name: A + B  auto=8  mood=dark  # note"
struct DSet
{
    std::string name;
    std::vector<std::string> groups;
    std::vector<std::pair<std::string, std::string>> fields; //!< auto, mood, in their order
    std::string comment;
};

DSet DParseSet(const std::string& line)
{
    DSet s;
    std::string b = DBody(line);
    s.comment = DComment(line);
    size_t c = b.find(':');
    s.name = Trim(b.substr(0, c));
    std::string rest = c == std::string::npos ? std::string() : b.substr(c + 1);
    // keys: letters then '=' (as mixer.py and ParseLine find them); what is before the first is the groups
    std::vector<std::array<size_t, 3>> keys;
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
    std::string groups = keys.empty() ? rest : rest.substr(0, keys[0][0]);
    std::istringstream in(groups);
    std::string g;
    while (std::getline(in, g, '+'))
        if (!Trim(g).empty()) s.groups.push_back(Trim(g));
    for (size_t n = 0; n < keys.size(); n++)
    {
        size_t end = n + 1 < keys.size() ? keys[n + 1][0] : rest.size();
        s.fields.push_back({rest.substr(keys[n][0], keys[n][1] - keys[n][0]), Trim(rest.substr(keys[n][2], end - keys[n][2]))});
    }
    return s;
}

std::string DSetLine(const DSet& s)
{
    std::string l = s.name + ": " + Join(s.groups, " + ");
    for (auto& kv : s.fields) l += "  " + kv.first + "=" + kv.second;
    if (!s.comment.empty()) l += "  " + s.comment;
    return l;
}

void DSetField(DSet& s, const std::string& key, const std::string& value)
{
    // auto= and mood= (moods= too); "" takes it out
    for (size_t i = 0; i < s.fields.size(); i++)
    {
        std::string k = Lower(s.fields[i].first);
        if (k == key || (key == "mood" && k == "moods"))
        {
            if (value.empty()) s.fields.erase(s.fields.begin() + static_cast<long>(i));
            else s.fields[i].second = value;
            return;
        }
    }
    if (!value.empty()) s.fields.push_back({key, value});
}

bool DHas(const std::vector<std::string>& v, const std::string& x)
{
    for (auto& y : v)
        if (Lower(y) == Lower(x)) return true;
    return false;
}

std::string DFreeName(const std::string& base, const std::function<bool(const std::string&)>& taken)
{
    if (!taken(base)) return base;
    for (int k = 2;; k++)
        if (!taken(base + " " + std::to_string(k))) return base + " " + std::to_string(k);
}

/// A comment line's heading: the words before the first : , . ; or " - " (an open bracket's words go too).
std::string DHeading(const std::string& commentLine)
{
    std::string t = Trim(commentLine);
    while (!t.empty() && (t[0] == '#' || t[0] == ' ')) t.erase(0, 1);
    size_t cut = t.size();
    for (const char* stop : {":", ",", ".", ";", " - ", " -- "})
    {
        size_t at = t.find(stop);
        if (at != std::string::npos && at < cut) cut = at;
    }
    t = Trim(t.substr(0, cut));
    if (std::count(t.begin(), t.end(), '(') > std::count(t.begin(), t.end(), ')')) t = Trim(t.substr(0, t.rfind('(')));
    if (t.size() > 60) t = t.substr(0, 60);
    return t;
}

} // namespace

// ------------------------------------------------------------------------------------------ writing

void MixerLab::DesignerSessionBackup()
{
    // once a run, before the first write from the phone or the designer: every one of his files as it is now, and the
    // thumbnails, in backups/session_<time>/ (never pruned; the per-write copies in backups/ keep the last 50 each)
    if (_designerBackedUp) return;
    _designerBackedUp = true;
    LoadBans();
    std::string here = _groupsFile.substr(0, _groupsFile.find_last_of('/'));
    std::string dir = here + "/backups/session_" + Stamp();
    try
    {
        Poco::File(dir).createDirectories();
        std::string mixes = _mixer.substr(0, _mixer.find_last_of('/')) + "/saved_mixes.txt";
        for (const std::string& f : {_groupsFile, _setsFile, _playlistsFile, _bansFile, _encountersFile, mixes})
            if (!f.empty() && Poco::File(f).exists()) Poco::File(f).copyTo(dir + "/" + BaseName(f));
        std::string thumb = ThumbPath("x");
        std::string thumbs = thumb.substr(0, thumb.find_last_of('/'));
        if (Poco::File(thumbs).exists()) Poco::File(thumbs).copyTo(dir + "/look_thumbs");
        poco_information(_logger, "designer: this run's copy of the files is in " + dir);
    }
    catch (Poco::Exception& e)
    {
        poco_error(_logger, "designer: could not copy the files to " + dir + ": " + e.displayText());
    }
}

bool MixerLab::DesignerWrite(const std::string& file, const std::function<std::string(std::vector<std::string>&)>& edit, std::string& error)
{
    std::vector<std::string> lines = DLines(ReadFile(file));
    std::string e = edit(lines);
    if (!e.empty())
    {
        error = e;
        return false;
    }
    DesignerSessionBackup();
    BackupFile(file);
    std::string tmp = file + ".tmp";
    {
        std::ofstream f(tmp, std::ios::binary);
        for (auto& x : lines) f << x << "\n";
        if (!f)
        {
            error = "could not write " + tmp;
            return false;
        }
    }
    if (rename(tmp.c_str(), file.c_str()) != 0)
    {
        error = "could not write " + file;
        return false;
    }
    poco_information(_logger, "designer: wrote " + file);
    return true;
}

bool MixerLab::DesignerSetAdd(const std::string& set, const std::vector<std::string>& looks, std::string& error)
{
    bool ok = DesignerWrite(_setsFile, [&](std::vector<std::string>& lines) -> std::string {
        int i = DFindNamed(lines, set);
        if (i < 0) return "no named set called " + set;
        DSet s = DParseSet(lines[i]);
        for (auto& l : looks)
            if (!DHas(s.groups, l)) s.groups.push_back(l);
        lines[i] = DSetLine(s);
        return "";
    }, error);
    if (ok) StartGroupsReload();
    return ok;
}

std::map<std::string, std::string> MixerLab::DesignerSections() const
{
    std::map<std::string, std::string> m;
    std::string heading;
    bool prevComment = false;
    for (auto& l : DLines(ReadFile(_groupsFile)))
    {
        std::string t = Trim(l);
        if (!t.empty() && t[0] == '#')
        {
            if (!prevComment && !DHeading(t).empty()) heading = DHeading(t);
            prevComment = true;
            continue;
        }
        prevComment = false;
        std::string n = DName(l);
        if (!n.empty()) m[Lower(n)] = heading;
    }
    return m;
}

// ------------------------------------------------------------------------------------------ the commands

std::string MixerLab::DesignerCommand(const std::string& cmd, Poco::JSON::Object::Ptr o, std::string& error)
{
    JsonOut out;
    const std::string name = Trim(ArgStr(o, "name"));
    auto lookLines = [&]() { return DLines(ReadFile(_groupsFile)); };
    auto lookExists = [&](const std::vector<std::string>& gl, const std::string& n) { return DFindNamed(gl, n) >= 0 || GroupIndex(n) >= 0; };
    auto moodsArg = [&](std::string& value) -> bool {
        std::vector<std::string> v;
        for (auto& m : ArgList(o, "moods"))
        {
            if (BogCouture::MoodFromName(Trim(m)) < 0)
            {
                error = "no mood called " + m;
                return false;
            }
            v.push_back(Lower(Trim(m)));
        }
        value = Join(v, ",");
        return true;
    };
    auto setsChanged = [&]() {
        StartGroupsReload();
        StartPlaylistsReload(); // a playlist may name the set
    };

    // ---- named sets (mixer_sets.txt)
    if (cmd == "set.create" || cmd == "set.edit")
    {
        bool create = cmd == "set.create";
        std::string to = o->has("to") ? Trim(ArgStr(o, "to")) : name;
        if (!DNameOk(create ? name : to, "set", error)) return "";
        std::vector<std::string> looks = ArgList(o, "looks");
        auto gl = lookLines();
        for (auto& l : looks)
            if (!lookExists(gl, l)) { error = "no look called " + l; return ""; }
        std::string autoV = ArgStr(o, "auto"), moods;
        if (o->has("auto") && !autoV.empty() && !DAutoOk(autoV)) { error = "auto: off, seconds (8), drop, 2drops, bar, 8bars, phrase or 2phrases"; return ""; }
        if (o->has("moods") && !moodsArg(moods)) return "";
        bool ok = DesignerWrite(_setsFile, [&](std::vector<std::string>& lines) -> std::string {
            int i = DFindNamed(lines, name);
            if (create)
            {
                if (i >= 0) return "there is a set called " + name + " already";
                if (looks.empty()) return "a set needs a look in it";
                DSet s;
                s.name = name;
                s.groups = looks;
                if (!autoV.empty()) DSetField(s, "auto", autoV);
                if (!moods.empty()) DSetField(s, "mood", moods);
                lines.push_back(DSetLine(s));
                return "";
            }
            if (i < 0) return "no named set called " + name;
            if (Lower(to) != Lower(name) && DFindNamed(lines, to) >= 0) return "there is a set called " + to + " already";
            DSet s = DParseSet(lines[i]);
            s.name = to;
            if (o->has("looks"))
            {
                if (looks.empty()) return "a set needs a look in it (delete it instead)";
                s.groups = looks;
            }
            if (o->has("auto")) DSetField(s, "auto", autoV);
            if (o->has("moods")) DSetField(s, "mood", moods);
            lines[i] = DSetLine(s);
            // playlists that name the set by name follow a rename
            return "";
        }, error);
        if (!ok) return "";
        if (!create && Lower(to) != Lower(name))
        {
            // the playlists' entries that name it follow (set=Name or the bare name as the whole entry before its rule)
            std::string e2;
            DesignerWrite(_playlistsFile, [&](std::vector<std::string>& lines) -> std::string {
                bool any = false;
                for (auto& l : lines)
                {
                    if (!DIndented(l)) continue;
                    std::string body = DBody(l);
                    size_t at = Lower(body).find(Lower(name));
                    if (at == std::string::npos) continue;
                    std::string before = Trim(body.substr(0, at)), lb = Lower(before);
                    bool start = before.empty() || lb == "set=" || lb == "set =";
                    size_t after = at + name.size();
                    bool end = after >= body.size() || body[after] == ' ' || body[after] == '\t';
                    if (!start || !end) continue;
                    l.replace(at, name.size(), to);
                    any = true;
                }
                return any ? "" : "-";
            }, e2);
        }
        setsChanged();
        out.Obj().KS("name", to).EndObj();
        return out.s;
    }
    if (cmd == "set.delete" || cmd == "set.duplicate" || cmd == "set.move" || cmd == "set.add" || cmd == "set.remove")
    {
        if (cmd == "set.delete" && !ArgBool(o, "confirm", false)) { error = "set.delete: say \"confirm\": true"; return ""; }
        std::vector<std::string> looks = ArgList(o, "looks");
        if (cmd == "set.add")
        {
            auto gl = lookLines();
            for (auto& l : looks)
                if (!lookExists(gl, l)) { error = "no look called " + l; return ""; }
        }
        std::string made;
        bool ok = DesignerWrite(_setsFile, [&](std::vector<std::string>& lines) -> std::string {
            int i = DFindNamed(lines, name);
            if (i < 0) return "no named set called " + name;
            if (cmd == "set.delete") lines.erase(lines.begin() + i);
            else if (cmd == "set.duplicate")
            {
                DSet s = DParseSet(lines[i]);
                s.name = made = DFreeName(s.name + " copy", [&](const std::string& n) { return DFindNamed(lines, n) >= 0; });
                lines.insert(lines.begin() + i + 1, DSetLine(s));
            }
            else if (cmd == "set.move")
            {
                std::string line = lines[i];
                lines.erase(lines.begin() + i);
                auto at = DSetLines(lines);
                int to = static_cast<int>(ArgNum(o, "to", 0));
                if (to < 0) to = 0;
                if (to >= static_cast<int>(at.size())) lines.insert(at.empty() ? lines.end() : lines.begin() + at.back() + 1, line);
                else lines.insert(lines.begin() + at[to], line);
            }
            else
            {
                DSet s = DParseSet(lines[i]);
                for (auto& l : looks)
                {
                    if (cmd == "set.add" && !DHas(s.groups, l)) s.groups.push_back(l);
                    if (cmd == "set.remove")
                        s.groups.erase(std::remove_if(s.groups.begin(), s.groups.end(), [&](const std::string& g) { return Lower(g) == Lower(l); }),
                                       s.groups.end());
                }
                if (s.groups.empty()) return "a set needs a look in it (delete the set instead)";
                lines[i] = DSetLine(s);
            }
            return "";
        }, error);
        if (!ok) return "";
        setsChanged();
        out.Obj().KS("name", made.empty() ? name : made).EndObj();
        return out.s;
    }
    if (cmd == "look.move")
    {
        // a look out of one set and into another (one write)
        std::string from = ArgStr(o, "from"), to = ArgStr(o, "to");
        if (!lookExists(lookLines(), name)) { error = "no look called " + name; return ""; }
        bool ok = DesignerWrite(_setsFile, [&](std::vector<std::string>& lines) -> std::string {
            int a = from.empty() ? -1 : DFindNamed(lines, from), b = DFindNamed(lines, to);
            if (!from.empty() && a < 0) return "no named set called " + from;
            if (b < 0) return "no named set called " + to;
            if (a >= 0)
            {
                DSet s = DParseSet(lines[a]);
                s.groups.erase(std::remove_if(s.groups.begin(), s.groups.end(), [&](const std::string& g) { return Lower(g) == Lower(name); }), s.groups.end());
                if (s.groups.empty()) return "it is the only look in " + from + " (a set needs one)";
                lines[a] = DSetLine(s);
            }
            DSet t = DParseSet(lines[b]);
            if (!DHas(t.groups, name)) t.groups.push_back(name);
            lines[b] = DSetLine(t);
            return "";
        }, error);
        if (ok) setsChanged();
        return "";
    }

    // ---- playlists (mixer_playlists.txt)
    if (cmd.rfind("playlist.", 0) == 0)
    {
        auto entriesArg = [&](std::vector<std::string>& v) -> bool {
            for (auto& e : ArgList(o, "entries"))
            {
                std::string t = Trim(e);
                if (t.empty()) continue;
                if (t.find_first_of("#\n\r") != std::string::npos) { error = "an entry without # in it: " + t; return false; }
                v.push_back(t);
            }
            return true;
        };
        auto header = [&](const std::string& n, const std::string& rule, const std::string& then, const std::string& comment) {
            std::string h = n + ":";
            if (!Trim(rule).empty()) h += " " + Trim(rule);
            if (!Trim(then).empty() && Lower(Trim(then)) != "loop") h += (Trim(rule).empty() ? " then " : "  then ") + Trim(then);
            if (!comment.empty()) h += "  " + comment;
            return h;
        };
        auto bad = [&](const std::string& s) { return s.find_first_of("#\n\r") != std::string::npos; };
        if (bad(ArgStr(o, "rule")) || bad(ArgStr(o, "then"))) { error = "a rule without # in it"; return ""; }
        if (cmd == "playlist.delete" && !ArgBool(o, "confirm", false)) { error = "playlist.delete: say \"confirm\": true"; return ""; }
        std::string to = o->has("to") && !o->get("to").isNumeric() ? Trim(ArgStr(o, "to")) : name;
        if ((cmd == "playlist.create" || cmd == "playlist.edit") && !DNameOk(cmd == "playlist.create" ? name : to, "playlist", error)) return "";
        std::vector<std::string> entries;
        if (!entriesArg(entries)) return "";
        std::string made = name;
        bool ok = DesignerWrite(_playlistsFile, [&](std::vector<std::string>& lines) -> std::string {
            int h = DFindPl(lines, name);
            if (cmd == "playlist.create")
            {
                if (h >= 0) return "there is a playlist called " + name + " already";
                if (!lines.empty() && !Trim(lines.back()).empty()) lines.push_back("");
                lines.push_back(header(name, ArgStr(o, "rule"), ArgStr(o, "then"), ""));
                for (auto& e : entries) lines.push_back("    " + e);
                return "";
            }
            if (h < 0) return "no playlist called " + name;
            DBlock b = DPlBlock(lines, h);
            if (cmd == "playlist.edit")
            {
                if (Lower(to) != Lower(name) && DFindPl(lines, to) >= 0) return "there is a playlist called " + to + " already";
                // what is after the colon now: the rule, then "then ..."
                std::string body = DBody(lines[h]);
                std::string opts = Trim(body.substr(body.find(':') + 1)), rule = opts, then;
                std::string lo = " " + Lower(opts);
                size_t t = lo.rfind(" then ");
                if (t != std::string::npos)
                {
                    rule = Trim(opts.substr(0, t));
                    then = Trim(opts.substr(t + 5));
                }
                if (o->has("rule")) rule = ArgStr(o, "rule");
                if (o->has("then")) then = ArgStr(o, "then");
                lines[h] = header(to, rule, then, DComment(lines[h]));
                made = to;
                return "";
            }
            if (cmd == "playlist.entries")
            {
                // every entry at once (added, taken out, reordered, rules changed): the new ones where the old ones began
                std::string indent = "    ";
                if (b.first >= 0)
                {
                    const std::string& f = lines[b.first];
                    indent = f.substr(0, f.find_first_not_of(" \t"));
                    if (indent.empty()) indent = "    ";
                }
                int at = b.first >= 0 ? b.first : h + 1;
                for (int i = b.End(); i > h; i--)
                    if (!Trim(DBody(lines[i])).empty()) lines.erase(lines.begin() + i);
                at = std::min(at, static_cast<int>(lines.size()));
                for (size_t k = 0; k < entries.size(); k++) lines.insert(lines.begin() + at + static_cast<long>(k), indent + entries[k]);
                return "";
            }
            std::vector<std::string> block(lines.begin() + h, lines.begin() + b.End() + 1);
            if (cmd == "playlist.duplicate")
            {
                made = DFreeName(name + " copy", [&](const std::string& n) { return DFindPl(lines, n) >= 0; });
                // the original's rule and then: the name line with only its name changed
                std::string body = DBody(lines[h]);
                block[0] = made + ":" + body.substr(body.find(':') + 1);
                lines.insert(lines.begin() + b.End() + 1, block.begin(), block.end());
                lines.insert(lines.begin() + b.End() + 1, "");
                return "";
            }
            // delete and move: the block out (and one blank line next to it, so blanks do not pile up)
            lines.erase(lines.begin() + h, lines.begin() + b.End() + 1);
            if (h < static_cast<int>(lines.size()) && h > 0 && Trim(lines[h]).empty() && Trim(lines[h - 1]).empty()) lines.erase(lines.begin() + h);
            if (cmd == "playlist.move")
            {
                auto heads = DPlHeads(lines);
                int toI = std::max(0, static_cast<int>(ArgNum(o, "to", 0)));
                if (toI >= static_cast<int>(heads.size()))
                {
                    if (!lines.empty() && !Trim(lines.back()).empty()) lines.push_back("");
                    lines.insert(lines.end(), block.begin(), block.end());
                }
                else
                {
                    int at = heads[toI];
                    block.push_back("");
                    lines.insert(lines.begin() + at, block.begin(), block.end());
                }
            }
            else if (cmd != "playlist.delete") return "no command called " + cmd;
            return "";
        }, error);
        if (!ok) return "";
        StartPlaylistsReload();
        out.Obj().KS("name", made).EndObj();
        return out.s;
    }

    // ---- the never list (mixer_never.txt)
    if (cmd == "never.add" || cmd == "never.remove")
    {
        LoadBans();
        std::string text = Trim(ArgStr(o, "text"));
        if (text.empty()) text = Trim(ArgStr(o, "a") + " " + ArgStr(o, "b"));
        if (cmd == "never.remove")
        {
            if (!ArgBool(o, "confirm", false)) { error = "never.remove: say \"confirm\": true"; return ""; }
            for (size_t i = 0; i < _bans.size(); i++)
                if (Lower(_bans[i].text) == Lower(text))
                {
                    DesignerSessionBackup();
                    _bans.erase(_bans.begin() + static_cast<long>(i));
                    if (!SaveBans()) error = "could not write " + _bansFile;
                    else poco_information(_logger, "never: taken out " + text + " (the designer)");
                    return "";
                }
            error = "not in the never list: " + text;
            return "";
        }
        // two slot=part, each a real part
        LineParts p = ParseLine("x:" + text);
        Ban b;
        int got = 0;
        std::vector<std::string> norm;
        for (auto& kv : p.f)
        {
            int s = RemoteSlot(kv.first), i = s >= 0 ? RemotePart(s, Poco::Dynamic::Var(Trim(kv.second))) : -1;
            if (s < 0 || i < 0) { error = "never: no " + kv.first + " called " + kv.second; return ""; }
            if (got < 2) ((got == 0 ? b.slotA : b.slotB) = s), ((got == 0 ? b.a : b.b) = i);
            norm.push_back(std::string(SLOT_GROUPKEY[s]) + "=" + _parts[s][i].name);
            got++;
        }
        if (got != 2) { error = "never: two parts, like source=heels look=teletext"; return ""; }
        b.text = Join(norm, " ");
        for (auto& x : _bans)
            if (Lower(x.text) == Lower(b.text)) { error = "already in the never list"; return ""; }
        DesignerSessionBackup();
        _bans.push_back(b);
        if (!SaveBans()) error = "could not write " + _bansFile;
        else poco_information(_logger, "never: " + b.text + " (the designer)");
        return "";
    }

    // ---- many looks at once (the generator's keepers): mixer_groups.txt, then a set and / or a playlist
    if (cmd == "looks.add")
    {
        Poco::JSON::Array::Ptr arr = o->getArray("looks");
        if (!arr || arr->size() == 0) { error = "looks.add: a list of looks"; return ""; }
        if (arr->size() > 500) { error = "looks.add: 500 at a time at most"; return ""; }
        std::vector<std::string> gl = lookLines(), names, lines;
        for (size_t k = 0; k < arr->size(); k++)
        {
            Poco::JSON::Object::Ptr lk = arr->getObject(static_cast<unsigned>(k));
            if (!lk) { error = "looks.add: each look an object"; return ""; }
            std::string n = Trim(ArgStr(lk, "name"));
            if (!DNameOk(n, "look", error)) return "";
            n = DFreeName(n, [&](const std::string& x) { return lookExists(gl, x) || DHas(names, x); });
            std::string line = n + ":";
            Poco::JSON::Object::Ptr slots = lk->getObject("slots");
            std::vector<std::string> keys;
            if (slots) slots->getNames(keys);
            std::map<int, std::vector<std::string>> rows;
            for (auto& key : keys)
            {
                int s = RemoteSlot(key);
                if (s < 0) { error = "no slot called " + key; return ""; }
                if (slots->isNull(key)) continue;
                Spec sp;
                std::vector<std::string> tokens = ArgList(slots, key);
                if (!RemoteSpec(s, tokens, sp, error)) return "";
                if (!sp.given) continue;
                rows[s] = tokens;
            }
            for (int s : GROUP_LINE_ORDER)
                if (rows.count(s)) line += std::string(" ") + SLOT_GROUPKEY[s] + "=" + Join(rows[s], ",");
            std::vector<std::string> mv;
            for (auto& m : ArgList(lk, "moods"))
            {
                if (BogCouture::MoodFromName(Trim(m)) < 0) { error = "no mood called " + m; return ""; }
                mv.push_back(Lower(Trim(m)));
            }
            if (!mv.empty()) line += " mood=" + Join(mv, ",");
            std::string rh = Lower(Trim(ArgStr(lk, "rhythm")));
            if (!rh.empty() && rh != "none")
            {
                bool known = false;
                for (auto* p : RHYTHM_PRESETS) known = known || rh == p;
                if (!known) { error = "no rhythm called " + rh; return ""; }
                line += " rhythm=" + rh;
            }
            names.push_back(n);
            lines.push_back(line);
        }
        std::string section = Trim(ArgStr(o, "section"));
        if (section.find_first_of("\n\r") != std::string::npos) section.clear();
        if (!DesignerWrite(_groupsFile, [&](std::vector<std::string>& f) -> std::string {
                if (!section.empty())
                {
                    if (!f.empty() && !Trim(f.back()).empty()) f.push_back("");
                    f.push_back("# " + section);
                }
                f.insert(f.end(), lines.begin(), lines.end());
                return "";
            }, error))
            return "";
        StartGroupsReload();
        poco_information(_logger, Poco::format("designer: %z new looks", names.size()));
        // into a set: one there is, or a new one
        std::string setName = Trim(ArgStr(o, "set")), warn;
        if (!setName.empty())
        {
            std::string e2;
            int exists = DFindNamed(DLines(ReadFile(_setsFile)), setName);
            if (exists >= 0) DesignerSetAdd(setName, names, e2);
            else if (DNameOk(setName, "set", e2))
            {
                DesignerWrite(_setsFile, [&](std::vector<std::string>& f) -> std::string {
                    DSet s;
                    s.name = setName;
                    s.groups = names;
                    std::string a = ArgStr(o, "setAuto");
                    if (!a.empty() && DAutoOk(a)) DSetField(s, "auto", a);
                    f.push_back(DSetLine(s));
                    return "";
                }, e2);
                setsChanged();
            }
            if (!e2.empty()) warn += "set: " + e2 + "; ";
        }
        // into a playlist: one there is (at its end), or a new one
        std::string plName = Trim(ArgStr(o, "playlist"));
        if (!plName.empty())
        {
            std::string rule = ArgStr(o, "entryRule"), e2;
            if (rule.find_first_of("#\n\r") != std::string::npos) rule.clear();
            if (DNameOk(plName, "playlist", e2))
                DesignerWrite(_playlistsFile, [&](std::vector<std::string>& f) -> std::string {
                    int h = DFindPl(f, plName);
                    std::vector<std::string> add;
                    for (auto& n : names) add.push_back("    groups=" + n + (Trim(rule).empty() ? "" : "    " + Trim(rule)));
                    if (h < 0)
                    {
                        if (!f.empty() && !Trim(f.back()).empty()) f.push_back("");
                        f.push_back(plName + ":");
                        f.insert(f.end(), add.begin(), add.end());
                    }
                    else f.insert(f.begin() + DPlBlock(f, h).End() + 1, add.begin(), add.end());
                    return "";
                }, e2);
            StartPlaylistsReload();
            if (!e2.empty()) warn += "playlist: " + e2;
        }
        out.Obj().Key("names").StrArr(names);
        if (!warn.empty()) out.KS("warning", warn);
        out.EndObj();
        return out.s;
    }
    if (cmd == "design.backup")
    {
        DesignerSessionBackup();
        return "";
    }
    error = "no command called " + cmd;
    return "";
}
