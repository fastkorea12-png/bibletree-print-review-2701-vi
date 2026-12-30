# 바이블트리 2027년 1–2월 베트남어판 검수 (청소년·청년)

- 페이지: https://fastkorea12-png.github.io/bibletree-print-review-2701-vi/ (베트남어 기본, 위 띠에서 한국어 전환)
- 두 권 각 124면, 63펼침. 11–12월 베트남어 검수 페이지의 화면을 옮겨 왔고, 기존 페이지·기록과는 분리되어 있다.
- 책 코드 `vi2701_teen` `vi2701_young`, 표현 확인 탭 `vi2701_term`. 브라우저 저장 이름은 모두 `btvi2701-…`.
- ‘한국어판 나란히’ 그림은 한국어 1–2월 검수 페이지에서 불러온다.
- **12/30 수정판.** 야민 목사님 의견(절기 이름 35일), 가운뎃점 정리, 인히 의견 4건, 선명해진 6.26mm 표지 반영. 본문·표지 PDF 내려받기(`pdf/`) 추가.
- 그림 주소 뒤 `?v=`는 PDF 해시에서 만든다(옛 그림이 남지 않게).

## 지금 의견 저장 상태
**공동 저장 켜짐(2026-12-23).** 전용 시트 `바이블트리 2027 1–2월 베트남어 검수 기록`의 `검수_2027_01-02_VI` 탭에 모인다. 서버 추가·조회·삭제를 시험했고 시험 의견은 지웠다. 연결 전에 브라우저에 남긴 의견은 화면의 ‘이 의견 보내기’로 올릴 수 있다.

## 의견 저장을 다시 만들어야 할 때 (Google 계정 소유자가 직접)
1. Google Drive에서 **새** 스프레드시트를 만든다. 예: `바이블트리 2027 1–2월 베트남어 검수 기록`. 기존 두 검수 시트는 쓰지 않는다.
2. 그 시트에서 확장 프로그램 → Apps Script. 기본 코드를 지우고 `apps-script/Code.gs` 전체를 붙여 넣어 저장한다.
3. 함수 목록에서 `setupIssueSheet`를 골라 실행하고 권한을 승인한다. 시트에 `검수_2027_01-02_VI` 탭이 생긴다.
4. 배포 → 새 배포 → 웹 앱. 실행 계정: 나 / 액세스 권한: 모든 사용자 → 배포.
5. 나온 주소(`https://script.google.com/macros/s/…/exec`)를 `review-config.json`의 `sheetUrl`에 넣는다.
6. `python3 -I tools/build_index.py` 실행 후 commit·push. 페이지에서 의견 하나를 남기고 새로고침해 보이는지 확인한 뒤 지운다.

## 다시 만들기
원고·조판을 고친 뒤:

    python3 -I tools/make_site.py . _tmp/pages
    python3 -I tools/make_terms.py
    python3 -I tools/build_index.py
    node tests/apps_script_test.cjs
    python3 -m http.server 8279 --bind 127.0.0.1    # 다른 창에서
    python3 tests/verify_site.py http://127.0.0.1:8279/

`terms.json`의 순서가 표현 의견의 번호이므로, 의견을 받기 시작한 뒤에는 순서를 바꾸지 말고 끝에만 더한다.
