#pragma once
using std::string;
struct Receiver {
    int cap,count=0,bad=0,rejected=0;
    Mol stock{};
    double delivered=0, dry=1;
    explicit Receiver(int n):cap(n){}
    void collect(Mol x){
        stock=stock+x;
        if(++count==cap)flush();
    }
    void flush(){
        if(!count)return;
        double q=stock.c/(stock.c+stock.i);
        dry=min(dry,q);
        if(q>=.995)delivered+=stock.c;
        else{bad++;rejected+=count;}
        count=0;stock={};
    }
};
struct Book {
    int starts=0,cycles=0,gaps=0,weatherIdle=0,pause=0;
    double feed=0,removed=0,fan=0,air=0,hours=0;
    double gross=0,sens=0,one=0,two=0,three=0;
    double lost=0,c=0,w=0,inn=0,peak=0,wet=0,unrecovered=0;
    Receiver batch[3]={Receiver(1),Receiver(8),Receiver(32)};
};
struct Monitor {
    double factor,goal,bias;
    bool feedback,met=false;
    int steps=0;
    double total=0,sink=0,batch=0,taken=0;
    Monitor(int law,double x,double offset):
        factor(law?.65:1.),goal(x),bias(offset/420.),feedback(law){}
    bool observe(double feed,double removed){
        double read=removed-bias*feed;
        ++steps; total+=feed;sink+=read; batch+=feed;taken+=read;
        if(steps>=6*slots)return true;
        if(steps%6)return false;
        double avg=sink/total,last=taken/batch;
        batch=0;taken=0;
        if(feedback){
            double error=last-(goal+.05);
            factor=std::clamp(factor*std::clamp(exp(.5*error),.8,1.15),.30,1.);
        }
        if(avg>=goal)met=true;
        if(steps<slots/4)return false;
        if(met && avg<goal && last<goal)return true;
        return !met && steps>=slots/3 && last<avg && avg<goal;
    }
};
