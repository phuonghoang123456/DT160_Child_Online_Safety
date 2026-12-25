import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import run as r

class TestDT160(unittest.TestCase):
    def test_agreement(self):
        self.assertEqual(r.compare({1:1,2:0},{1:1,2:2}),[2,.5,1/3,1.0])
    def test_missing(self):
        self.assertEqual(r.compare({},{}),[0,None,None,None])
        self.assertEqual(r.metrics([0,2],4),[2,4,.5,.5,.5,.5])
    def test_constant(self):
        self.assertIsNone(r.compare({1:1},{1:1})[2])
    def test_repeat(self):
        self.assertEqual(r.experiment(42),r.experiment(42))
    @classmethod
    def setUpClass(cls): r.load()
    def test_invalid(self):
        for score in ['0','3','1']:
            row=('current','RB','EC01',*r.criteria['EC01'],score,'SRC001','section','note')
            with patch.object(r,'rows',return_value=[row]),self.assertRaisesRegex(ValueError,'evidence|full review'):
                r.ratings(Path('test.xlsx'),{} if score=='1' else {('SRC001','current'):True})
    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as td:
            w=Path(td)
            with patch.object(r,'W',w),patch.object(r,'OUT',w/'results'):
                r.load()
                r.init()
                path=w/'R1_A.xlsx'
                before=r.sha(path)
                r.init()
                self.assertEqual(before,r.sha(path))
                r.analyze()
                self.assertTrue((r.OUT/'DT160.xlsx').exists())
                self.assertEqual(r.evidence(),{})
if __name__=='__main__': unittest.main()
