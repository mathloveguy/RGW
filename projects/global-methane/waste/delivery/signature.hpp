// Streaming differential energy in three axes at eight lags.
// The template is mount-specific. No connection to a controller.
#pragma once
#include "witness.hpp"
namespace witness {
constexpr int lag[] = {1,2,3,4,5,6,8,12};
constexpr int nlag=sizeof(lag)/sizeof(int);
using Fingerprint=std::array<double,nlag*3>;
struct History {
    int count=0;
    bool good=true;
    Vec buffer[12]{};
    uint64_t energy[3*nlag]{};
    void add(Vec v) {
        if (count>=300) {good=false; return;}
        for (auto &a:v) if (a<=-3000 || a>=3000) {a=0; good=false;}
        for (int i=0;i<nlag;++i) {
            int h=lag[i];
            if (count<h) continue;
            for (int ax=0;ax<3;++ax) {
                int64_t d=int64_t(v[ax])-buffer[(count-h)%12][ax];
                energy[ax*nlag+i]+=uint64_t(d*d);
            }
        }
        buffer[count%12]=v;
        count++;
    }
    Fingerprint get() const {
        Fingerprint x{};
        if (!good || count!=300) return x;
        for (int i=0;i<nlag*3;i++)
            x[i]=std::log1p(double(energy[i])/(2*(300-lag[i%nlag])));
        return x;
    }
};

struct Linear {
    Fingerprint weights{};
    double bias=0.;
    bool calibrated=false;
    Mark evaluate(const History& h) const {
        if (!h.good || h.count!=300) return Mark::invalid;
        if (!calibrated) return Mark::uncalibrated;
        Fingerprint x=h.get();
        double v=bias;
        for(unsigned i=0;i<x.size();++i) v+=x[i]*weights[i];
        if (!std::isfinite(v)) return Mark::invalid;
        return v>0 ? Mark::high : Mark::low;
    }
};
}  // namespace witness
