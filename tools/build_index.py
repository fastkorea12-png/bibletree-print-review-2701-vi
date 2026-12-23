"""tools/template.html + data.json + review-config.json → index.html. 사용: python3 -I tools/build_index.py
sheetUrl이 비어 있으면 의견은 보는 사람의 브라우저에만 저장된다(화면에 안내가 뜸)."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
cfg = json.loads((R / 'review-config.json').read_text()); url = cfg['sheetUrl']
assert url == '' or url.startswith('https://script.google.com/macros/s/')
KR = 'AKfycbwpepueY_g4Yd2qHixsk'; OLD = 'AKfycbzRtcsJL7GkVG7dK6JGqEIUq'
assert KR not in url and OLD not in url, '기존 검수 서버 주소는 쓰지 않는다'
data = json.loads((R / 'data.json').read_text())
for b in data['books']:
    assert b['code'] in cfg['bookCodes'] and [p for s in b['spreads'] for p in s['pages']] == list(range(1, 125))
t = (R / 'tools/template.html').read_text().replace('/*DATA*/', json.dumps(data, ensure_ascii=False), 1).replace('/*SHEET_URL*/', url)
t = t.replace('</style>\n\n', '</style>\n<style>body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style>\n</head>\n<body>\n\n', 1)
assert '<body>' in t
head = '<!doctype html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="robots" content="noindex">\n'
(R / 'index.html').write_text(head + t + '\n</body>\n</html>\n'); print('index.html', '시트 연결' if url else '브라우저에만 저장')
