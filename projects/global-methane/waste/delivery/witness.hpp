// Portable read-only vibration witness for laboratory replay. No actuator path.
// Input is timestamp (microseconds) and BNO055 linear acceleration (0.01 m/s^2).
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>

namespace witness {
using Vec = std::array<int,3>;
using Band = std::array<double,10>;

struct Block {
    unsigned used=0;
    uint32_t last=0, first=0;
    bool good=true;
    Vec prev{};
    int64_t sum[3]{}, square[3]{}, delta[3]{};
    // A 1 second disjoint frame. Returns true at the end of a frame, even
    // if that frame is invalid. Reset only after inspecting the good flag.
    bool sample(uint32_t us, const Vec& v) {
        if (used >= 100) {good=false; return false;}
        if (!used) first=us;
        else if (uint32_t(us-last)<5000u || uint32_t(us-last)>15000u) good=false;
        for(int i=0;i<3;++i) {
            int64_t a=v[i];
            if (a<=-3000 || a>=3000) {good=false; a=0;}
            const int64_t diff=a-prev[i];
            sum[i]+=a;
            square[i]+=a*a;
            if (used) {
                delta[i]+=diff*diff;
            }
            prev[i]=int(a);
        }
        last=us;
        if (++used<100) return false;
        if (uint32_t(last-first)<970000 || uint32_t(last-first)>1010000) good=false;
        return true;
    }
    Band features() const {
        Band z{};
        if (!good || used!=100) return z;
        for (int i=0;i<3;i++) {
            z[i]=double(100*square[i]-sum[i]*sum[i])/10000.;
            z[3+i]=double(delta[i])/198.;
            // Smoothed energy. Subtract one quarter of the mean square
            // difference, treating the first difference as zero.
            z[6+i]=std::max(0.,z[i]-.25*double(delta[i])/100.);
            z[9]+=z[i];
        }
        return z;
    }
};

enum class Mark { uncalibrated, invalid, low, mixed, high };

struct Profile {
    int index=-1;
    double low=0.,high=0.;
    Mark evaluate(const Block &b) const {
        if (!b.good || b.used!=100) return Mark::invalid;
        if (index<0 || index>=10 || !std::isfinite(low) || !std::isfinite(high)
                || low<0. || high<low) return Mark::uncalibrated;
        // An equal pair is the single-threshold comparator. Ties go low.
        const double v=b.features()[index];
        if (v<=low) return Mark::low;
        if (v>=high) return Mark::high;
        return Mark::mixed;
    }
};

// Three consecutive 1 s votes. Record an observation, never change operation.
struct Triplet {
    int low=0,high=0,total=0;
    bool fault=false;
    void add(Mark m) {
        if (m==Mark::uncalibrated || m==Mark::invalid) fault=true;
        low+=m==Mark::low;
        high+=m==Mark::high;
        ++total;
    }
    Mark result() const {
        if (fault || total!=3) return Mark::invalid;
        if (high>=2) return Mark::high;
        if (low>=2) return Mark::low;
        return Mark::mixed;
    }
};
}  // namespace witness
