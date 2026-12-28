// Locked design feed and lean inventory enthalpies along ideal closed ramps.
#include "lock.hpp"
int main(){
    Data f; Air a(Tref,.5,100.);
    std::cout<<std::setprecision(12)
             <<"design,model,T_C,rich_U_kJ_kg,lean_U_kJ_kg,rich_activity,lean_activity\n";
    for(int d=0;d<2;d++)for(int v=0;v<4;v++){
        auto m=control[d];
        Cycle c=simulate(f,a,v,m);
        const Eq& z=c.el.hot;
        const Eq& y=c.el.end;
        Mol r=z.p,s=y.p;
        for(double C=m.hot;C>24.99;C-=.5){
            Temp th(f,v,C+273.15);
            Eq A=th.flash(z.n,r), B=th.flash(y.n,s);
            r=A.p; s=B.p;
            std::cout<<m.name<<','<<v<<','<<C<<','<<th.U(A)<<','<<th.U(B)
                     <<','<<r.w/th.sat<<','<<s.w/th.sat<<'\n';
        }
    }
    return 0;
}
