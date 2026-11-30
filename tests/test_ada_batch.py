import unittest,tempfile,json
from pathlib import Path
import fitz
from src.ada_batch import run
class TestADA(unittest.TestCase):
    def test_repeat_and_hidden(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); d=fitz.open()
            for _ in range(3): d.new_page()
            d.new_page().insert_text((40,40),'Example Model jailbreak evaluation internal red teaming.'); d.save(p/'a.pdf'); d.close()
            (p/'m.json').write_text(json.dumps([dict(model='Example Model',file='a.pdf',printed_page_offset=-1,source='Fixture')]))
            r=run(p/'m.json',p/'a'); run(p/'m.json',p/'b')
            self.assertEqual(len(r),6); self.assertEqual(r[0]['printed_page'],3); self.assertEqual(r[2]['finding'],'Unclear'); self.assertEqual((p/'a/results.csv').read_bytes(),(p/'b/results.csv').read_bytes())
            with self.assertRaises(ValueError): run(p/'m.json',p/'a')
