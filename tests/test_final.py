import gzip,zlib,json,tempfile,unittest,sys
from pathlib import Path
from unittest.mock import patch
from email.message import Message
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'study'))
import experiment as e,history as h
from codec_http import decode
class Suite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts,_=e.inputs()
        cls.ref={r['source_id']:r for r in h.find.inputs()}
        cls.logs={r['id']:r for r in h.dl.read(e.I/'history_log.csv')}
    def plan(self,k):return h.proposed(self.ref[k],self.logs[k])
    def test_late(self):
        self.assertNotEqual(self.plan('SRC002')['status'],'READY')
        self.assertEqual(int(self.plan('SRC002')['days_before']),-90)
    def test_slash(self):
        self.assertTrue(self.plan('SRC015')['request_url'].endswith('conduct/'))
    def test_stamp(self):
        self.assertIn('20240609103748id_',self.plan('SRC006')['request_url'])
        self.assertIn('20240530191714id_',self.plan('SRC001')['request_url'])
    def test_wrong_stamp(self):
        r=self.plan('SRC003')
        self.assertFalse(h.dl.exact(r['request_url'],'20200101000000',r['source_url']))
    def test_encoding(self):
        self.assertEqual(decode(zlib.compress(gzip.compress(b'abc')),'gzip, deflate',100),b'abc')
    def test_expansion(self):
        with self.assertRaises(ValueError):decode(gzip.compress(b'x'*10000),'gzip',99)
    def test_truncated(self):
        with self.assertRaises(ValueError):decode(gzip.compress(b'x')[:-2],'gzip',99)
    def test_missing_anchor(self):
        with self.assertRaises(ValueError):e.locate('paragraph one','absent')
    def test_anchor(self):self.assertEqual(e.locate('one\ftwo  three','two three'),'page 2')
    def test_review(self):
        rows=e.review(self.texts)
        self.assertEqual(len(set((r[0],r[1]) for r in rows)),180)
        self.assertEqual(sum(r[5] is None for r in rows),80)
        self.assertTrue(all(r[5] is None or r[6] and r[7] and r[8] for r in rows))
    def test_confusion(self):self.assertEqual(e.classify([True,True,False,False],[True,False,True,False])[:8],[1,1,1,1,.5,.5,.5,.5])
    def test_cache(self):
        r=self.plan('SRC003')
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp)
            folder=base/'dt160/work/historical_downloads/7f02af7b115d5c37'
            folder.mkdir(parents=True)
            raw=gzip.compress(b'<html><body><p>'+b'archived policy '*60+b'</p></body></html>')
            with patch.object(h.dl,'build_opener') as opener:
                res=opener.return_value.open.return_value.__enter__.return_value
                res.status=200
                res.url=r['request_url']
                res.headers=Message()
                res.headers['Content-Encoding']='gzip'
                res.headers['Content-Type']='text/html'
                res.read.return_value=raw
                h.dl.retrieve(r,folder)
            (base/"study/inputs").mkdir(parents=True)
            (base/"study/inputs/history_log.csv").write_bytes((e.I/"history_log.csv").read_bytes())
            with patch.object(h,'ROOT',base):
                rows,old=h.collect(base,base,self.texts)
                self.assertEqual(set(old),{'SRC003'})
                self.assertEqual(rows[2]['reviewed'],'NO')
            (folder/r['file']).write_bytes(b'changed')
            with self.assertRaises(ValueError):h.original(r,[folder])
if __name__=='__main__':unittest.main()
