// The phone remote and designer's web server: see RemoteServer.h and app/REMOTE.txt.
#include <cstdio>
#include "RemoteServer.h"

#include <Poco/File.h>
#include <Poco/Logger.h>
#include <Poco/Net/HTTPRequestHandler.h>
#include <Poco/Net/HTTPRequestHandlerFactory.h>
#include <Poco/Net/HTTPServer.h>
#include <Poco/Net/HTTPServerParams.h>
#include <Poco/Net/HTTPServerRequest.h>
#include <Poco/Net/HTTPServerResponse.h>
#include <Poco/Net/NetException.h>
#include <Poco/Net/ServerSocket.h>
#include <Poco/Net/WebSocket.h>
#include <Poco/Buffer.h>
#include <Poco/StreamCopier.h>
#include <Poco/URI.h>

// Bonjour: dns_sd is part of macOS; on Linux it comes from Avahi's compatibility library
// (libavahi-compat-libdnssd-dev), which build_linux.sh links and announces with BOG_HAVE_DNSSD. Without it the remote
// still works, by IP address; there is just no "Bog Couture" in the phone's list of services.
#if defined(__APPLE__) || defined(BOG_HAVE_DNSSD)
#define BOG_BONJOUR 1
#include <dns_sd.h>
#endif
#include <arpa/inet.h>
#include <ifaddrs.h>
#include <net/if.h>
#include <netinet/in.h>
#include <sys/select.h>

#include <chrono>
#include <cstring>
#include <fstream>
#include <sstream>

namespace BogRemote {

namespace {

Poco::Logger& Log()
{
    return Poco::Logger::get("Remote");
}

std::string ReadAll(const std::string& path)
{
    std::ifstream f(path, std::ios::binary);
    if (!f) return "";
    std::ostringstream o;
    o << f.rdbuf();
    return o.str();
}

/// LAN only: loopback, Tailscale's 100.64/10, the private ranges, link-local and IPv6 unique-local.
bool LanClient(const Poco::Net::SocketAddress& a)
{
    const Poco::Net::IPAddress& ip = a.host();
    if (ip.isLoopback() || ip.isLinkLocal() || ip.isSiteLocal()) return true;
    if (ip.family() == Poco::Net::IPAddress::IPv4)
    {
        // Tailscale (CGNAT 100.64.0.0/10): reachable only from the owner's tailnet, PIN still applies
        unsigned a0 = 0, a1 = 0;
        if (std::sscanf(ip.toString().c_str(), "%u.%u", &a0, &a1) == 2 && a0 == 100 && (a1 & 0xC0) == 64) return true;
    }
    if (ip.family() == Poco::Net::IPAddress::IPv6)
    {
        std::string s = ip.toString();
        if (s.rfind("fc", 0) == 0 || s.rfind("fd", 0) == 0) return true; // unique local
        if (ip.isIPv4Mapped() || ip.isIPv4Compatible())
        {
            Poco::Net::IPAddress v4(s.substr(s.find_last_of(':') + 1));
            return v4.isLoopback() || v4.isLinkLocal() || v4.isSiteLocal();
        }
    }
    return false;
}

bool SameText(const std::string& a, const std::string& b)
{
    // constant time, so the PIN cannot be guessed a digit at a time
    if (a.size() != b.size()) return false;
    unsigned char d = 0;
    for (size_t i = 0; i < a.size(); i++) d |= static_cast<unsigned char>(a[i] ^ b[i]);
    return d == 0;
}

std::string Query(const Poco::Net::HTTPServerRequest& req, const std::string& key)
{
    try
    {
        for (auto& kv : Poco::URI(req.getURI()).getQueryParameters())
            if (kv.first == key) return kv.second;
    }
    catch (...)
    {
    }
    return "";
}

std::string Mime(const std::string& path)
{
    auto ends = [&](const char* e) {
        size_t n = strlen(e);
        return path.size() >= n && path.compare(path.size() - n, n, e) == 0;
    };
    if (ends(".html")) return "text/html; charset=utf-8";
    if (ends(".js")) return "text/javascript; charset=utf-8";
    if (ends(".css")) return "text/css; charset=utf-8";
    if (ends(".png")) return "image/png";
    if (ends(".svg")) return "image/svg+xml";
    if (ends(".json")) return "application/json";
    if (ends(".webmanifest")) return "application/manifest+json";
    return "text/plain; charset=utf-8";
}

void Send(Poco::Net::HTTPServerResponse& resp, Poco::Net::HTTPResponse::HTTPStatus status, const std::string& type, const std::string& body,
          bool cache = false)
{
    resp.setStatus(status);
    resp.setContentType(type);
    resp.set("Cache-Control", cache ? "max-age=60" : "no-store");
    resp.setContentLength(static_cast<std::streamsize>(body.size()));
    resp.send() << body;
}

void SendJson(Poco::Net::HTTPServerResponse& resp, Poco::Net::HTTPResponse::HTTPStatus status, const std::string& json)
{
    Send(resp, status, "application/json", json);
}

/// Every request: the files, the API, the WebSocket.
class Handler : public Poco::Net::HTTPRequestHandler
{
public:
    explicit Handler(std::shared_ptr<Shared> s)
        : _s(std::move(s))
    {
    }

    void handleRequest(Poco::Net::HTTPServerRequest& req, Poco::Net::HTTPServerResponse& resp) override
    {
        using S = Poco::Net::HTTPResponse;
        try
        {
            if (!LanClient(req.clientAddress()))
            {
                poco_warning(Log(), "remote: refused " + req.clientAddress().toString() + " (not on the local network)");
                Send(resp, S::HTTP_FORBIDDEN, "text/plain", "local network only\n");
                return;
            }
            std::string path = Poco::URI(req.getURI()).getPath();
            if (path.rfind("/api/", 0) == 0 || path.rfind("/thumbs/", 0) == 0)
            {
                if (!Paired(req))
                {
                    _s->badPins++;
                    std::this_thread::sleep_for(std::chrono::milliseconds(400)); // slows guessing to a crawl
                    SendJson(resp, S::HTTP_UNAUTHORIZED, "{\"ok\":false,\"error\":\"pin\"}");
                    return;
                }
                if (path == "/api/ws") WebSocketLoop(req, resp);
                else if (path == "/api/state") State(resp);
                else if (path == "/api/cmd") Command(req, resp);
                else if (path == "/api/layout") Layout(req, resp);
                else if (path == "/api/hello") SendJson(resp, S::HTTP_OK, "{\"ok\":true}");
                else if (path == "/api/partsmeta") PartsMeta(req, resp);
                else if (path.rfind("/thumbs/", 0) == 0) Thumb(path, resp);
                else SendJson(resp, S::HTTP_NOT_FOUND, "{\"ok\":false,\"error\":\"no such endpoint\"}");
                return;
            }
            File(path, resp);
        }
        catch (Poco::Exception& e)
        {
            poco_warning(Log(), "remote: " + e.displayText());
        }
        catch (std::exception& e)
        {
            poco_warning(Log(), std::string("remote: ") + e.what());
        }
    }

private:
    bool Paired(const Poco::Net::HTTPServerRequest& req)
    {
        std::string pin = req.get("X-Bog-Pin", "");
        if (pin.empty()) pin = Query(req, "pin");
        std::string want;
        {
            std::lock_guard<std::mutex> l(_s->m);
            want = _s->opt.pin;
        }
        return !want.empty() && SameText(pin, want);
    }

    void File(std::string path, Poco::Net::HTTPServerResponse& resp)
    {
        using S = Poco::Net::HTTPResponse;
        if (path == "/" || path.empty()) path = "/index.html";
        if (path == "/designer" || path == "/designer/" || path == "/design" || path == "/design/") path = "/designer.html";
        if (path.find("..") != std::string::npos || path.find('\\') != std::string::npos)
        {
            Send(resp, S::HTTP_NOT_FOUND, "text/plain", "not found\n");
            return;
        }
        std::string body = ReadAll(_s->opt.webRoot + path);
        if (body.empty())
        {
            Send(resp, S::HTTP_NOT_FOUND, "text/plain", "not found\n");
            return;
        }
        Send(resp, S::HTTP_OK, Mime(path), body);
    }

    void PartsMeta(Poco::Net::HTTPServerRequest& req, Poco::Net::HTTPServerResponse& resp)
    {
        // which parts file each part comes from, and the pack's preset names (designer_meta.py): a few seconds of
        // Python on this thread the first time, never on the render thread
        using S = Poco::Net::HTTPResponse;
        std::lock_guard<std::mutex> l(_s->metaM);
        if (_s->meta.empty() || Query(req, "fresh") == "1")
        {
            std::string cmd;
            {
                std::lock_guard<std::mutex> l2(_s->m);
                cmd = _s->opt.metaCmd;
            }
            std::string out;
            if (!cmd.empty())
                if (FILE* p = popen(cmd.c_str(), "r"))
                {
                    char buf[65536];
                    size_t n;
                    while ((n = fread(buf, 1, sizeof(buf), p)) > 0) out.append(buf, n);
                    pclose(p);
                }
            if (!out.empty() && out[0] == '{') _s->meta = out;
            else poco_warning(Log(), "remote: designer_meta.py gave nothing (" + cmd + ")");
        }
        SendJson(resp, S::HTTP_OK, _s->meta.empty() ? std::string("{\"collections\":{},\"presets\":[]}") : _s->meta);
    }

    void Thumb(const std::string& path, Poco::Net::HTTPServerResponse& resp)
    {
        using S = Poco::Net::HTTPResponse;
        std::string name;
        Poco::URI::decode(path.substr(8), name);
        if (name.find('/') != std::string::npos || name.find("..") != std::string::npos)
        {
            Send(resp, S::HTTP_NOT_FOUND, "text/plain", "");
            return;
        }
        std::string body = ReadAll(_s->opt.thumbDir + "/" + name);
        if (body.empty()) Send(resp, S::HTTP_NOT_FOUND, "text/plain", "");
        else Send(resp, S::HTTP_OK, "image/png", body, true);
    }

    void State(Poco::Net::HTTPServerResponse& resp)
    {
        // the latest the render thread published (it publishes as soon as somebody wants it)
        _s->wantLibrary = true;
        std::unique_lock<std::mutex> l(_s->m);
        _s->cv.wait_for(l, std::chrono::seconds(2), [&] { return _s->libraryV > 0 && _s->liveV > 0; });
        std::string body = "{\"library\":" + (_s->library.empty() ? std::string("null") : _s->library) +
                           ",\"live\":" + (_s->live.empty() ? std::string("null") : _s->live) +
                           ",\"layout\":" + (_s->layout.empty() ? std::string("null") : _s->layout) + "}";
        l.unlock();
        SendJson(resp, Poco::Net::HTTPResponse::HTTP_OK, body);
    }

    long Enqueue(const std::string& body)
    {
        std::lock_guard<std::mutex> l(_s->m);
        long id = _s->nextId++;
        _s->queue.push_back({id, body});
        _s->commands++;
        return id;
    }

    void Command(Poco::Net::HTTPServerRequest& req, Poco::Net::HTTPServerResponse& resp)
    {
        using S = Poco::Net::HTTPResponse;
        if (req.getMethod() != "POST")
        {
            SendJson(resp, S::HTTP_METHOD_NOT_ALLOWED, "{\"ok\":false,\"error\":\"POST a JSON command\"}");
            return;
        }
        std::string body;
        Poco::StreamCopier::copyToString(req.stream(), body, 1 << 16);
        if (body.size() > 1000000)
        {
            SendJson(resp, S::HTTP_REQUEST_ENTITY_TOO_LARGE, "{\"ok\":false,\"error\":\"too big\"}");
            return;
        }
        long id = Enqueue(body);
        // the reply comes from the render thread, between frames
        std::unique_lock<std::mutex> l(_s->m);
        bool got = _s->cv.wait_for(l, std::chrono::seconds(4), [&] { return _s->replies.count(id) > 0 || _s->stopping.load(); });
        if (!got || !_s->replies.count(id))
        {
            _s->abandoned.insert(id);
            l.unlock();
            SendJson(resp, S::HTTP_ACCEPTED, "{\"ok\":true,\"queued\":true,\"note\":\"the app is busy (a lab preset loading?); it will run\"}");
            return;
        }
        std::string reply = _s->replies[id];
        _s->replies.erase(id);
        l.unlock();
        SendJson(resp, S::HTTP_OK, reply);
    }

    void Layout(Poco::Net::HTTPServerRequest& req, Poco::Net::HTTPServerResponse& resp)
    {
        using S = Poco::Net::HTTPResponse;
        if (req.getMethod() == "GET")
        {
            std::lock_guard<std::mutex> l(_s->m);
            SendJson(resp, S::HTTP_OK, _s->layout.empty() ? std::string("null") : _s->layout);
            return;
        }
        std::string body;
        Poco::StreamCopier::copyToString(req.stream(), body, 1 << 16);
        if (body.size() > 500000 || body.empty() || body[0] != '{')
        {
            SendJson(resp, S::HTTP_BAD_REQUEST, "{\"ok\":false,\"error\":\"a layout is a JSON object\"}");
            return;
        }
        std::string file;
        {
            std::lock_guard<std::mutex> l(_s->m);
            file = _s->opt.layoutFile;
        }
        // written whole, then renamed
        std::string tmp = file + ".tmp";
        {
            std::ofstream o(tmp, std::ios::binary);
            o << body;
        }
        if (rename(tmp.c_str(), file.c_str()) != 0)
        {
            SendJson(resp, S::HTTP_INTERNAL_SERVER_ERROR, "{\"ok\":false,\"error\":\"could not write the layout\"}");
            return;
        }
        {
            std::lock_guard<std::mutex> l(_s->m);
            _s->layout = body;
            _s->layoutV++;
        }
        poco_information(Log(), "remote: layout saved (" + std::to_string(body.size()) + " bytes) in " + file);
        SendJson(resp, S::HTTP_OK, "{\"ok\":true}");
    }

    void WebSocketLoop(Poco::Net::HTTPServerRequest& req, Poco::Net::HTTPServerResponse& resp)
    {
        using WS = Poco::Net::WebSocket;
        if (_s->sockets.load() >= 12)
        {
            SendJson(resp, Poco::Net::HTTPResponse::HTTP_SERVICE_UNAVAILABLE, "{\"ok\":false,\"error\":\"too many clients\"}");
            return;
        }
        WS ws(req, resp);
        ws.setReceiveTimeout(Poco::Timespan(5, 0));
        ws.setMaxPayloadSize(1 << 20);
        ws.setSendTimeout(Poco::Timespan(3, 0));
        std::string who = req.clientAddress().toString();
        int n = ++_s->sockets;
        _s->wantLibrary = true;
        poco_information(Log(), "remote: " + who + " connected (" + std::to_string(n) + " now)");
        long seenLibrary = -1, seenLive = -1, seenLayout = -1;
        std::vector<long> pending;
        Poco::Buffer<char> buf(0);
        try
        {
            while (!_s->stopping)
            {
                // out: the state, as it changes, and the replies
                std::vector<std::string> out;
                {
                    std::lock_guard<std::mutex> l(_s->m);
                    if (_s->libraryV != seenLibrary && !_s->library.empty())
                    {
                        seenLibrary = _s->libraryV;
                        out.push_back(_s->library);
                    }
                    if (_s->layoutV != seenLayout)
                    {
                        seenLayout = _s->layoutV;
                        out.push_back("{\"type\":\"layout\",\"layout\":" + (_s->layout.empty() ? std::string("null") : _s->layout) + "}");
                    }
                    if (_s->liveV != seenLive && !_s->live.empty())
                    {
                        seenLive = _s->liveV;
                        out.push_back(_s->live);
                    }
                    for (auto it = pending.begin(); it != pending.end();)
                    {
                        auto r = _s->replies.find(*it);
                        if (r == _s->replies.end())
                        {
                            ++it;
                            continue;
                        }
                        out.push_back(r->second);
                        _s->replies.erase(r);
                        it = pending.erase(it);
                    }
                }
                for (auto& o : out) ws.sendFrame(o.data(), static_cast<int>(o.size()), WS::FRAME_TEXT);
                // in: commands
                int flags = 0;
                buf.resize(0);
                if (!ws.poll(Poco::Timespan(0, 40 * 1000), Poco::Net::Socket::SELECT_READ)) continue; // nothing in: the state again
                int got = ws.receiveFrame(buf, flags);
                int op = flags & WS::FRAME_OP_BITMASK;
                if (op == WS::FRAME_OP_CLOSE || (got == 0 && flags == 0)) break;
                if (op == WS::FRAME_OP_PING)
                {
                    ws.sendFrame(buf.begin(), got, WS::FRAME_FLAG_FIN | WS::FRAME_OP_PONG);
                    continue;
                }
                if (op != WS::FRAME_OP_TEXT || got <= 0) continue;
                std::string body(buf.begin(), buf.begin() + got);
                if (body == "ping")
                {
                    ws.sendFrame("pong", 4, WS::FRAME_TEXT);
                    continue;
                }
                pending.push_back(Enqueue(body));
            }
        }
        catch (Poco::Exception& e)
        {
            poco_information(Log(), "remote: " + who + ": " + e.displayText());
        }
        {
            std::lock_guard<std::mutex> l(_s->m);
            for (long id : pending)
                if (!_s->replies.erase(id)) _s->abandoned.insert(id);
        }
        n = --_s->sockets;
        poco_information(Log(), "remote: " + who + " left (" + std::to_string(n) + " now)");
    }

    std::shared_ptr<Shared> _s;
};

class Factory : public Poco::Net::HTTPRequestHandlerFactory
{
public:
    explicit Factory(std::shared_ptr<Shared> s)
        : _s(std::move(s))
    {
    }
    Poco::Net::HTTPRequestHandler* createRequestHandler(const Poco::Net::HTTPServerRequest&) override
    {
        return new Handler(_s);
    }

private:
    std::shared_ptr<Shared> _s;
};

} // namespace

std::string LanAddress()
{
    std::string best, any;
    struct ifaddrs* list = nullptr;
    if (getifaddrs(&list) != 0) return "";
    for (auto* a = list; a; a = a->ifa_next)
    {
        if (!a->ifa_addr || a->ifa_addr->sa_family != AF_INET) continue;
        if (!(a->ifa_flags & IFF_UP) || (a->ifa_flags & IFF_LOOPBACK)) continue;
        char b[INET_ADDRSTRLEN] = "";
        inet_ntop(AF_INET, &reinterpret_cast<sockaddr_in*>(a->ifa_addr)->sin_addr, b, sizeof(b));
        std::string name = a->ifa_name ? a->ifa_name : "";
        if (std::string(b).rfind("169.254.", 0) == 0) continue;
        if (name == "en0" && best.empty()) best = b;
        if (any.empty() && name.rfind("en", 0) == 0) any = b;
    }
    freeifaddrs(list);
    return best.empty() ? any : best;
}

Server::Server()
    : _shared(std::make_shared<Shared>())
{
}

Server::~Server()
{
    Stop();
}

bool Server::Start(const Options& options, std::string& error)
{
    Stop();
    _shared = std::make_shared<Shared>();
    _shared->opt = options;
    _shared->layout = ReadAll(options.layoutFile);
    if (!_shared->layout.empty() && _shared->layout[0] != '{') _shared->layout.clear();
    _shared->layoutV = 1;
    try
    {
        Poco::Net::ServerSocket socket;
        socket.bind(Poco::Net::SocketAddress(Poco::Net::IPAddress(), static_cast<Poco::UInt16>(options.port)), true);
        socket.listen(32);
        auto* params = new Poco::Net::HTTPServerParams;
        params->setMaxThreads(20); // each phone's WebSocket keeps one; the rest serve the files and the API
        params->setMaxQueued(64);
        params->setKeepAlive(true);
        _server = std::make_unique<Poco::Net::HTTPServer>(new Factory(_shared), socket, params);
        _server->start();
    }
    catch (Poco::Exception& e)
    {
        error = e.displayText();
        _server.reset();
        return false;
    }
    StartBonjour();
    return true;
}

void Server::Stop()
{
    if (!_server) return;
    _shared->stopping = true;
    _shared->cv.notify_all();
    StopBonjour();
    try
    {
        _server->stopAll(true);
    }
    catch (...)
    {
    }
    _server.reset();
}

std::vector<Request> Server::Take()
{
    std::lock_guard<std::mutex> l(_shared->m);
    std::vector<Request> v(_shared->queue.begin(), _shared->queue.end());
    _shared->queue.clear();
    return v;
}

void Server::Reply(long id, const std::string& json)
{
    {
        std::lock_guard<std::mutex> l(_shared->m);
        if (_shared->abandoned.erase(id)) return;
        _shared->replies[id] = json;
    }
    _shared->cv.notify_all();
}

void Server::PublishLibrary(const std::string& json)
{
    {
        std::lock_guard<std::mutex> l(_shared->m);
        _shared->library = json;
        _shared->libraryV++;
    }
    _shared->wantLibrary = false;
    _shared->cv.notify_all();
}

void Server::PublishLive(const std::string& json)
{
    {
        std::lock_guard<std::mutex> l(_shared->m);
        _shared->live = json;
        _shared->liveV++;
    }
    _shared->cv.notify_all();
}

void Server::SetPin(const std::string& pin)
{
    std::lock_guard<std::mutex> l(_shared->m);
    _shared->opt.pin = pin;
}

std::vector<std::string> Server::Urls() const
{
    std::vector<std::string> v;
    std::string port = std::to_string(_shared->opt.port);
#ifdef __APPLE__
    if (!_shared->opt.host.empty()) v.push_back("http://" + _shared->opt.host + ".local:" + port + "/");
#endif
    // (Linux: Avahi's compatibility library cannot register our own <host>.local name, so the IP address only)
    std::string ip = LanAddress();
    if (!ip.empty()) v.push_back("http://" + ip + ":" + port + "/");
    return v;
}

std::string Server::BonjourState() const
{
    std::lock_guard<std::mutex> l(_bonjourMutex);
    return _bonjour;
}

// ------------------------------------------------------------------------------------------ Bonjour

#ifdef BOG_BONJOUR
namespace {

struct DnsCtx
{
    Server* server;
    std::mutex* m;
    std::string* state;
};

void DNSSD_API Registered(DNSServiceRef, DNSServiceFlags, DNSServiceErrorType err, const char* name, const char* type, const char* domain, void* ctx)
{
    auto* c = static_cast<DnsCtx*>(ctx);
    std::lock_guard<std::mutex> l(*c->m);
    if (err == kDNSServiceErr_NoError) *c->state += std::string(*c->state == "" ? "" : "; ") + "service \"" + name + "\" " + type + domain;
    else *c->state += "; service failed (" + std::to_string(err) + ")";
    poco_information(Log(), "remote: Bonjour " + *c->state);
}

void DNSSD_API RecordDone(DNSServiceRef, DNSRecordRef, DNSServiceFlags, DNSServiceErrorType err, void* ctx)
{
    auto* c = static_cast<DnsCtx*>(ctx);
    std::lock_guard<std::mutex> l(*c->m);
    if (err == kDNSServiceErr_NoError) *c->state += std::string(*c->state == "" ? "" : "; ") + "host name registered";
    else *c->state += "; host name not registered (" + std::to_string(err) + (err == kDNSServiceErr_NameConflict ? ": taken)" : ")");
    poco_information(Log(), "remote: Bonjour " + *c->state);
}

DnsCtx* g_dnsCtx = nullptr;

} // namespace

void Server::StartBonjour()
{
    _dnsStop = false;
    {
        std::lock_guard<std::mutex> l(_bonjourMutex);
        _bonjour.clear();
    }
    delete g_dnsCtx;
    g_dnsCtx = new DnsCtx{this, &_bonjourMutex, &_bonjour};
    const Options& o = _shared->opt;
    uint16_t port = htons(static_cast<uint16_t>(o.port));
    const char txt[] = "\x06path=/";
    DNSServiceRef svc = nullptr;
    DNSServiceErrorType e = DNSServiceRegister(&svc, 0, 0, o.service.c_str(), "_http._tcp", nullptr, nullptr, port, sizeof(txt) - 1, txt, Registered, g_dnsCtx);
    if (e == kDNSServiceErr_NoError) _dnsService = svc;
    else
    {
        std::lock_guard<std::mutex> l(_bonjourMutex);
        _bonjour = "could not register the service (" + std::to_string(e) + ")";
        poco_warning(Log(), "remote: Bonjour " + _bonjour);
    }
    std::string ip = LanAddress();
    if (!o.host.empty() && !ip.empty())
    {
        DNSServiceRef conn = nullptr;
        if (DNSServiceCreateConnection(&conn) == kDNSServiceErr_NoError)
        {
            _dnsConnection = conn;
            in_addr a{};
            inet_pton(AF_INET, ip.c_str(), &a);
            DNSRecordRef rec = nullptr;
            std::string fqdn = o.host + ".local.";
            DNSServiceErrorType re = DNSServiceRegisterRecord(conn, &rec, kDNSServiceFlagsUnique, kDNSServiceInterfaceIndexAny, fqdn.c_str(),
                                                              kDNSServiceType_A, kDNSServiceClass_IN, 4, &a, 120, RecordDone, g_dnsCtx);
            if (re == kDNSServiceErr_NoError) _dnsRecord = rec;
            else poco_warning(Log(), "remote: Bonjour: could not register " + fqdn + " (" + std::to_string(re) + ")");
        }
    }
    if (!_dnsService && !_dnsConnection) return;
    _dnsThread = std::thread([this] {
        while (!_dnsStop)
        {
            fd_set fds;
            FD_ZERO(&fds);
            int top = -1;
            for (void* r : {_dnsService, _dnsConnection})
            {
                if (!r) continue;
                int fd = DNSServiceRefSockFD(static_cast<DNSServiceRef>(r));
                if (fd < 0) continue;
                FD_SET(fd, &fds);
                top = std::max(top, fd);
            }
            if (top < 0) break;
            timeval tv{0, 300 * 1000};
            if (select(top + 1, &fds, nullptr, nullptr, &tv) <= 0) continue;
            for (void* r : {_dnsService, _dnsConnection})
            {
                if (!r) continue;
                int fd = DNSServiceRefSockFD(static_cast<DNSServiceRef>(r));
                if (fd >= 0 && FD_ISSET(fd, &fds)) DNSServiceProcessResult(static_cast<DNSServiceRef>(r));
            }
        }
    });
}

void Server::StopBonjour()
{
    _dnsStop = true;
    if (_dnsThread.joinable()) _dnsThread.join();
    if (_dnsService) DNSServiceRefDeallocate(static_cast<DNSServiceRef>(_dnsService));
    if (_dnsConnection) DNSServiceRefDeallocate(static_cast<DNSServiceRef>(_dnsConnection)); // its record goes with it
    _dnsService = _dnsConnection = _dnsRecord = nullptr;
}

#else // no dns_sd on this system: the remote works by IP address only

void Server::StartBonjour()
{
    std::lock_guard<std::mutex> l(_bonjourMutex);
    _bonjour = "off (built without dns_sd)";
}

void Server::StopBonjour()
{
}

#endif

} // namespace BogRemote
