"""Independent conservation, mirror, fabrication and rejected-data checks."""
import csv
from dataclasses import replace
import tempfile
from pathlib import Path
import unittest
import numpy as np

from accept import batch,audit,reference,plan,columns,check,A,B as coef,C
from assay import read,forecast
from flow import fit
from layer import Grid,Damage,Challenge
from return_test import MEDIA
from refit import A as first,B
from skip import F6,solve,L,ARC
from weave import pairs,event
from source import Sink,budget
from spread import fail
from shape import Cut
from spacer import NEW,check as fitcheck
from guide import REF,ENTRY
from loaded import catalog,analyze,PINCH


class Return(unittest.TestCase):
    def test_arrangement(self):
        self.assertEqual([len(pairs(n)) for n in (2,4,6,8)],[1,2,5,14])
        for g in [first,B]:
            ends=[e for e in g.routes() if e[0]==0]
            self.assertEqual(sorted(k for t,i,j,l,h in ends for k in (i,j)),list(range(6)))
            self.assertTrue(all(j-i>=2 for t,i,j,l,h in ends))
            np.testing.assert_allclose(g.centers()+g.centers()[::-1],4.)
        self.assertAlmostEqual(B.material(),196.3699984747)
        np.testing.assert_allclose([coef,C],fit())
        for t,i,j,length,raised in B.routes():
            part="raised" if raised else "low"
            self.assertAlmostEqual(reference(part,1.,False),(length+.4)*(A+coef)+C)

    def test_reflections_and_loss(self):
        grid=Grid(2,60)
        for g in (first,B):
            results=[]
            for i,k in ((0,12),(5,47)):
                z,d=event(g,60,(i,),k,1)
                results.append(solve(z,grid,MEDIA["heavy"],d,check_sparse=True))
            np.testing.assert_allclose(results[0].sheet,results[1].sheet[::-1,::-1],atol=1.e-6)
            z,d=event(g,60,(0,1),29,1)
            self.assertEqual({j for j,q in d.extra if q<0},{0,1})
            self.assertFalse(z.lost)
            z,d=event(g,60,(1,),59,1)
            self.assertEqual(z.lost,((1.,1,4),))
        near=solve(B,grid,MEDIA["heavy"],Damage((0,1)))
        equal=solve(F6(plain=True),grid,MEDIA["heavy"],Damage((0,1)))
        self.assertLess(near.peak,equal.peak)
        z,d=fail("dual",Cut(5,.12,mode="dual"),grid,[((0,),0),((0,),59)])
        self.assertEqual(d.far,(0,))
        self.assertIn((0,-1.),d.extra)

    def test_tag(self):
        grid=Grid(1,60)
        for p in (0.,.305,3.05):
            r=budget(B,MEDIA["trial"],Challenge(),Damage((0,)),None,grid,p)
            self.assertAlmostEqual(r["tagged"]+r["to_other"],3.05,places=5)
            self.assertAlmostEqual(r["gross"]+r["gross_to_other"],3.05+r["foreign_in"],places=5)
            self.assertLessEqual(r["gross"],3.05*1.10+1.e-6)
            if p==0:
                self.assertAlmostEqual(r["share"],1.)
                self.assertEqual(r["foreign_in"],0.)
        # Two equally strong inlets. One is unlabelled, half the mixture
        # flows to a second sink, and half reaches the common receiver.
        s=Sink(0.,0.)
        s.track(np.array([0,1]),np.array([1,2]),np.array([1.,1.]),
                np.array([1.,0.,0.]),np.array([-1.,1.,0.]))
        self.assertAlmostEqual(s.labelled,.5)
        self.assertAlmostEqual(s.released,.5)

    def test_mask(self):
        g,p,f=catalog("T9.12.1")
        r=analyze(g,Damage((0,),.78),PINCH,Grid(2,240),p,f)
        self.assertAlmostEqual(r.peak,74.76,places=2)
        self.assertGreater(r.peak,analyze(g,Damage((0,),.78),PINCH,Grid(2,240),p,
                            replace(f,shield=False)).peak)
        # Fully covered dummy and finite terminal damage leave floating
        # inlet stubs. The pressure datum cannot add flow to them.
        g=Cut(6,.25,spans=((28.,30.5),))
        d=Damage((0,),.95,((0,.99),))
        z=solve(g,Grid(1,60),p,d,Challenge(shield=True),check_sparse=True)
        self.assertLess(z.error,1.e-6)

    def test_fit(self):
        self.assertLess(REF.clearance()[0],0.)
        self.assertGreater(ENTRY.clearance()[0],0.)
        self.assertLess(fitcheck(ENTRY,18.,350.,.048)["remaining"],0.)
        self.assertGreater(fitcheck(NEW,20.,350.,.048)["remaining"],.35)
        self.assertLess(NEW.clearance(tilt=5.)[0],0.)


class Readings(unittest.TestCase):
    def sample(self,key,tubes,loss=0.,weak=False):
        q=key[-1]*60*(1. if tubes else .180)
        if tubes:
            taps=[]
            p=.83*reference(key[2],key[-1],False)
        else:
            # One-dimensional strip with known effective transmissivity.
            step=key[-1]/1000*.18*11.8/(1.8e-6 if weak else 2.6e-6)
            p=4*step
            taps=[p-(i+.5)*step for i in range(4) for _ in range(3)]
            if key[3]=="reverse":
                taps=taps[::-1]
        return [q,q,.001*q,loss,p,.002,.001,.01,.002]+taps

    def test_good(self):
        with tempfile.TemporaryDirectory() as d:
            sheet,tubes,out=[Path(d)/s for s in ["sheet","tubes","report"]]
            for dst,t in ((sheet,False),(tubes,True)):
                with dst.open("w",newline="") as f:
                    w=csv.writer(f)
                    w.writerow(columns(t))
                    for key in plan(t):
                        w.writerow([*key,*self.sample(key,t)])
            self.assertFalse(audit(sheet,tubes,out))
            with out.open() as f:
                self.assertEqual(len(list(csv.DictReader(f))),288)
            with self.assertRaises(FileExistsError):
                audit(sheet,tubes,out)

    def test_rejections(self):
        key=next(plan(False))
        z=check(key,self.sample(key,False,weak=True),False)
        self.assertIn("low_sheet",z["flags"])
        with self.assertRaisesRegex(ValueError,"bypass"):
            check(key,self.sample(key,False,.001),False)
        s=self.sample(key,False)
        s[9:]=s[9:][::-1]
        with self.assertRaisesRegex(ValueError,"direction"):
            check(key,s,False)
        data={k:self.sample(k,False) for k in plan(False)}
        other=key[:-1]+(.01,)
        data[other][9:]=data[key][9:]
        with self.assertRaisesRegex(ValueError,"gradient"):
            list(batch(data,False))
        t=next(plan(True))
        v=self.sample(t,True)
        v[4]=15.
        self.assertIn("component",check(t,v,True)["flags"])


if __name__=="__main__":
    unittest.main()
