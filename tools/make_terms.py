"""원어민 확인용 표현 목록 → terms.json. 예문은 베트남어 원고에서 자동으로 찾는다.
사용: python3 -I tools/make_terms.py   (원고는 읽기만)"""
import json, os, re, sys, unicodedata
from pathlib import Path
SRC = Path(os.path.expanduser('~/orca/projects/바이블트리/집필/2027-01-02_베트남어/원고'))
A = '쉬운 말인지'; B = '교회 용어'; C = '옛 성경 말'; D = '말투·부르는 말'
# (묶음, 한국어, 지금 표현, 다른 후보, 원어민에게 묻는 말(베트남어), 한국어 메모, 예문 찾을 말)
T = [
 (A,'은혜','ân điển (ơn Chúa cho không)',['ân điển','ơn Chúa'],'Lần đầu có thêm phần giải nghĩa trong ngoặc. Học sinh lớp 9 có hiểu không? Giải nghĩa có tự nhiên không?','처음 나올 때 괄호로 풀어 씀. 풀이가 자연스러운지.','ân điển (ơn'),
 (A,'소망','sự trông cậy',['hy vọng','niềm hy vọng'],'Kinh Thánh 1934 dùng “sự trông cậy”. Các em có hiểu là “hy vọng” không?','성경 본문 표현을 따름. 학생이 ‘희망’으로 알아듣는지.','sự trông cậy'),
 (A,'열매를 맺다','ra trái',['kết quả','sinh trái'],'Chúng tôi dùng “ra trái” để giải nghĩa “kết quả” trong Kinh Thánh 1934. Có dễ hiểu không?','1934역 ‘kết quả’를 쉽게 푼 말.','ra trái'),
 (A,'원어 설명 문장','Tiếng gốc cũng dùng chữ này',['Trong nguyên ngữ cũng là từ này','Bản gốc cũng dùng từ này'],'Câu này lặp lại nhiều lần trong phần Giải thích từ ngữ. Có tự nhiên và dễ hiểu không?','어휘 풀이에 60번 넘게 나오는 문장이라 자연스러운지 중요함.','Tiếng gốc cũng dùng chữ này'),
 (A,'긍휼·자비','thương xót',['lòng thương xót','lòng thương'],'Từ này có dễ hiểu với lớp 9 không, hay cần giải thích thêm?','중3에게 쉬운지.','thương xót'),
 (A,'생활','đời sống',['cuộc sống','sinh hoạt hằng ngày'],'Trong sách này “đời sống” và “cuộc sống”, từ nào gần với lời nói của các em hơn?','또래 말에 더 가까운 쪽.','đời sống'),
 (A,'광야 세대','thế hệ ở đồng vắng',['dân Y-sơ-ra-ên trong sa mạc'],'Các em có hiểu “đồng vắng” là nơi hoang vắng, sa mạc không?','‘광야’가 통하는지.','ở đồng vắng'),
 (A,'자기를 살피다','tự xét',['xem lại chính mình','xét lại lòng mình'],'Lấy từ I Cô-rinh-tô 11:28. Trong phần giải thích có cần đổi sang cách nói dễ hơn không?','고전 11:28의 표현. 해설에서는 더 쉬운 말이 나은지.','tự xét'),
 (B,'주현절','Lễ Chúa bày tỏ chính Ngài',['Lễ Hiển Linh','Lễ Chúa Hiển Linh'],'Đã đổi từ “Lễ Hiển Linh” theo góp ý ngày 28/12. Tên này có dễ hiểu không?','12/28 의견에 따라 “Lễ Hiển Linh”에서 바꿈.','Lễ Chúa bày tỏ chính Ngài'),
 (B,'재의 수요일','Thứ Tư Lễ Tro',['Thứ Tư Tro'],'Tên này có quen thuộc với Hội Thánh Tin Lành không? Có cần giải thích thêm không?','가톨릭 용어로만 들리는지.','Thứ Tư Lễ Tro'),
 (B,'사순절','Mùa Chay',['Mùa Thương Khó'],'Trong Hội Thánh Tin Lành, “Mùa Chay” hay “Mùa Thương Khó” phù hợp hơn?','개신교에서 자연스러운 이름.','Mùa Chay'),
 (B,'성찬','Tiệc Thánh',['bàn tiệc của Chúa','Lễ Tiệc Thánh'],'Sách dùng “Tiệc Thánh” cho thánh lễ và “bàn tiệc của Chúa” cho hình ảnh bàn ăn. Có gây nhầm không?','두 표현을 구별해 쓴 것이 헷갈리지 않는지.','Tiệc Thánh'),
 (B,'세례','phép báp-têm',['chịu phép báp-têm','nhận phép báp-têm','lễ rửa tội'],'Dùng “chịu phép báp-têm” và “làm phép báp-têm” có đúng và tự nhiên không?','동사 짝(chịu/làm)이 자연스러운지.','phép báp-têm'),
 (B,'성도','tín hữu',['thánh đồ','anh chị em trong Hội Thánh'],'“tín hữu” có phù hợp với học sinh và thanh niên không?','연령에 맞는지.','tín hữu'),
 (B,'감사하다','tạ ơn',['cảm tạ','cảm ơn'],'Trong sách thống nhất dùng “tạ ơn” (với Chúa) và “cảm ơn” (với người). Có đúng không?','하나님께는 tạ ơn, 사람에게는 cảm ơn으로 통일.','tạ ơn'),
 (B,'고백의 말','lời xưng nhận',['lời tuyên xưng','lời xưng tội'],'Khi nói về đức tin, “lời xưng nhận” có rõ nghĩa không? Có bị hiểu là “xưng tội” không?','‘죄 고백’으로 오해되지 않는지.','lời xưng nhận'),
 (B,'동방 박사','các nhà thông thái phương Đông',['các thầy bác sĩ','ba nhà thông thái'],'Kinh Thánh 1934 viết “thầy bác sĩ”. Chúng tôi giải nghĩa là “nhà thông thái” để các em khỏi hiểu là bác sĩ khám bệnh.','‘thầy bác sĩ’가 의사로 오해될까 봐 풀이함.','nhà thông thái'),
 (B,'교제','thông công',['hiệp một','sự kết nối trong Chúa'],'Từ này có dễ hiểu với lớp 9 không?','중3에게 쉬운지.','thông công'),
 (C,'일꾼·종','kẻ giúp việc',['người phục vụ','người giúp việc'],'Kinh Thánh 1934 dùng “kẻ giúp việc”. Các em có hiểu là người làm việc nhà không? Phần giải thích đã đủ chưa?','‘가사 도우미’로 오해되지 않는지.','kẻ giúp việc'),
 (C,'열매 맺고 자라다','kết quả và tấn bộ',['ra trái và lớn lên'],'“kết quả”, “tấn bộ” là chữ cũ. Phần giải nghĩa “ra trái và lớn lên” có đúng không?','옛말 풀이가 맞는지(골 1:6).','tấn bộ'),
 (C,'뿌리를 내리다','bén rễ',['đâm rễ','châm rễ'],'Kinh Thánh 1934 viết “châm rễ” (Cô-lô-se 2:7), “đâm rễ” (Ê-phê-sô 3:17). Trong bài viết chúng tôi dùng “bén rễ”. Ba cách này có gây rối không?','성경 두 곳의 글자가 달라 본문 글에서는 bén rễ로 통일.','bén rễ'),
 (C,'징계','sửa phạt',['kỷ luật','dạy dỗ'],'Từ này nghe có quá nặng với các em không?','너무 무겁게 들리는지.','sửa phạt'),
 (C,'근심·미워하심','gớm ghiếc',['đau buồn','chán ghét'],'Thi-thiên 95:10 dùng “gớm ghiếc”. Phần giải thích có giúp hiểu đúng lòng Chúa không?','시 95:10. 한국어 ‘근심’과 어감이 달라 풀이를 봐 주셔야 함.','gớm ghiếc'),
 (C,'권세','quyền phép',['quyền năng','uy quyền'],'Các em có hiểu đúng không, hay sẽ nghĩ đến phép thuật?','마술처럼 들리는지.','quyền phép'),
 (C,'창조주','Đấng Tạo Hóa',['Đấng Dựng Nên','Đấng tạo ra muôn vật'],'Cách viết và cách gọi này có phù hợp không?','표기와 부르는 말이 맞는지.','Đấng Tạo Hóa'),
 (D,'독자를 부르는 말','bạn · chúng ta',['các em','các bạn'],'Thanh thiếu niên và Thanh niên đều dùng “bạn” và “chúng ta”. Có đúng tuổi, đủ thân thiện mà không trẻ con không?','두 연령의 호칭이 알맞은지, 청년에게 유치하지 않은지.','Hôm nay, bạn'),
 (D,'사마리아 여자','người đàn bà Sa-ma-ri · bà',['người phụ nữ Sa-ma-ri · chị'],'Kinh Thánh 1934 dùng “người đàn bà”. Trong bài viết có nên đổi thành “người phụ nữ” không? Gọi “bà” có ổn không?','오늘 말로는 phụ nữ가 더 정중할 수 있음.','người đàn bà'),
 (D,'따옴표','‘…’ và “…”',['chỉ dùng “…”'],'“…” dùng cho lời Kinh Thánh, ‘…’ dùng cho lời nói hay ý nghĩ thường. Người đọc có thấy lạ không?','성경 인용은 큰따옴표, 일반 말·생각은 작은따옴표.','‘Chỉ cần'),
]
nfc = lambda s: unicodedata.normalize('NFC', s)
def example(key):
    for f in sorted(SRC.glob('*.md')):
        age = None
        for line in nfc(f.read_text()).splitlines():
            m = re.match(r'^## (청소년|청년)\s*$', line)
            if m: age = m[1]; continue
            if line.startswith('## '): age = None
            if not age or nfc(key) not in line or line.startswith('#'): continue
            s = next((x for x in re.split(r'(?<=[.!?])\s+', re.sub(r'^(?:질문 [123]|기도|활동·실천)\s+|^/ ', '', re.sub(r'\*\*|^- ', '', line))) if nfc(key) in x), line)
            y, mo, d = f.stem.split('-')
            return s.strip(), f'{int(mo)}/{int(d)} {age}'
    raise SystemExit(f'예문 없음: {key}')
out = []
for i, (g, ko, vi, alts, ask, note, key) in enumerate(T, 1):
    ex, ref = example(key)
    out.append({'id': f'e{i:02d}', 'group': g, 'ko': ko, 'vi': vi, 'alts': [{'vi': a} for a in alts], 'status': '검토', 'note': note, 'note_vi': ask, 'example_vi': ex, 'example_ref': ref})
Path(__file__).resolve().parents[1].joinpath('terms.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(len(out), '개'); [print(o['id'], o['example_ref'], '|', o['example_vi'][:150]) for o in out]
