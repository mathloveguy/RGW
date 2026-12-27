// Host replay and reference implementation. Prints one row per complete frame.
#include "signature.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
#include <string>
#include <limits>
#include <sstream>
#include <cstdlib>

using namespace witness;

int main(int argc,char **argv) {
    bool advanced=(argc==3 || argc==4) && std::string(argv[2])=="history";
    if (argc!=2 && argc!=5 && !advanced) return 1;
    History h;
    Linear model;
    if (advanced && argc==4) {
        std::ifstream w(argv[3]);
        if (!(w>>model.bias) || !std::isfinite(model.bias)) return 7;
        for (auto &v:model.weights) if (!(w>>v) || !std::isfinite(v)) return 7;
        w>>std::ws;
        if (!w.eof()) return 7;
        model.calibrated=true;
    }
    Profile p;
    if (argc==5) {
        try {
            size_t a,b,c;
            p.index=std::stoi(argv[2],&a);
            p.low=std::stod(argv[3],&b);
            p.high=std::stod(argv[4],&c);
            if (argv[2][a] || argv[3][b] || argv[4][c]) return 7;
        } catch(const std::exception&) {return 7;}
    }
    std::ifstream f(argv[1]);
    std::string line;
    if (!std::getline(f,line)) return 2;
    Block block;
    Triplet triplet;
    bool has=false;
    uint32_t previous=0;
    int samples=0;
    std::cout<<std::setprecision(14);
    while(std::getline(f,line)) {
        std::istringstream row(line);
        row>>std::ws;
        if (row.eof()) continue;
        // Some recordings continue beyond the 32-bit microsecond rollover.
        // Accept an integral timestamp with an optional all-zero decimal part.
        std::string stamp;
        if (!(row>>stamp)) return 3;
        auto dot=stamp.find_first_of(".,");
        if (dot!=std::string::npos) {
            if (dot+1==stamp.size() || stamp.find_first_not_of('0',dot+1)!=std::string::npos)
                return 3;
            stamp.resize(dot);
        }
        if (stamp.empty() || stamp.size()>15 ||
                stamp.find_first_not_of("0123456789")!=std::string::npos) return 3;
        const uint64_t us=std::stoull(stamp);
        Vec v;
        for(int i=0;i<3;++i) {
            double value;
            if (!(row>>value) || !std::isfinite(value) || std::abs(value)>10000.
                    || std::abs(std::round(100*value)-100*value)>1e-5) return 4;
            v[i]=int(std::round(value*100));
        }
        row>>std::ws;
        if (!row.eof()) return 5;
        ++samples;
        uint32_t t=uint32_t(us);
        if (has && !block.used && (uint32_t(t-previous)<5000u ||
                                    uint32_t(t-previous)>15000u)) block.good=false;
        has=true;
        previous=t;
        if (advanced) h.add(v);
        if (block.sample(t,v)) {
            if (advanced) {
                h.good=h.good && block.good;
                if (h.count==300) {
                    std::cout<<h.good;
                    for (auto x:h.get()) std::cout<<","<<x;
                    if (model.calibrated) std::cout<<","<<int(model.evaluate(h));
                    std::cout<<"\n";
                    h=History{};
                }
                block=Block{};
                continue;
            }
            std::cout<<block.good;
            for(auto z:block.features()) std::cout<<","<<z;
            if (argc==5) {
                auto m=p.evaluate(block);
                triplet.add(m);
                std::cout<<","<<int(m)<<","<<int(triplet.result());
                if (triplet.total==3) triplet=Triplet{};
            }
            std::cout<<"\n";
            block=Block{};
        }
    }
    return samples<300 ? 6 : 0;
}
