"""베트남어 1–2월판 검수 그림·data.json. 사용: python3 -I tools/make_site.py . _tmp/pages   (원고·PDF는 읽기만)"""
import hashlib, json, os, re, shutil, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image
ROOT = Path(os.path.expanduser('~/orca/projects/바이블트리/집필')); VI = ROOT / '2027-01-02_베트남어'; PDF = VI / '조판/pdf'
S = Path(sys.argv[1]); TMP = Path(sys.argv[2])
BOOKS = [('vi2701_teen', '청소년', 'Thanh thiếu niên', 'ThanhThieuNien'), ('vi2701_young', '청년', 'Thanh niên', 'ThanhNien')]
SPREADS = [[1]] + [[i, i + 1] for i in range(2, 124, 2)] + [[124]]
LABEL = {0: '속표지', 1: '이렇게 읽어요 · 여는 글', 61: '말씀 지도 · 두 달 돌아보기', 62: '기도 노트 · 판권'}
nfc = lambda s: unicodedata.normalize('NFC', s)

def ko_title(m, d, age):
    t = nfc((ROOT / f'2027-01-02_집필/2027-{m:02d}-{d:02d}.md').read_text()).split(f'## {age}\n')[1].split('\n## ')[0]
    return re.search(r'^### 제목:\s*(.+)$', t, re.M)[1].strip()

def book(b):
    code, age, vage, name = b
    pdf = PDF / f'BibleTree_2027_01-02_{name}_VI_A5.pdf'; sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    pd = TMP / f'{code}_{sha[:12]}'
    if len(list(pd.glob('p-*.png'))) != 124:
        pd.mkdir(parents=True, exist_ok=True)
        def part(a): subprocess.run(['pdftoppm', '-r', '130', '-png', '-f', str(a), '-l', str(min(a + 30, 124)), str(pdf), str(pd / 'p')], check=True)
        with ThreadPoolExecutor(3) as ex: list(ex.map(part, range(1, 125, 31)))
    pages = sorted(pd.glob('p-*.png')); assert len(pages) == 124
    days = json.loads((VI / f'조판/design/days-{age}.json').read_text())['days']; assert len(days) == 59
    pw, ph = Image.open(pages[0]).size; tw = 200; th = round(tw / 2 * ph / pw); cols = 10; rows = -(-len(SPREADS) // cols)
    out = S / 'img' / code; out.mkdir(parents=True, exist_ok=True)
    sprite = Image.new('RGB', (cols * tw, rows * th), 'white'); items = []
    for k, sp in enumerate(SPREADS):
        cv = Image.new('RGB', (pw * 2, ph), 'white')
        for j, n in enumerate(sp): cv.paste(Image.open(pages[n - 1]).convert('RGB'), (pw if n == 1 else j * pw, 0))
        cv.save(out / f's{k:02d}.jpg', quality=80, optimize=True, progressive=True)
        sprite.paste(cv.resize((tw, th), Image.LANCZOS), (k % cols * tw, k // cols * th))
        it = {'pages': sp}
        if k in LABEL: it['label'] = LABEL[k]
        else:
            d = days[k - 2]
            it.update(date=f"{d['m']}/{d['d']}", wd=d['wd'], title=d['title'], ko=ko_title(d['m'], d['d'], age), theme=d['theme'], ref=d['ref'])
        items.append(it)
    sprite.save(out / 'thumbs.jpg', quality=78, optimize=True)
    subprocess.run(['pdftoppm', '-r', '150', '-png', '-singlefile', str(PDF / f'표지/BibleTree_2027_01-02_{name}_VI_Spread_A5_spine6.26mm_bleed2mm.pdf'), str(TMP / f'cover_{code}')], check=True)
    c = Image.open(TMP / f'cover_{code}.png').convert('RGB'); m = round(2 / 25.4 * 150); c = c.crop((m, m, c.width - m, c.height - m))
    c.save(out / 'cover.jpg', quality=84, optimize=True, progressive=True)
    # 내려받기용 PDF(본문 재단 크기, 펼침 표지)
    pdfs = []; (S / 'pdf').mkdir(exist_ok=True)
    for kind, f in (('body', pdf), ('cover', PDF / f'표지/BibleTree_2027_01-02_{name}_VI_Spread_A5_spine6.26mm_bleed2mm.pdf')):
        shutil.copyfile(f, S / 'pdf' / f.name); raw = f.read_bytes()
        pdfs.append({'kind': kind, 'file': f.name, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    ver = hashlib.sha256(''.join(x['sha256'] for x in pdfs).encode()).hexdigest()[:10]  # 그림 주소 뒤에 붙여 옛 그림이 남지 않게
    return {'ver': ver, 'pdfs': pdfs, 'code': code, 'age': age, 'vage': vage, 'paper': 'A5', 'pw': pw, 'ph': ph, 'tw': tw, 'th': th, 'cols': cols, 'spreads': items, 'cw': c.width, 'ch': c.height, 'pdfSha256': sha}

if __name__ == '__main__':
    TMP.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(2) as ex: books = list(ex.map(book, BOOKS))
    (S / 'data.json').write_text(json.dumps({'books': books}, ensure_ascii=False)); print([(b['code'], len(b['spreads']), b['pw'], b['ph']) for b in books])
