#pragma once
// Chronological transfer of the chosen *hypothetical* response. Calendar time
// advances through actual exposures and a fixed 30 min turnaround.
#include "../amine/timeline.hpp"
struct Card {
    double capacity,half,h,water,k,ratio,hot,end;
    Settings adapt(double t)const{
        double d=1/Tref-1/(hot+273.15), ta=t+273.15;
        double b=std::clamp(1/(1/ta-d),343.15,393.15);
        double p=std::clamp(end*exp((1/ta-1/b-d)*h/R),3.,75.);
        return {"target",.008,.008*ratio,b-273.15,p};
    }
};
