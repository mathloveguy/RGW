"""Focused physical, numerical and data-integrity checks. No external files."""
import csv
import json
import math
from pathlib import Path
import tempfile
import unittest
import numpy as np
from aperture import Flow,Domain
from assay import FIELDS,plan,freeze,reveal,read,limits
from bearing import gradients,elastic,CORNERS,contact,Section,system
from flow import tube,inverse,fit,WET,A,B,C,Q,P10,P2,W,L,Damage,Layout,Physics,blanket
from layer import solve_grid,Grid,positions
from flute import Stock,Pattern,solve,conductance,MASS,gauge
from cassette import G,analyze,LAWS
from guard import guarded


class Air(unittest.TestCase):
    def test_pipe(self):
        # Smooth circular ceiling at very low flow and a monotone round trip.
        q=np.linspace(-3.,3.,61)
        v,d=inverse(tube(q,2.,1.),2.,1.)
        np.testing.assert_allclose(q,v,atol=1.e-9)
        self.assertTrue((d>0).all())
        # Regression of the digitized data, not a fit-quality threshold.
        self.assertAlmostEqual(np.abs(tube(Q,10.,1.)-P10).max(),24.075475,places=5)
        self.assertAlmostEqual(np.abs(tube(Q[:6],2.,1.)-P2).max(),9.806916,places=5)
        self.assertTrue(all(min(fit(i))>0 for i in range(14)))

    def test_blanket(self):
        self.assertAlmostEqual(blanket(3.05),4*blanket(3.05,both=True))
        self.assertTrue(math.isnan(blanket(10.)))

    def test_open(self):
        # Reference and indexed conductances have identical uniform grids.
        grid=Grid(2,30)
        for g in (Layout(8,"spaced",1,.8),Layout(8,"loop",.5),Layout(6,"dual")):
            a=solve_grid(g,Damage((0,)),grid=grid,check_sparse=True)
            b=solve_grid(g,Damage((g.n-1,)),grid=grid,
                         centers=(np.arange(g.n)+.5)*W/g.n)
            np.testing.assert_allclose(a.sheet,b.sheet[:,::-1],atol=1.e-7)
            self.assertLess(a.error,1.e-6)
            self.assertGreater(a.power,0)
        with self.assertRaises(ValueError):
            solve_grid(g,grid=grid,centers=[0.]*6)

    def test_closed(self):
        grid=Grid(1,120)
        g=guarded(9,6,2)
        r=analyze(g,Damage((0,),.3),LAWS["weak"],grid,check_sparse=True)
        self.assertGreater(r.transfer,0.)
        a=analyze(g,Damage((0,),bridge_lost=True),LAWS["weak"],grid)
        b=solve_grid(Layout(9),Damage((0,)),phy=Physics(theta=WET/2,
                       area=50.,lining=8.,retain=.5),grid=grid,centers=g.centers())
        np.testing.assert_allclose(a.sheet,b.sheet,atol=1.e-7)
        self.assertGreater(a.peak,r.peak)

    def test_poiseuille(self):
        dom=Domain(radius=.5,resolution=4)
        f=Flow(dom)
        f.solve(260.)
        e,p,m=f.diagnostics()
        # Mean bore speed 1, diameter 1.
        expected=32*(dom.incoming+dom.outgoing+dom.bore/dom.diameter)
        np.testing.assert_allclose([e,p],expected,rtol=1.e-7)
        self.assertLess(m,1.e-9)

    def test_rectangular(self):
        a,b=conductance(3.,5.),conductance(5.,3.)
        self.assertEqual(a,b)
        self.assertAlmostEqual(conductance(6.,10.)/a,16)
        self.assertAlmostEqual(1.e-12/(conductance(1.,1.)*1.81e-5),28.454,places=3)
        for h in MASS:
            t=gauge(h)
            self.assertAlmostEqual(900*(2*t+t*(h-2*t)/3),MASS[h])
        for tag in ["none","two","ends","island"]:
            a=solve(Stock(),Pattern("P2",loss=tag))
            self.assertAlmostEqual(a["head"],sum(a[k] for k in ("gallery","flutes","openings")))
            self.assertLess(a["balance"],1.e-8)

    def test_structure(self):
        dims=np.array([2.,1.,.3])
        grad=gradients(dims)
        xyz=CORNERS*dims
        K=elastic(grad,dims.prod()/8,620.,.38)
        np.testing.assert_allclose(K,K.T,atol=1.e-10)
        # Rigid-body translations and infinitesimal rotation do no work.
        z=(np.cross(xyz,[1.,2.,3.])+[2.,3.,4.]).ravel()
        np.testing.assert_allclose(K@z,0.,atol=1.e-9)
        eps=np.array([.01,-.0038,-.0038])
        u=(xyz*eps).ravel()
        self.assertAlmostEqual(u@K@u,620.*dims.prod()*.01**2)
        f,d,g=contact(np.diag([2.,1.,.5]),np.array([0.,0.,4.]),3.)
        np.testing.assert_allclose(f,[1.,2.,0.])
        np.testing.assert_allclose(g,[0.,0.,2.])
        cell=system(Section())
        cell.prepare()
        r=cell.test(24.)
        self.assertGreater(r["clear"],0)
        self.assertLess(r["equilibrium"],1.e-7)


class Assay(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        d=Path(self.temp.name)
        self.a,self.b,self.lock,self.report=[d/k for k in ["ends","mid","forecast","result"]]

    def tearDown(self):
        self.temp.cleanup()

    def write(self,target,stations,error=0.,backflow=False):
        with target.open("w",newline="") as f:
            w=csv.writer(f)
            w.writerow(FIELDS)
            for key in plan(stations):
                u,s=key[-2:]
                for side,scale in [("below",.999),("above",1.001)]:
                    q=u*.12*60*scale
                    p=u*scale*(6+16*s/1000)+error
                    w.writerow([*key,side,q,q*(.9 if backflow else 1),q*.0001,
                                q*.0001,p,.0003,.0001,.001,.0001])

    def test_blind(self):
        self.write(self.a,[100,200])
        self.write(self.b,[150])
        self.assertEqual(freeze(self.a,self.lock,"weak"),0)
        self.assertEqual(reveal(self.a,self.lock,self.b,self.report),0)
        with self.assertRaises(FileExistsError):
            freeze(self.a,self.lock,"weak")

    def test_offset_leak_and_edit(self):
        self.write(self.a,[100,200])
        self.write(self.b,[150],error=.12)
        freeze(self.a,self.lock,"weak")
        self.assertEqual(reveal(self.a,self.lock,self.b,self.report),60)
        self.write(self.a,[100,200],error=.005)
        with self.assertRaises(ValueError):
            reveal(self.a,self.lock,self.b,self.report)
        self.write(self.a,[100,200],backflow=True)
        with self.assertRaises(ValueError):
            read(self.a,[100,200])

    def test_full_pitch(self):
        other=self.a.parent/"pitch"
        self.write(self.a,[100,200])
        self.write(self.b,[150])
        self.write(other,[475])
        self.assertEqual(freeze(self.a,self.lock,"weak"),0)
        self.assertEqual(reveal(self.a,self.lock,self.b,self.report,other),0)
        self.write(other,[475],error=.5)
        self.assertEqual(reveal(self.a,self.lock,self.b,self.report.with_suffix(".err"),other),60)

    def test_missing_nonfinite(self):
        self.write(self.b,[150])
        with self.assertRaises(ValueError):
            read(self.b,[100,200])
        self.b.write_text(self.b.read_text().replace(",0.0003,",",nan,",1))
        with self.assertRaises(ValueError):
            read(self.b,[150])

    def test_reject_inverted_branch(self):
        self.write(self.b,[150])
        with self.b.open() as f:
            rows=list(csv.DictReader(f))
        for row in rows:
            row["dp_pa"]=str(float(row["dp_pa"])/float(row["flux_l_s_m"])**2*.01)
        with self.b.open("w",newline="") as f:
            out=csv.DictWriter(f,fieldnames=FIELDS)
            out.writeheader()
            out.writerows(rows)
        with self.assertRaisesRegex(ValueError,"Cross-rate"):
            read(self.b,[150])


if __name__=="__main__":
    unittest.main()
