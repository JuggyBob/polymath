#include "util.h"

#include <limits>

namespace minivm {

int64_t add_sat(int64_t a, int64_t b) {
    const int64_t hi = std::numeric_limits<int64_t>::max();
    const int64_t lo = std::numeric_limits<int64_t>::min();
    if (b > 0 && a > hi - b) return hi;
    if (b < 0 && a < lo - b) return lo;
    return a + b;
}

int64_t sub_sat(int64_t a, int64_t b) {
    const int64_t hi = std::numeric_limits<int64_t>::max();
    const int64_t lo = std::numeric_limits<int64_t>::min();
    if (b < 0 && a > hi + b) return hi;
    if (b > 0 && a < lo + b) return lo;
    return a - b;
}

int64_t mul_sat(int64_t a, int64_t b) {
    const int64_t hi = std::numeric_limits<int64_t>::max();
    const int64_t lo = std::numeric_limits<int64_t>::min();
    if (a == 0 || b == 0) return 0;
    const bool neg = (a < 0) != (b < 0);
    uint64_t xa = (a < 0) ? (static_cast<uint64_t>(-(a + 1)) + 1) : static_cast<uint64_t>(a);
    uint64_t xb = (b < 0) ? (static_cast<uint64_t>(-(b + 1)) + 1) : static_cast<uint64_t>(b);
    const uint64_t cap = neg ? (static_cast<uint64_t>(1) << 63)
                             : (static_cast<uint64_t>(1) << 63) - 1;
    if (xa > cap / xb) return neg ? lo : hi;
    uint64_t p = xa * xb;
    return neg ? static_cast<int64_t>(~p + 1) : static_cast<int64_t>(p);
}

std::size_t align_up(std::size_t n, std::size_t a) {
    if (a <= 1) return n;
    return (n + a - 1) & ~(a - 1);
}

std::string trim(const std::string& s) {
    std::size_t i = 0, j = s.size();
    while (i < j && (s[i] == ' ' || s[i] == '\t' || s[i] == '\r' || s[i] == '\n')) ++i;
    while (j > i && (s[j - 1] == ' ' || s[j - 1] == '\t' || s[j - 1] == '\r' || s[j - 1] == '\n')) --j;
    return s.substr(i, j - i);
}

int64_t to_int(const std::string& s) {
    std::size_t i = 0;
    bool neg = false;
    if (i < s.size() && (s[i] == '+' || s[i] == '-')) {
        neg = (s[i] == '-');
        ++i;
    }
    uint64_t v = 0;
    bool clamped = false;
    const uint64_t cap = static_cast<uint64_t>(std::numeric_limits<int64_t>::max());
    for (; i < s.size(); ++i) {
        if (s[i] < '0' || s[i] > '9') break;
        if (v > cap || v > (cap - (s[i] - '0')) / 10) { clamped = true; break; }
        v = v * 10 + static_cast<uint64_t>(s[i] - '0');
    }
    if (clamped) return neg ? std::numeric_limits<int64_t>::min()
                            : std::numeric_limits<int64_t>::max();
    if (neg) return static_cast<int64_t>(~v + 1);
    return static_cast<int64_t>(v);
}

}  // namespace minivm
