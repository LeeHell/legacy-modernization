# 차이 분석 — 2022 원본(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22) → 목표(Wagtail 8.1 · Django 6 · Python 3.12)

조사일 2026-12-08. 아무것도 고치거나 설치하지 않고 읽기 · 조회만 했다.
근거: 저장소 파일:줄, 설치된 판(`py -3.12 ..\setup\kituv.py pip show -p .venv …`), PyPI 메타데이터(`https://pypi.org/pypi/<이름>/<판>/json`), Wagtail 공식 문서(「Upgrading Wagtail」 지원 표, 3.0 ~ 8.1 릴리스 노트의 Upgrade considerations), OSV 취약점 DB(`api.osv.dev/v1/querybatch`).
직접 확인하지 못한 것은 「추측」이라고 적었다. 「막음」 = 목표 판에서 설치 · 기동 · 마이그레이션이 안 된다. 「깨질 위험」 = 돌기는 하지만 유저가 보는 결과가 달라질 수 있다.

## 목표 판의 결정

| 항목 | 값 | 근거 |
|---|---|---|
| Wagtail | 8.1.x(현재 8.1.1) | PyPI `wagtail` 최신 8.1.1, requires_python `>=3.11`, `Django>=5.2` |
| Django | 6.1.x | 지원 표 「8.1 — Django 5.2, 6.0, 6.1」 · 8.0 노트 「Django 6.1 support」 · Django 6.1 requires_python `>=3.12` |
| Python | 3.12.16(키트 `..\.tools\python\cpython-3.12.16-*`) | 지원 표 「8.1 — Python 3.11 ~ 3.15」 |
| 거칠 판 | 한 번에(2.16 → 8.1). 막히면 2.16 → 4.1 LTS → 5.2 LTS → 6.3 LTS → 7.0 LTS → 7.4 LTS → 8.1 | 지원 표의 LTS 줄 · 「Upgrading Wagtail」 「한 판씩 올리기를 권한다」 |

## 차이 표

| 구분 | 항목 | 막음 / 깨질 위험 | 근거 | 위험이 닿는 기능(notes/keep.md) |
|---|---|---|---|---|
| 패키지 | Python 3.10 → 3.12 | 막음: Wagtail 8.1은 3.11+, Django 6.1은 3.12+ | 8.1 노트 「Removed support for Python 3.10」 · PyPI requires_python | 전부 |
| 패키지 | `wagtail>=2.16,<2.17` | 막음: 범위가 8.1을 막는다 | `requirements/base.txt:3` | 전부 |
| 패키지 | `Django>=4.0,<4.1` | 막음: Wagtail 8.1은 `Django>=5.2` 요구 | `requirements/base.txt:1` · PyPI wagtail 8.1.1 | 전부 |
| 패키지 | Wagtail 2.16.3의 묶인 범위 — `Django<4.1` · `Pillow<10` · `django-taggit<3` · `django-modelcluster<6` · `djangorestframework<4` · `draftjs-exporter<3` · `beautifulsoup4<4.10` · `Willow<1.5` · `django-filter<22` | 막음: 하나만 올리면 Wagtail 2.16이 깨진다. Wagtail 8.1은 반대로 `django-taggit>=5,<7` · `django-modelcluster>=6.5` · `djangorestframework>=3.18` · `django-treebeard>=4.8` · `draftjs_exporter>=7.3` · `beautifulsoup4>=4.13.3` 요구 → 같이 올려야 한다 | PyPI wagtail 2.16.3 / 8.1.1 requires_dist · 설치본 `setup/lock-2022.txt` | 전부 |
| 패키지 | `wagtailfontawesome>=1.1.3,<1.2`(설치 1.1.4, 최신 1.2.1) | 막음: 최신 1.2.1도 `from wagtail.core import hooks`(Wagtail 5.0에서 삭제) · `from pkg_resources import parse_version`(setuptools 82부터 없음). 2022 원본이 setuptools 81에 묶인 까닭 | `requirements/base.txt:4` · `settings/base.py:65` · 1.2.1 wheel의 `wagtailfontawesome/wagtail_hooks.py:2,12` · `lock-2022.txt:2` · 원본 실행 경고 「pkg_resources is deprecated」 | 바닥글 아이콘 · 길잡이 Home 아이콘 |
| 패키지 | `django-debug-toolbar>=3.2,<4`(설치 3.8.1) | 막음: 3.x는 Django 6을 지원하지 않는다. 최신 9.0은 Django 5.2 · 6.0 · 6.1 | `requirements/base.txt:5` · PyPI 분류자 | (화면 밖 — 개발 도구) |
| 패키지 | `django-dotenv==1.4.1` | 막지 않음(순수 Python, 의존 없음 — 1.4.2 있음) | `requirements/base.txt:2` · PyPI | 없음 |
| 패키지 | `requirements/production.txt` — `elasticsearch==5.5.3` · `psycopg2<3` · `whitenoise<5.1` · `boto3==1.9.189` 등 | 실습 범위 밖(이 PC에 설치하지 않음). Wagtail 6.0에서 ES 5 · 6 백엔드 삭제 — 배포 때 막음(추측: 배포 환경 미확인) | `requirements/production.txt:2` · 6.0 노트 「Support for Elasticsearch 5 and 6 dropped」 | (배포 검색) |
| 패키지 | 알려진 취약점 160건(OSV 레코드 수, 별칭 포함) — pillow 87 · wagtail 38 · django 20 · djangorestframework 9 · setuptools 3 · soupsieve 3 | 올릴 이유(막지는 않음) | OSV querybatch(`setup/lock-2022.txt`의 38개) | 전부 |
| 패키지 | 교안의 「Pillow 9.5에는 Python 3.12용 설치 파일이 없다」 | 이 PC(Windows)에서는 사실이 아님: `Pillow-9.5.0-cp312-cp312-win_amd64.whl`이 있다. 다만 Wagtail 8.1로 가면 Pillow 묶음(`<10`)이 풀리므로 최신 Pillow를 쓴다 | PyPI pillow 9.5.0 파일 목록 | 그림 |
| 코드 | `wagtail.core.*` import(3.0에서 이름 바뀜, 5.0에서 삭제) | 막음: ImportError | `base/blocks.py:3` · `base/models.py:16-17` · `blog/models.py:14-15` · `breads/models.py:10-11` · `locations/models.py:9,11` · `search/views.py:5` · `base/templatetags/navigation_tags.py:3` · `base/management/commands/load_initial_data.py:8` · `urls.py:9` · `settings/base.py:60` | 전부 |
| 코드 | 마이그레이션 안의 `wagtail.core.blocks` · `wagtail.core.fields` import | 막음: 마이그레이션을 읽을 때 ImportError | `base/migrations/0001,0002` · `blog/migrations/0001,0003` · `breads/migrations/0001,0003` · `locations/migrations/0001,0003`(예: `locations/migrations/0003_auto_20170329_0055.py:6-7`) | 전부(DB) |
| 코드 | `wagtail.admin.edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`(5.0에서 삭제 → `wagtail.admin.panels.FieldPanel`) | 막음: ImportError | `base/models.py:8-19` · `blog/models.py:13,16,18,38` · `breads/models.py:7-8,14` · `locations/models.py:10,13` | 전부 |
| 코드 | `StreamField(...)`에 `use_json_field` 없음 · DB는 TEXT | 막음: 5.0부터 StreamField는 JSONField. 새 마이그레이션(AlterField)이 필요 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` · 5.0 노트 「StreamField definitions must include use_json_field=True」 · 6.0 노트 「no longer requires」 | 홈 · 블로그 글 · 소개 · 빵 상세 · 매장 상세 · 문의 본문 |
| 코드 | `wagtail.contrib.modeladmin`(6.0에서 삭제) | 막음: 앱을 찾지 못한다 | `settings/base.py:57` · `base/wagtail_hooks.py:1-2,71-72` · 6.0 노트 | (관리 화면만 — 범위 밖이지만 기동을 막는다) |
| 코드 | `from wagtail.search.models import Query` · `Query.get(...).add_hit()`(5.0에서 `wagtail.contrib.search_promotions`로 옮김, 6.0에서 옛 경로 삭제) | 막음: ImportError — 검색 화면 전체 | `search/views.py:6,38,41` · 5.0 노트 「wagtailsearch.Query has moved」 | 검색 · 검색어 기록 |
| 코드 | `WAGTAILSEARCH_BACKENDS['default']['INDEX']` | 깨질 위험: 8.0에서 `INDEX`는 `INDEX_PREFIX`로 바뀜(Elasticsearch 옵션 — database 백엔드는 쓰지 않음, 추측) | `settings/base.py:182` · 8.0 노트 | 검색 |
| 코드 | `BASE_URL`(3.0에서 `WAGTAILADMIN_BASE_URL`로 이름 바뀜, 5.0에서 무시) | 깨질 위험: 알림 메일의 주소(유저 화면 밖) | `settings/dev.py:8` · `settings/production.py:34` · 3.0 · 5.0 노트 | 없음(관리 알림) |
| 코드 | `USE_L10N = True`(Django 5.0에서 설정 삭제, 늘 켜짐) | 깨질 위험: 날짜 · 시각 표기가 로캘 형식으로 — en-us이면 같다(추측, 테스트로 확인) | `settings/base.py:152` · Django 5.0 노트 | 블로그 날짜 · 매장 영업시간 |
| 코드 | `debug_toolbar` 앱 · 미들웨어 · URL | 깨질 위험: 새 판은 테스트 중 툴바를 끄거나 경고(추측) | `settings/base.py:66,78` · `urls.py:5,24` | (화면 밖) |
| 코드 | 블록 아이콘 `fa-paragraph` · `fa-s15` · `fa-quote-left`, 관리 메뉴 아이콘 `fa-suitcase` · `fa-users` · `fa-cutlery` | 깨질 위험(관리 화면만): fontawesome을 빼면 아이콘이 비어 보인다 | `base/blocks.py:47,59,66` · `base/wagtail_hooks.py:43,51,64` | (관리 화면 — 범위 밖) |
| 코드 | API `wagtail.api.v2`(8.1에서 그대로, 8.2부터 지원 중단 경고, 9.0에서 삭제 예정) | 막지 않음. 응답 항목이 판마다 달라질 위험(추측 — 테스트로 확인) | `api.py:1-16` · 8.1 노트 「Upcoming deprecation of the v2 API」 | API 목록 · API 상세 |
| 코드 | `wagtail.contrib.sitemaps` — 8.1에서 모든 로캘의 페이지를 넣음 | 깨질 위험: 이 사이트는 로캘 en 하나라 같다(추측) | `urls.py:8,22` · 8.1 노트 「Sitemaps include pages from all locales」 | 사이트맵 |
| 템플릿 | `{% load wagtailfontawesome %}{% fontawesome_css %}` | 막음: 앱을 빼면 TemplateSyntaxError — 모든 화면 500 | `templates/includes/head.html:30-31` | 전부 |
| 템플릿 | `fa fa-*` 글꼴 아이콘 | 깨질 위험: CSS가 없으면 아이콘이 안 보인다(글자 · 링크는 같다) | `templates/includes/footer.html:10-27` · `templates/tags/breadcrumbs.html:11` | 바닥글 · 길잡이 |
| 템플릿 | `{{ image.alt }}` — 새 판은 그림의 대체 텍스트 처리가 바뀜(6.3 · 6.4 alt text) | 깨질 위험: img의 alt 값(추측) | `templates/blog/blog_index_page.html:31` · `breads/breads_index_page.html:21` · `locations/locations_index_page.html:22` · 6.3 · 6.4 노트 | 블로그 목록 · 빵 목록 · 매장 목록 |
| 템플릿 | 폼 필드 `{{ field }}` · `{{ field.label_tag }}` — Django 5.0 폼 렌더링 변화 | 깨질 위험: 필드의 HTML 속성(보이는 글자는 같다, 추측) | `templates/base/form_page.html:37-46` | 문의 |
| 프런트 | jQuery 1.12.4 · bootstrap.js 3.3.7(지원 끝) | 막지 않음. ☰ 메뉴 접기(`data-toggle="collapse"`)가 여기에 기댄다 | `templates/base.html:42-43` · `templates/includes/header.html:6` | 메뉴(좁은 화면) |
| 프런트 | IE8용 html5shiv · respond.js | 막지 않음(조건부 주석 — 현행 브라우저는 읽지 않음) | `templates/includes/head.html:44-48` | 없음 |
| 데이터 | StreamField TEXT → JSON 변환(AlterField) | 깨질 위험: 본문 데이터 변환 | 위 「StreamField」 줄 · 3.0 노트 「use_json_field」 | 본문이 있는 모든 화면 |
| 데이터 | `wagtailsearch.Query` · `QueryDailyHits` → `wagtailsearchpromotions`로 옮김 | **지워지는 데이터**: Query는 마이그레이션이 옮기지만, 일별 조회 수(QueryDailyHits)는 따로 `copy_daily_hits_from_wagtailsearch` 명령으로 옮겨야 한다. 한 번에 8.1로 가면 그 명령이 없을 수 있다(추측) → 올리기 전에 빼 두었다가 다시 넣는다 | 5.0 노트 「Migration command」 · 작업본 DB에 Query 행 있음(예제 데이터 3 + 실습 중 검색) | 검색어 기록 |
| 데이터 | `wagtailcore.PageRevision` → `Revision`(4.0) | 깨질 위험 낮음: 마이그레이션이 옮긴다. 예제 데이터에는 리비전이 없다(fixture 확인) | 4.0 노트 · fixture에 `wagtailcore.pagerevision` 0건 | 없음 |
| 데이터 | 예제 데이터 fixture `bakerydemo.json` — 페이지 31개에 `locale` 없음, `wagtailsearch.query` · `querydailyhits` 6행 | 막음: 7.3부터 fixture는 `locale_id`를 명시해야 하고, `wagtailsearch.query` 모델은 없다 → `load_initial_data`(새 설치 · 테스트 DB)가 실패 | `base/fixtures/bakerydemo.json` · `base/management/commands/load_initial_data.py:41` · 7.3 노트 「Loading of fixtures containing models referencing Locale」 | 데이터 · 테스트 DB |
| 데이터 | 검색 색인(database 백엔드) | 깨질 위험: 마이그레이션 뒤 색인을 다시 만들어야 검색 결과가 같다 | `settings/base.py:178-184` · `load_initial_data.py:42`(update_index) | 검색 |

## 체크리스트의 기능별 위험(notes/keep.md)

| 기능 | 위험 | 왜 |
|---|---|---|
| 메뉴 · 메뉴(좁은 화면) | 중 | `top_menu` 태그(`navigation_tags.py`)의 `wagtail.core` import, ☰가 jQuery · bootstrap.js에 기댐 |
| 홈 · 길잡이 · 갤러리 · 소개 | 중 | StreamField JSON 변환, `wagtail.core` import |
| 블로그 · 블로그 태그 · 없는 태그 · 블로그 글 | 중 | RoutablePageMixin 경로, taggit 2 → 6, 날짜 형식(USE_L10N) |
| 빵 · 빵 상세 | 중 | modelcluster 5 → 6(ParentalManyToMany), StreamField |
| 매장 목록 · 매장 | 중 | 영업시간 시각 형식, `is_open`(⚠ 원본 버그 유지) |
| 검색 · 빈 검색 · 검색어 기록 | 높음 | `Query` 이동(ImportError), 색인 다시 만들기, 일별 조회 수 이전 |
| 문의 · 문의 저장 | 중 | AbstractEmailForm, Django 5 폼 렌더링 |
| 바닥글 | 중 | fontawesome 제거, 아이콘 대체 |
| API 목록 · API 상세 · 사이트맵 | 중 | v2 API 직렬화 · 사이트맵 로캘(8.1) |
| 데이터 | 높음 | fixture 형식(locale_id), Query 이전, StreamField 변환 |
| 없는 주소 | 낮음 | 404 템플릿은 그대로 |
