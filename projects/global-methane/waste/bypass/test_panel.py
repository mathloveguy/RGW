"""Independent checks on the lower duty design. All observations synthetic."""
import csv
import math
from pathlib import Path
import tempfile
import unittest
import numpy as np
from comb import half,split,cause,H
from compact import RATE
from flat import Panel,choose
from layer import Grid,Challenge,solve_grid
from flow import Damage
from skip import solve
from spread import physics
from banktest import FLAT
from duct import Duct,link
from strip import LANES,solve_strip,volumes
import x500


class PanelTests(unittest.TestCase):
    def test_stock(self):
        self.assertEqual(list(choose(Path("results/flat.csv"))),FLAT)
        for g in FLAT[:2]:
            x=g.centers()
            self.assertTrue(min(np.diff(x))>=.34999)
            stock=sum(math.ceil(1000*(30.5+.2+2*h+x[j]-x[i]-.24+math.pi*.120))
                      for i,j,h in g.connections())
            self.assertEqual(g.stock(),stock)
            self.assertLessEqual(3*stock,198000)

    def test_patch(self):
        for y in (0,.035,.34,.5,.75,1.):
            f,r=split(RATE,.05,.35,y)
            self.assertAlmostEqual(f.feed+r.feed,RATE)
            self.assertAlmostEqual(f.feed*f.spot+r.feed*r.spot,.05*RATE)
            self.assertAlmostEqual(f.y,-r.y)
        for k,p in (("even",0.),("edge",.05)):
            np.testing.assert_allclose(volumes(p)*30000,x500.setpoints(k),atol=1.e-6)

    def test_decoupled(self):
        g=FLAT[0]
        mesh=Grid(2,60)
        f,d=cause(g,mesh,cuts=(((0,1),0),))
        self.assertEqual(f.lost,())
        self.assertEqual(sorted(j for j,t in d.extra if t<0),[0,1])
        m,z=cause(g,mesh,cuts=(((0,1),58),))
        self.assertEqual(set(m.lost),{(1.,0,3),(1.,1,2)})
        a=next(split(RATE))
        u=solve(f,mesh,physics("hard"),d,a,length=H)
        v=solve(f,mesh,physics("hard"),d,a,length=H,back=[3.,3.],check_sparse=True)
        np.testing.assert_allclose(v.sheet-u.sheet,3.,atol=1.e-6)
        np.testing.assert_allclose(u.flows,v.flows,atol=1.e-6)

    def test_duct(self):
        p,l,r,v=Duct().flow([2.],[2.])
        self.assertAlmostEqual(v,.4)
        self.assertAlmostEqual(l,r)
        self.assertAlmostEqual(p[0],32*1.81e-5*2/.05**2*.4+.6*(1+.06*2/.05)*.4**2)
        for g in (*FLAT,half("B")):
            m=Grid(2,60)
            cases=[(g,Damage(),a) for a in split(RATE)]
            q=link(cases,m,physics("hard"),Duct())
            self.assertAlmostEqual(q["left"],RATE*.5,places=7)
            one,two=[link(cases,m,physics("hard"),Duct(ends=k)) for k in ("left","right")]
            self.assertAlmostEqual(one["peak"],two["peak"],places=6)
            self.assertGreater(one["peak"],q["peak"])

    def test_closed_form(self):
        for name in ("P4","U4","E4"):
            g=Panel("E4",*LANES[name][:2])
            d=solve_strip(name,1,0.,duty=.5)
            r=solve_grid(g,Damage((0,)),physics("hard"),Challenge(sum(d.v)),Grid(4,6),
                         centers=g.centers(),length=.5)
            self.assertLess(abs(r.peak-d.peak()[0]),.005)
            a=solve_strip(name,1,.05,duty=.5)
            b=solve_strip(name,4,.05,reverse=True,duty=.5)
            self.assertAlmostEqual(a.peak()[0],b.peak()[0],places=6)
            self.assertAlmostEqual(a.pressure(.025)-a.pressure(1.175),38.97359378,places=6)

    def test_lab(self):
        with tempfile.TemporaryDirectory() as d:
            src,report=Path(d)/"data.csv",Path(d)/"report.csv"
            cache={}
            def write(stop=False):
                with src.open("w",newline="") as f:
                    w=csv.writer(f)
                    w.writerow(x500.FIELDS)
                    for i,k in enumerate(x500.runs()):
                        _,_,feed,off,code=k
                        if k[2:] not in cache:
                            cache[k[2:]]=solve_strip(code,0 if off=="none" else int(off),
                                                      .05 if feed=="edge" else 0.,duty=.5)
                        m=cache[k[2:]]
                        w.writerow([*k,i,"hold" if stop and i==5 else "ok",*(m.v*60000),
                            .1,sum(m.q)*60000,.2,.15,.05,0.,*[m.pressure(x/1000) for x in x500.TAPS]])
            write()
            self.assertEqual(len(x500.read(src)),108)
            delta=x500.audit(src,report)
            self.assertAlmostEqual(delta,22.137479,places=5)
            with report.open() as f:
                for r in csv.DictReader(f):
                    if r["closed"]=="1":
                        self.assertLess(float(r["theta_lower_micro"]),1.87)
                        self.assertGreater(float(r["theta_upper_micro"]),1.87)
            with self.assertRaises(FileExistsError):
                x500.audit(src,report)
            write(True)
            with self.assertRaisesRegex(ValueError,"stopped"):
                x500.read(src)


if __name__=="__main__":
    unittest.main()
