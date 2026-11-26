// Works around a slow path in libprojectM 4.1.0's shader translator (fixed upstream in 4.1.8): it builds
// std::locale("C") once per token, and constructing a named locale costs tens of microseconds on macOS.
// This makes locale("C") return the built-in classic locale, which is the same thing, instantly.
#include <cstring>
#include <locale>
#include <new>
extern "C" void _ZNSt3__16localeC1EPKc(std::locale *, const char *);
extern "C" void fast_locale_ctor(std::locale *self, const char *name)
{
    if (name && std::strcmp(name, "C") == 0) { new (self) std::locale(std::locale::classic()); return; }
    _ZNSt3__16localeC1EPKc(self, name);
}
struct Interpose { const void *repl; const void *orig; };
__attribute__((used)) static const Interpose interpose_locale __attribute__((section("__DATA,__interpose"))) =
    { (const void *)fast_locale_ctor, (const void *)_ZNSt3__16localeC1EPKc };
