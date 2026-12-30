"""검수 페이지 점검(로컬 저장 모드 포함). 사용: python3 tests/verify_site.py <주소> [화면 저장 폴더]"""
import sys, json
from playwright.sync_api import sync_playwright as P
U=sys.argv[1]; S=sys.argv[2] if len(sys.argv)>2 else None
with P() as p:
    b=p.chromium.launch()
    for w in (390,1280):
        c=b.new_context(viewport={'width':w,'height':900},permissions=['clipboard-read','clipboard-write']); g=c.new_page(); er=[]; ext=[]
        g.on('pageerror',lambda e:er.append(str(e))); g.on('console',lambda m:er.append(m.text) if m.type=='error' else None)
        g.on('request',lambda r:ext.append(r.url) if 'script.google' in r.url else None)
        g.route('**/*',lambda r:r.abort() if r.request.method=='POST' else r.continue_())  # 실제 시트에 쓰지 않는다
        g.goto(U); assert g.evaluate("document.documentElement.lang")=='vi'
        g.fill('#g-name','Kiểm tra'); g.click('#g-form button[type=submit]')
        assert g.locator('#ask-list li').count()==5
        for code in ('vi2701_teen','vi2701_young'):
            r=g.evaluate("""async c=>{setBook(BOOKS.find(b=>b.code===c));const im=document.getElementById('v-img'),bad=[],pg=[];for(let i=0;i<63;i++){show(i);try{await im.decode()}catch(e){bad.push(i)};if(im.naturalWidth!==book.pw*2)bad.push(i);pg.push(...book.spreads[i].pages)}return{bad,n:pg.length,over:document.documentElement.scrollWidth-innerWidth}}""",code)
            print(w,code,r); assert not r['bad'] and r['n']==124 and r['over']<=0
        # 의견 저장 → 새로고침 → 복사 → 삭제
        local=g.evaluate('LOCAL_MODE')
        if local:
            assert g.is_visible('#lbar'); g.evaluate('show(5)'); g.fill('#p-text','Từ này khó'); g.click('#p-send'); g.wait_for_timeout(200); g.reload()
            g.wait_for_selector('#r-out table'); assert 'Từ này khó' in g.inner_text('#r-out')
            g.click('#lbar-b'); t=g.evaluate('navigator.clipboard.readText()'); print('복사:',t); assert 'Từ này khó' in t and '4/1' in t
            g.evaluate('show(5)'); g.click('#p-thread .note button'); g.wait_for_timeout(200); assert g.evaluate('localNotes().length')==0
        if S: g.evaluate('scrollTo(0,0)'); g.screenshot(path=f'{S}/v{w}.png')
        g.evaluate('show(5)'); g.click('#v-ko'); g.wait_for_function("document.getElementById('v-koimg').naturalWidth>0",timeout=20000)
        assert g.evaluate("(()=>{const s=document.querySelector('#read .stage');return s.scrollWidth-s.clientWidth})()")<=0
        if S: g.locator('#read .viewer').screenshot(path=f'{S}/ko{w}.png')
        g.click('#v-ko'); g.locator('.bar .lang button[lang=ko]').click(); assert '중학교 3학년' in g.inner_text('#ask-h'); assert g.locator('.bar').inner_text()
        if S: g.evaluate('scrollTo(0,0)'); g.screenshot(path=f'{S}/k{w}.png')
        left=g.evaluate(r"document.body.innerText.match(/11[–-]12월|네 권|4권|128면|61일/g)"); assert not left,left
        g.locator('.bar .lang button[lang=vi]').click(); left=g.evaluate(r"document.body.innerText.match(/bốn cuốn|4 cuốn|11–12|128 trang|61 ngày/gi)"); assert not left,left
        g.evaluate("location.hash='#terms'"); g.wait_for_selector('tr.trow'); n=g.locator('tr.trow').count(); ov=g.evaluate('document.documentElement.scrollWidth-innerWidth'); print('표현',n,ov); assert n==28 and ov<=0
        if S: g.screenshot(path=f'{S}/t{w}.png')
        keys=g.evaluate('Object.keys(localStorage)'); assert all('2701' in k for k in keys),keys
        print(w,'오류',er,'시트 요청',len(ext),keys); assert not er; c.close()
print('PASS')
