import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlparse
ROOT = Path(__file__).resolve().parent.parent
class DirectoryTests(unittest.TestCase):
    def test_data(self):
        data = json.loads((ROOT/'data.json').read_text())
        self.assertEqual(len(data), 50)
        self.assertEqual(len({x['url'] for x in data}), 50)
        self.assertEqual({x['category'] for x in data}, {'general','photo','minimal','stock','wide','gaming','art','live'})
        for item in data:
            self.assertTrue(all(item.get(k) for k in ('name','url','description','platform','category')))
            url=urlparse(item['url'])
            self.assertEqual(url.scheme, 'https')
            self.assertTrue(url.hostname)
    def test_embedded_data_synced(self):
        html=(ROOT/'index.html').read_text()
        data=re.search(r'const DATA = (.*?);\nconst descriptionsEN =',html,re.S).group(1)
        self.assertEqual(json.loads(data),json.loads((ROOT/'data.json').read_text()))
    def test_safety_and_assets(self):
        html=(ROOT/'index.html').read_text()
        self.assertIn('noopener noreferrer',html)
        self.assertIn('شرایط ثبت‌نام',html)
        self.assertTrue((ROOT/'icon.svg').exists())
if __name__=='__main__': unittest.main()
