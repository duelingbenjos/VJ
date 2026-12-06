#pragma once
// The phone remote and designer's web server (app/REMOTE.txt): HTTP and WebSocket on the local network, on its own
// threads (Poco::Net, already one of the app's libraries: Boost Software License 1.0). It knows nothing about the lab:
// commands come in as JSON text and wait in a queue for the render thread (MixerLab::RemoteTick takes them, runs them
// between frames and replies); the state goes out the other way, as JSON text the render thread publishes. No lab
// state is ever touched from here.
//
// Security: LAN only (requests from other networks are refused), and every /api/ request and every WebSocket needs the
// pairing PIN (?pin= or the X-Bog-Pin header). The page itself (Resources/remote) is served without it.
// Bonjour: the service "_http._tcp" under the app's name, and an A record <host>.local for the Mac's LAN address.

#include <atomic>
#include <condition_variable>
#include <deque>
#include <map>
#include <memory>
#include <mutex>
#include <set>
#include <string>
#include <thread>
#include <vector>

namespace Poco {
namespace Net {
class HTTPServer;
}
} // namespace Poco

namespace BogRemote {

struct Options
{
    int port{8766};
    std::string pin;          //!< the pairing PIN
    std::string webRoot;      //!< the page's files (Contents/Resources/remote/)
    std::string thumbDir;     //!< the looks' thumbnails (look_thumbs/), served as /thumbs/<name>.png
    std::string layoutFile;   //!< the phone layout (in the settings folder), GET / PUT /api/layout
    std::string service;      //!< the Bonjour service name ("Bog Couture")
    std::string host;         //!< the Bonjour host name, without .local ("bogcouture"); "" = none
    std::string metaCmd;      //!< the designer's parts facts (python3 designer_meta.py), GET /api/partsmeta
};

struct Request
{
    long id{0};
    std::string body;         //!< the command, JSON text
};

/// What the server shares with its handler threads.
struct Shared
{
    std::mutex m;
    std::condition_variable cv;
    Options opt;
    std::deque<Request> queue;
    long nextId{1};
    std::map<long, std::string> replies;
    std::set<long> abandoned;  //!< requests whose asker has gone (their replies are dropped)
    std::string library, live, layout;
    long libraryV{0}, liveV{0}, layoutV{0};
    std::atomic<int> sockets{0};
    std::atomic<bool> wantLibrary{true};
    std::atomic<bool> stopping{false};
    std::atomic<long> badPins{0};
    std::atomic<long> commands{0};
    std::mutex metaM;         //!< /api/partsmeta: run once, then kept (?fresh=1 runs it again)
    std::string meta;
};

class Server
{
public:
    Server();
    ~Server();

    /// Starts listening on every interface (LAN clients only). False, with why, if the port is taken or the like.
    bool Start(const Options& options, std::string& error);
    void Stop();
    bool Running() const { return _server != nullptr; }

    // the render thread
    std::vector<Request> Take();                                  //!< the commands waiting (each gets one Reply)
    void Reply(long id, const std::string& json);
    void PublishLibrary(const std::string& json);                 //!< parts, looks, sets, playlists (rarely changes)
    void PublishLive(const std::string& json);                    //!< what plays now (about 10 a second)
    bool WantLibrary() const { return _shared->wantLibrary.load(); }
    int Sockets() const { return _shared->sockets.load(); }      //!< WebSocket clients connected now
    long Commands() const { return _shared->commands.load(); }
    long BadPins() const { return _shared->badPins.load(); }
    void SetPin(const std::string& pin);

    /// The addresses to give the phone: http://<host>.local:<port>/ and http://<LAN address>:<port>/
    std::vector<std::string> Urls() const;
    std::string BonjourState() const;

private:
    void StartBonjour();
    void StopBonjour();

    std::shared_ptr<Shared> _shared;
    std::unique_ptr<Poco::Net::HTTPServer> _server;
    // Bonjour (dns_sd)
    void* _dnsService{nullptr};
    void* _dnsConnection{nullptr};
    void* _dnsRecord{nullptr};
    std::thread _dnsThread;
    std::atomic<bool> _dnsStop{false};
    std::string _bonjour;
    mutable std::mutex _bonjourMutex;
};

/// The Mac's LAN IPv4 address (en0 first), "" if there is none.
std::string LanAddress();

} // namespace BogRemote
