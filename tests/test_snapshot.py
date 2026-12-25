import unittest,hashlib,json,csv,sys
from pathlib import Path
import openpyxl
root=Path(__file__).resolve().parents[1]
d=root/'snapshot'
def rows(name):
    with (d/(name+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.reader(f))[1:]
class Snapshot(unittest.TestCase):
    def test_integrity(self):
        for file,h in json.loads((d/'sha256.json').read_text()).items():
            self.assertEqual(hashlib.sha256((d/file).read_bytes()).hexdigest(),h)
    def test_archives(self):
        self.assertEqual(sum(r[4]=='True' for r in rows('Archive_audit')),18)
        self.assertEqual(len(rows('Text_overlap')),17)
        self.assertEqual(sum(int(r[2]) for r in rows('Text_overlap')),31178)
    def test_pairs(self):
        entries=rows('Full_evidence')
        self.assertEqual(len(set((r[0],r[1]) for r in entries)),180)
        self.assertEqual(sum(bool(r[3]) for r in entries),89)
        for r in entries:
            if r[3]:
                self.assertNotIn(r[4],['','SRC002','SRC008'])
                self.assertIn(r[6].lower(),r[7].lower())
            self.assertEqual(bool(r[14]),bool(r[3] and r[9] and r[4]==r[10]))
    def test_human(self):
        record=json.loads((d/'human/metrics.json').read_text())
        self.assertEqual((record['ratings'],record['verified_documents']),(0,0))
    def test_workbook(self):
        wb=openpyxl.load_workbook(d/'DT160_results.xlsx')
        self.assertEqual(wb['Temporal'].max_row,358)
        self.assertEqual(wb['Full_evidence'].max_row,181)
        self.assertFalse(any(c.data_type=='f' for s in wb for row in s for c in row))
        wb.close()
if __name__=='__main__':unittest.main()
