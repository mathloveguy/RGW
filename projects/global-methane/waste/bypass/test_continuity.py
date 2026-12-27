import csv
import tempfile
import unittest
from pathlib import Path
from banktest import FLAT
from lineup import coupled
from continuity import simulate
from windows import properties
from qualification_r3 import sequence,check,COLUMNS,branch,audit


class TestContinuity(unittest.TestCase):
    def test_waterfall(self):
        self.assertAlmostEqual(coupled("S3","row 1",2,60)["unserved"],.576111111111/2)
        self.assertEqual(coupled("D3x4","row 1",2,60)["unserved"],0.)
        g=FLAT[0]
        loss=simulate(g,"outside",2,60)
        self.assertEqual(loss["complete"],1)
        self.assertAlmostEqual(loss["q"],1.7283333333)
        self.assertLess(loss["peak"],100.)
        self.assertGreater(simulate(g,"middle plus pair",2,60)["peak"],100.)
        self.assertEqual(simulate(g,"crushed",2,60)["complete"],0)

    def test_rebalanced(self):
        from pitch_r3 import offer
        base=FLAT[0]
        alt=offer(600)
        self.assertAlmostEqual(sum(x[-1] for x in base.routed()),sum(x[-1] for x in alt.routed()))
        self.assertEqual([round(x*1000) for x in alt.centers()],[600,1450,2550,3400])
        p=simulate(alt,"outside plus patch",2,60)["peak"]
        self.assertLess(p,simulate(base,"outside plus patch",2,60)["peak"])
        self.assertGreater(simulate(alt,"middle plus pair",2,60)["peak"],100.)
        for inner in (False,True):
            self.assertLess(simulate(alt,"outside plus pair",2,60,.3,12.,inside=inner)["peak"],100.)

    def test_stagger(self):
        a,b=properties()
        self.assertEqual(a["gross_mm2"],b["gross_mm2"])
        self.assertAlmostEqual(a["clear_mm"],14.5)
        self.assertAlmostEqual(b["clear_mm"],10.)
        self.assertGreater(b["min_section_modulus_fraction"],a["min_section_modulus_fraction"])
        self.assertLess(b["min_section_modulus_fraction"],b["Ix_fraction"])

    def test_gated(self):
        with tempfile.TemporaryDirectory() as d:
            src,out=Path(d)/"raw",Path(d)/"out"
            with src.open("w",newline="") as f:
                w=csv.writer(f)
                w.writerow(COLUMNS)
                for i,k in enumerate(sequence()):
                    q=k[-1]
                    p=branch(q)*.5
                    values=[*k,str(i),"ok",60*q,30*q,30*q,.005,.002,p,p,.02,.01,.05,.01]
                    w.writerow(values)
            self.assertEqual(audit(src,out),0)
            with self.assertRaises(FileExistsError):
                audit(src,out)
            r=dict(zip(COLUMNS,values,strict=True))
            r["first_flow_pa"]=90.
            self.assertEqual(check(r)[1]["verdict"],"hold")
            r["in_l_min"]=7.
            with self.assertRaises(ValueError):
                check(r)
            r["status"]="stop"
            with self.assertRaises(ValueError):
                check(r)


if __name__=="__main__":
    unittest.main()
