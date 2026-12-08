from pathlib import Path
import json
root = Path(__file__).resolve().parent.parent
path = root / 'index.html'
html = path.read_text(encoding='utf-8')
start = html.index('const DATA = ') + len('const DATA = ')
end = html.index(';\nconst descriptionsEN =', start)
data = json.loads((root / 'data.json').read_text(encoding='utf-8'))
encoded = json.dumps(data, ensure_ascii=False, indent=2).replace('</', '<\\/')
path.write_text(html[:start] + encoded + html[end:], encoding='utf-8')
