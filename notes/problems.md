# 풀 문제 — notes/gap.md 에서 고른 줄

고른 기준: 올리기를 막는 줄, 또는 notes/keep.md 의 기능을 깨뜨릴 수 있는 줄. 문제마다 넷(문제 · 근거 · 완료 상태 · 확인 방법).
「얽힘」 = 따로 풀 수 없고 같이 풀어야 하는 문제.

## P1. 판 묶음 — Python · Django · Wagtail과 그 의존성

- 문제: Python 3.10 · Django 4.0 · Wagtail 2.16과 Wagtail 2.16이 묶은 범위(Pillow<10 · taggit<3 · modelcluster<6 · DRF · draftjs-exporter · bs4 …) 때문에 하나만 올릴 수 없다.
- 근거: gap.md 「패키지」 첫 네 줄 · `requirements/base.txt:1-3` · PyPI requires_dist(wagtail 2.16.3 / 8.1.1)
- 완료 상태: 새 가상환경 `.venv312`이 Python 3.12.16이고 `wagtail 8.1.x` · `Django 6.1.x`, `pip check`에 충돌 없음, `requirements/base.txt`가 그 범위를 적는다
- 확인 방법: `.\.venv312\Scripts\python.exe --version` · `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `py -3.12 ..\setup\kituv.py pip check -p .venv312`
- 얽힘: P2 ~ P6 모두(판을 올리면 동시에 깨진다)

## P2. 없어진 모듈 경로와 패널 — `wagtail.core` · `edit_handlers` · `*ChooserPanel` · `StreamFieldPanel`

- 문제: 앱 코드와 **옛 마이그레이션 파일**이 Wagtail 5.0에서 지워진 경로를 import 한다 → 기동도 마이그레이션도 안 된다.
- 근거: gap.md 「코드」 1 ~ 3줄 — `base/models.py:8-19` · `urls.py:9` · `search/views.py:5` · `*/migrations/0001_initial.py`
- 완료 상태: `manage.py check`가 오류 없이 통과, `grep -r "wagtail.core\|edit_handlers\|ChooserPanel\|StreamFieldPanel" bakerydemo` 결과 0줄
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py check` · 위 grep
- 얽힘: P1

## P3. StreamField JSON 변환과 새 마이그레이션

- 문제: StreamField가 JSONField가 되면서 모델과 마이그레이션이 어긋난다. 변환 중 본문이 깨질 수 있다.
- 근거: gap.md 「StreamField」 · 「데이터: StreamField TEXT → JSON」 · `base/models.py:124,174,306,350` 등
- 완료 상태: `makemigrations --check --dry-run`이 「No changes detected」, 본문 화면(홈 · 블로그 글 · 소개 · 빵 · 매장)의 글이 원본과 같다
- 확인 방법: `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` · 기능 중심 테스트(홈 · 블로그 글 · 소개 · 빵 상세 · 매장)
- 얽힘: P2(마이그레이션 import가 먼저 풀려야 만들 수 있다)

## P4. 검색어 기록 `Query` 이동과 일별 조회 수 이전

- 문제: `wagtail.search.models.Query`가 없어져 검색 화면이 500이 된다. 실제 DB의 일별 조회 수(QueryDailyHits)는 마이그레이션만으로는 옮겨지지 않을 수 있다(지워지는 데이터).
- 근거: gap.md 「Query」 · 「데이터: wagtailsearch.Query」 · `search/views.py:6,38,41` · 5.0 노트 「Migration command」
- 완료 상태: `/search/?q=bread` 결과가 원본과 같고, 검색하면 조회 수가 1 는다. 실제 DB의 Query 수와 일별 조회 수 합이 올리기 전과 같다
- 확인 방법: 기능 중심 테스트(검색 · 검색어 기록) · 올리기 전후 `Query` · `QueryDailyHits` 수와 hits 합을 표로 견준다
- 얽힘: P1 · P6(INSTALLED_APPS)

## P5. 예제 데이터 fixture 형식

- 문제: `bakerydemo.json`에 페이지 `locale`이 없고 `wagtailsearch.query` 행이 있어 8.1에서 `load_initial_data`가 실패한다 → 새 설치와 테스트 DB에 예제 데이터를 넣지 못한다.
- 근거: gap.md 「데이터: 예제 데이터 fixture」 · 7.3 노트 · `load_initial_data.py:41`
- 완료 상태: `.venv312`에서 빈 DB에 `migrate` → `load_initial_data`가 끝나고 페이지 31 · 이미지 37
- 확인 방법: 기능 중심 테스트의 데이터 테스트(테스트 DB를 `load_initial_data`로 채운다)
- 얽힘: P4(`wagtailsearch.query` → `wagtailsearchpromotions.query`)

## P6. 지워진 앱 · 패키지 — modeladmin · wagtailfontawesome · debug-toolbar

- 문제: `wagtail.contrib.modeladmin`(6.0 삭제)과 `wagtailfontawesome`(wagtail.core · pkg_resources)이 기동을 막고, `{% fontawesome_css %}`가 모든 화면을 500으로 만든다. debug-toolbar 3.x는 Django 6을 지원하지 않는다.
- 근거: gap.md — `settings/base.py:57,65,66` · `base/wagtail_hooks.py:1-2` · `templates/includes/head.html:30-31` · `requirements/base.txt:4-5`
- 완료 상태: 세 줄 모두 목표 판에서 기동 · 렌더링 오류가 없다. 바닥글 · 길잡이 아이콘이 원본처럼 보인다(관리 화면의 같은 메뉴는 snippets ViewSet로 남긴다)
- 확인 방법: `manage.py check` · 모든 화면 200(기능 중심 테스트) · 브라우저로 바닥글 아이콘을 본다
- 얽힘: P1 · P2

## P7. 지원 끝난 프런트 JS — jQuery 1.12.4 · bootstrap.js 3.3.7

- 문제: 고친 판이 더 나오지 않는 JS에 ☰ 메뉴 접기가 기댄다. 올리기를 막지는 않지만 「지원 끝난 프런트」 문제(교안 1부)이고 메뉴(좁은 화면) 기능이 걸려 있다.
- 근거: gap.md 「프런트」 · `templates/base.html:42-43` · `templates/includes/header.html:6`
- 완료 상태: jQuery · bootstrap.js · html5shiv · respond.js를 쓰지 않고도 좁은 창에서 ☰를 누르면 메뉴가 열리고 다시 누르면 닫힌다
- 확인 방법: 기능 중심 테스트(메뉴(좁은 화면) — ☰가 메뉴 영역을 가리키고 그 스크립트가 200) · 브라우저 창을 좁혀 ☰를 눌러 본다
- 얽힘: 없음(판 올리기와 따로 풀 수 있다 — 같은 커밋에 넣을지는 내가 정한다)

## P8. 응답 · 표기가 바뀔 위험 — API v2 · 사이트맵 · 날짜 형식 · 폼 · 그림 alt

- 문제: 막지는 않지만 새 판의 기본값이 바뀌어 유저가 보는 글자나 API 값이 달라질 수 있다.
- 근거: gap.md — `api.py` · 8.1 노트(사이트맵 · v2 API) · `settings/base.py:152`(USE_L10N) · `form_page.html:37-46` · `{{ image.alt }}`
- 완료 상태: API 목록 · 상세 · 사이트맵 · 블로그 날짜 · 영업시간 · 문의 폼 테스트가 원본 기대값 그대로 통과. 달라지면 원본을 재현할지 기대값을 바꿀지 내가 정해 notes/decisions.md에 적는다
- 확인 방법: 기능 중심 테스트(API 목록 · API 상세 · 사이트맵 · 블로그 · 매장 · 문의)

## 올리지 않은 줄

| gap.md의 줄 | 이유 |
|---|---|
| `django-dotenv` | 막지도 깨지도 않는다(순수 Python, 1.4.1 그대로 설치됨 — 판 올리기 범위에 넣지 않는다) |
| `requirements/production.txt`(Elasticsearch 5 등) | 이 실습의 완료 조건(로컬 · database 검색)에 없다. 배포 때 따로 올린다 — 후속 과제 |
| 알려진 취약점 160건 | 문제 자체가 아니라 P1을 하는 까닭이다(P1이 풀리면 함께 줄어든다) |
| 교안의 「Pillow 9.5 cp312 없음」 | 이 PC에서는 사실이 아니어서 막지 않는다. P1에서 Pillow를 최신으로 올리므로 따로 풀 것이 없다 |
| `BASE_URL` | 관리 알림 메일 주소 — 유저 화면 밖. 다만 이름만 `WAGTAILADMIN_BASE_URL`로 바꾸는 것은 P2와 함께 해도 된다(내 판단) |
| `INDEX` → `INDEX_PREFIX` | database 백엔드는 쓰지 않는 옵션(추측) — 검색 테스트가 통과하면 그대로 둔다 |
| 관리 화면 블록 · 메뉴 아이콘(`fa-*`) | 관리 화면은 범위 밖. 다만 P6에서 fontawesome을 빼면 Wagtail 기본 아이콘 이름으로 바꾼다 |
| PageRevision → Revision | 예제 데이터에 리비전이 없고 마이그레이션이 옮긴다 |
| html5shiv · respond.js | IE8 조건부 주석 — 현행 브라우저는 읽지 않는다. P7과 같이 지운다 |
