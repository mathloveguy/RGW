"""Clean table round-trip. No raw recordings or network needed."""
import csv
import io
from pathlib import Path
import subprocess
import tempfile
import unittest
import numpy as np
from audit import nominal,votes
from signature import calibrate


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir=tempfile.TemporaryDirectory()
        root=Path(cls.dir.name)
        cls.file=root/"example.txt"
        cls.exe=root/"replay"
        cls.weights=root/"weights"
        subprocess.run(["c++","-std=c++17","-O2","-Wall","-Wextra","-pedantic",
                        str(Path(__file__).with_name("replay.cpp")),"-o",str(cls.exe)],check=True)

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def rows(self,t,x):
        self.file.write_text("200 L/h\n"+"".join(
            f"{int(us)}.00\t"+" ".join(f"{z/100:.2f}" for z in a)+"\n" for us,a in zip(t,x,strict=True)))

    def play(self,*args,code=0):
        r=subprocess.run([str(self.exe),str(self.file),*map(str,args)],capture_output=True)
        self.assertEqual(r.returncode,code,r.stderr)
        if not code:
            return np.loadtxt(io.BytesIO(r.stdout),delimiter=",",ndmin=2)

    def test_history(self):
        rng=np.random.default_rng(339)
        q=rng.integers(-66,66,size=(900,3))
        t=(np.arange(900)*10000+2**32-60000)%2**32
        self.rows(t,q)
        y=self.play("history")
        self.assertEqual(y.shape,(3,25))
        z=q.reshape(3,300,3).astype(float)
        truth=np.column_stack([np.log1p(np.mean((z[:,h:,j]-z[:,:-h,j])**2,axis=1)/2)
                               for j in range(3) for h in [1,2,3,4,5,6,8,12]])
        np.testing.assert_allclose(y[:,1:],truth,rtol=1.e-12)
        slope,bias=calibrate([(200,truth[:1]),(2100,truth[1:])])
        np.savetxt(self.weights,np.r_[bias,slope])
        labels=self.play("history",self.weights)
        np.testing.assert_array_equal(labels[:,-1],np.where(truth@slope+bias>0,4,2))
        self.weights.write_text("1 2\n")
        self.play("history",self.weights,code=7)

    def test_total_and_votes(self):
        x=np.zeros((900,3),int)
        x[0:600:2,1]=10
        self.rows(np.arange(len(x))*10000,x)
        for cal in [(9,10,10),(9,1,28),(9,25,25)]:
            y=self.play(*cal)
            np.testing.assert_allclose(y[:,10],np.var(x.reshape(9,100,3),axis=1).sum(axis=1))
            np.testing.assert_array_equal(votes(y[:,:11],cal),y[2::3,-1])

    def test_clipping_time_gap_and_truncation(self):
        t=np.arange(910)*10000
        t[300:]+=30000
        x=np.ones((910,3),int)
        x[710,2]=-3000
        self.rows(t,x)
        y=self.play("history")
        np.testing.assert_array_equal(y[:,0],[1,0,0])
        self.assertTrue((y[1:,1:]==0).all())
        self.rows(t[:299],x[:299])
        self.play(code=6)

    def test_reject_bad_frames(self):
        for s,code in [("23.5 0 0 0",3),("300 0.0001 0 1",4),("400 1 0 1 junk",5)]:
            self.file.write_text("200 L/h\n"+s+"\n")
            self.play(code=code)
        self.assertEqual(nominal("6-25a.txt"),6.25)
        with self.assertRaises(ValueError):
            nominal("M201.txt")


if __name__=="__main__":
    unittest.main()
