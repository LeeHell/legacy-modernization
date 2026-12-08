# 판단 기록 — 한 줄에 하나, 까닭과 함께

「정함」= 사람이 이미 정했거나 교안 · CLAUDE.md 규칙이 정한 것. 「물음」= 내가 정해 두었지만 사람이 확인할 것.

| # | 판단 | 까닭 | 상태 |
|---|---|---|---|
| D1 | 검색은 2.16의 버그(다른 모델과 id가 겹치면 결과에 섞임)를 `bakerydemo/search/backends.py`로 재현한다 | CLAUDE.md 「원본 동작(버그 포함)을 재현」 · K07 기대값은 원본 출력. 분석은 `notes/analysis-search.md` | **물음** — 버그를 없애려면 백엔드 파일을 지우고 K07 기대값을 사람이 바꾼다 |
| D2 | 목표는 Django 6.1.x(6.0이 아니라) | 교안 「Django 6」 · Wagtail 8.1이 6.1을 지원 · Python 3.12에서 돈다(`notes/gap.md` 「목표 판의 결정」) | 정함 |
| D3 | 한 번에 2.16 → 8.1(중간 판 없이) | 교안 4부 「한 번에 올리기」 · 실패는 K07 하나였고 원인을 가렸다 | 정함 |
| D4 | 실제 DB의 검색어 5건 · 일별 조회 5건은 Wagtail 5의 복사(6.0부터 no-op인 `wagtailsearchpromotions.0004`)를 SQL로 대신했다: `migrate wagtailsearchpromotions 0003` → 같은 id로 복사 → `migrate` | 한 번에 올리면 `wagtailsearch.0008`이 옛 표를 지워 데이터가 사라진다(P4) | 정함(P4 완료 조건) |
| D5 | 실제 DB에 남은 옛 권한 4개(`add/change/delete/view_pagerevision`, 그룹 · 사용자 참조 0)는 지우지 않았다 | Django 6.1의 post_migrate 「permission rename conflict」(새 `*_revision`이 이미 있음)가 마지막에 RuntimeError를 냈지만 마이그레이션은 모두 적용됐고 두 번째 `migrate`는 깨끗하다. 지우면 데이터를 바꾸는 것 | **물음** — 지울지 |
| D6 | 예제 데이터 fixture는 새 형식으로만 바꿨다(locale 행 + 페이지 31개 `locale` · `wagtailsearch.*` → `wagtailsearchpromotions.*` 6행 · 그룹 페이지 권한 6행 · 폼 제출 `form_data` JSON) | 8.1에서 `load_initial_data`가 실패한다(P5). 값은 그대로 — 테스트의 데이터 항목이 원본 기대값과 같다 | 정함 |
| D7 | modeladmin 메뉴 → snippets `SnippetViewSetGroup`(같은 메뉴 이름 · 순서). People 목록의 `thumb_image` 칸은 뺐다. 메뉴 아이콘은 Wagtail 기본 아이콘(`tag` · `list-ul` · `group`) | modeladmin은 6.0에서 삭제 · `fa-*` 아이콘은 wagtailfontawesome과 함께 사라짐. 관리 화면은 범위 밖(기동만) | 정함(범위 밖) |
| D8 | 아이콘 글꼴(wagtailfontawesome) 대신 Font Awesome 4.7 글리프를 인라인 SVG(바닥글 · 길잡이)와 CSS mask(홈 히어로 버튼 `main.css`)로 그린다 | wagtailfontawesome은 8.1에서 안 돈다(P6). 같은 글리프(SIL OFL 1.1)라 크기 · 자리가 같다 — 스크린숏 차이는 안티에일리어싱뿐 | 정함 |
| D9 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond.js를 지우고 `static/js/navigation.js`(바닐라 JS)로 ☰ 접기(0.35초 높이 전환 포함 — 원본 `main.css`의 `nav { display: none; }` 때문에 전환은 원본처럼 보이지 않고 한 번에 열린다)와 하위 메뉴 열기만 재현 | P7. 마크업 · CSS 클래스는 그대로(bootstrap.min.css 3.3.7은 남김) | 정함 · ☰ 실제 클릭(Claude)과 사람 확인 6항목이 원본과 같음(`notes/report.md` 4절) |
| D10 | Django 6.1의 `EMAIL_BACKEND` 지원 중단 경고(`RemovedInDjango2028Warning`)는 남겼다 | 2028년까지 동작한다. `-Wa` 테스트에서 이것 하나만 나옴(나머지는 Wagtail 내부 ResourceWarning) | **물음** — `MAILERS`로 지금 옮길지 |
| D11 | `requirements/production.txt`(Elasticsearch 5 등)는 그대로 | 이 실습의 완료 조건(로컬 · database 검색) 밖 — 배포 때 후속 과제(`notes/problems.md`) | 정함 |
| D12 | `requirements/base.txt`는 범위(`>=8.1,<8.2` 등)만 적었고 잠금 파일은 `notes/lock-py312.txt`(pip freeze 41개)에 남겼다 | `requirements/` 파일을 새로 만드는 일은 사람이 정한다 | **물음** — `requirements/`로 옮길지 |
| D13 | `.claude/settings.local.json`(자동 허용 규칙)은 만들지 않았다 | 자동 모드 분류기가 「감독 약화」로 거절했다. 우회하지 않았다 | 정함 |
| D14 | 커밋 · 태그(`harness-v1` · `tests-fixed` · 올린 커밋)와 GitHub push는 사람이 요청해서 Claude가 했다 | CLAUDE.md 「커밋 · 태그는 사람이 한다」 — 사람이 직접 맡겼다(2026-12-08). 차례: 하네스 → 기능 고정 → 올리기 | 정함 |
| D15 | 화면 확인으로 8041 서버를 실제 DB에 켜서 렌디션(줄인 그림) 5개가 실제 DB · `bakerydemo/media/images`에 새로 생겼다(56 → 61) | 화면을 처음 볼 때 Wagtail이 만드는 캐시 — 서버를 켜고 보면 늘 생긴다. 페이지 · 이미지 · 검색어 · 문의 수는 그대로 | 정함(알림) |
