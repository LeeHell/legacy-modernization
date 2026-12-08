# 일부러 깨 보기 — 기능 중심 테스트가 버그를 잡는가(2022 원본 `.venv`)

방법: notes/keep.md 의 줄마다 그 결과를 만드는 앱 코드에 버그를 하나 넣고 그 줄의 테스트 하나만 돌린 뒤 `git restore`로 되돌렸다(한 번에 하나).
명령: `.\.venv\Scripts\python.exe manage.py test tests.test_features.BakeryFeatureTests.<테스트>` — 2026-12-08.

| 번호 | 지킬 기능 | 넣은 버그 | 파일 | 결과 |
|---|---|---|---|---|
| K01 | 메뉴 | 위 메뉴 항목을 5개로 자른다 | `bakerydemo/base/templatetags/navigation_tags.py` | FAIL(잡았다) |
| K02 | 메뉴(좁은 화면) | ☰ 단추가 엉뚱한 영역(`#main-nav`)을 가리킨다 | `bakerydemo/templates/includes/header.html` | FAIL(잡았다) |
| K03 | 블로그 | 글 목록을 오래된 순으로 | `bakerydemo/blog/models.py` | FAIL(잡았다) |
| K04 | 블로그 태그 | 태그로 거르지 않는다 | `bakerydemo/blog/models.py` | FAIL(잡았다) |
| K05 | 빵 | 목록의 원산지 자리에 종류를 보인다 | `bakerydemo/templates/breads/breads_index_page.html` | FAIL(잡았다) |
| K06 | 매장 | 요일 코드를 MONDAY처럼 긴 이름으로 | `bakerydemo/locations/models.py` | FAIL(잡았다) |
| K07 | 검색 | 검색 결과에서 빵을 뺀다 | `bakerydemo/search/views.py` | FAIL(잡았다) |
| K08 | 문의 | 감사 문구를 지운다 | `bakerydemo/templates/base/form_page_landing.html` | FAIL(잡았다) |
| K09 | 외부 연동 API | API 기준 URL을 바꾼다 | `bakerydemo/settings/base.py` | FAIL(잡았다) |
| K10 | 데이터 | 설치 때 생긴 기본 페이지를 지우지 않는다 | `bakerydemo/base/management/commands/load_initial_data.py` | FAIL(잡았다) |
| K11 | 홈 | 추천 칸 1의 항목을 3개로 | `bakerydemo/templates/base/home_page.html` | FAIL(잡았다) |
| K12 | 길잡이 | 길잡이에서 한 단계를 뺀다 | `bakerydemo/base/templatetags/navigation_tags.py` | FAIL(잡았다) |
| K13 | 없는 태그 | 안내 문구를 바꾼다 | `bakerydemo/blog/models.py` | FAIL(잡았다) |
| K14 | 블로그 글 | 글 화면의 발행일을 지운다 | `bakerydemo/templates/blog/blog_page.html` | FAIL(잡았다) |
| K15 | 빵 상세 | 종류 자리에 원산지를 보인다 | `bakerydemo/templates/breads/bread_page.html` | FAIL(잡았다) |
| K16 | 매장 목록 | 이름 역순으로 | `bakerydemo/locations/models.py` | FAIL(잡았다) |
| K17 | 검색(빈 · 없는 말) | 「No results found」를 바꾼다 | `bakerydemo/templates/search/search_results.html` | FAIL(잡았다) |
| K18 | 검색어 기록 | 조회 수를 세지 않는다 | `bakerydemo/search/views.py` | FAIL(잡았다) |
| K19 | 문의(저장) | 문의를 저장하지 않는다 | `bakerydemo/base/models.py` | FAIL(잡았다) |
| K20 | 갤러리 | 5장으로 자른다 | `bakerydemo/base/templatetags/gallery_tags.py` | FAIL(잡았다) |
| K21 | 소개 | 본문을 지운다 | `bakerydemo/templates/base/standard_page.html` | FAIL(잡았다) |
| K22 | 바닥글 | 바닥글 문구를 비운다 | `bakerydemo/base/templatetags/navigation_tags.py` | FAIL(잡았다) |
| K23 | API 상세 | meta에서 show_in_menus를 뺀다 | `bakerydemo/api.py` | FAIL(잡았다) |
| K24 | 사이트맵 | 블로그 글을 뺀다 | `bakerydemo/blog/models.py` | FAIL(잡았다) |
| K25 | 없는 주소 | 404 제목을 바꾼다 | `bakerydemo/templates/404.html` | FAIL(잡았다) |

- 25개 중 25개 FAIL. 끝난 뒤 `git status --short -- bakerydemo` → 빈 출력(앱 파일 그대로).
- K23은 처음에 `detail_only_fields = []`를 넣었더니 PASS였다. 이 변경은 상세 응답을 바꾸지 않는(목록에 parent를 더하는) 같은 동작 뮤턴트라 테스트의 빈틈이 아니었다 — 상세 응답을 실제로 바꾸는 버그로 다시 넣어 FAIL을 확인했다.
- 잡지 못하는 것(알고 둔다): K02는 ☰ 단추와 메뉴 영역의 연결 · 스크립트 파일이 있는지만 본다. 누르면 실제로 펼쳐지는지는 브라우저에서 본다(완료 기준 「화면이 원본과 같다」).
