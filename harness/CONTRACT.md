# 검증 기준 — bakerydemo 2022 → Wagtail 8.1 · Django 6 · Python 3.12

판을 올리기 전에 쓴 한 장이다. 올리기가 끝났다고 말하려면 아래 「완료 기준」이 모두 참이어야 한다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 완료 기준 · 변경 범위 · 테스트 작성 규칙 | 3부 하네스(올리기 전) | Claude가 쓰고 사람이 승인 |
| 유지할 기능 표의 「테스트」 칸 | 4부 기능 고정 | feature-tests 스킬 |
| 하네스 점검 | 3부 하네스 | Claude가 점검하고 사람이 막을지 정함 |

## 목표

| 항목 | 올리기 전(2022 원본) | 올린 뒤 — 참이 되는 것 |
|---|---|---|
| Python | 3.10.22(`.venv`) | 3.12.16(`.venv312`) |
| Django | 4.0.10 | 6.1.x |
| Wagtail | 2.16.3 | 8.1.x |
| 프런트 JS | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond | 쓰지 않는다(☰ 메뉴는 작은 바닐라 JS) |
| 아이콘 | wagtailfontawesome 글꼴 | 패키지 없이 같은 자리 · 같은 모양(인라인 SVG) |
| 테스트 | 0개 | 기능 중심 테스트 25개(K01 ~ K25) |

## 유지할 기능 — `notes/keep.md` 한 줄 = 테스트 하나

기대값은 2022 원본(`legacy-start` · `.venv`)이 실제로 낸 출력이다(`tests/expected/kNN_*.json`). ⚠ = 원본 버그를 그대로 지킨다.

| 번호 | 지킬 기능(notes/keep.md) | 확인할 결과 | 테스트 |
|---|---|---|---|
| K01 | 메뉴 | 모든 화면의 위 메뉴 이름 · 순서 · 주소, 그 주소가 200 | `test_k01_menu` |
| K02 | 메뉴(좁은 화면) | ☰(Mobile menu) 단추가 메뉴 영역을 가리키고 그 영역에 메뉴 링크가 있다. 화면이 부르는 스크립트가 모두 200 | `test_k02_mobile_menu` |
| K03 | 블로그 | /blog/ 글 제목 순서 · 날짜 · 작성자, 태그 목록 | `test_k03_blog_list` |
| K04 | 블로그 태그 | /blog/tags/yeast/ 보이는 글 · 링크 ⚠ 제목 · 태그 목록 없음 | `test_k04_blog_tag` |
| K05 | 빵 | /breads/ 빵 순서 · 원산지 · 종류 | `test_k05_bread_list` |
| K06 | 매장 | 매장 6곳 × 고정 시각 3개(월 10시 · 화 10시 · 일 10시)의 영업 상태 문구, 영업시간 표 ⚠ 화요일 closed | `test_k06_location_hours` |
| K07 | 검색 | /search/?q=bread 결과 앞말 · 제목 · 주소 · 순서 | `test_k07_search` |
| K08 | 문의 | 보내면 감사 화면 글 | `test_k08_contact_thanks` |
| K09 | 외부 연동 API | /api/v2/pages/ JSON 전체(항목 이름 · 값) | `test_k09_api_pages` |
| K10 | 데이터 | 테스트 DB의 페이지 31 · 이미지 37 · 모델별 수 | `test_k10_data` |
| K11 | 홈 | / 보이는 글 · 링크 | `test_k11_home` |
| K12 | 길잡이 | 하위 화면 5곳의 길잡이 링크 | `test_k12_breadcrumbs` |
| K13 | 없는 태그 | 302 → /blog/, 안내 글 | `test_k13_unknown_tag` |
| K14 | 블로그 글 | /blog/wild-yeast/ 등 글 6개의 보이는 글 · 링크 | `test_k14_blog_page` |
| K15 | 빵 상세 | 빵 11개 화면의 보이는 글 | `test_k15_bread_page` |
| K16 | 매장 목록 | /locations/ 보이는 글 · 링크 | `test_k16_location_list` |
| K17 | 검색(빈 검색 · 없는 말) | 두 경우의 안내 글 | `test_k17_search_empty` |
| K18 | 검색어 기록 | 검색 뒤 그 검색어의 조회 수 +1 | `test_k18_search_hits` |
| K19 | 문의(저장 · 잘못된 입력) | 저장 1건과 그 값, 필수 칸을 비우면 저장 0건 · 폼 다시 | `test_k19_contact_saved` |
| K20 | 갤러리 | /gallery/ 그림 제목 순서 | `test_k20_gallery` |
| K21 | 소개 | /about/ 보이는 글 · 링크 | `test_k21_about` |
| K22 | 바닥글 | 바닥글의 링크 · 글 | `test_k22_footer` |
| K23 | API 상세 | /api/v2/pages/<id>/ JSON(블로그 글 · 빵 · 매장 · 홈) | `test_k23_api_detail` |
| K24 | 사이트맵 | /sitemap.xml의 주소 · lastmod | `test_k24_sitemap` |
| K25 | 없는 주소 | 404와 보이는 글 | `test_k25_not_found` |

## 완료 기준 — 내가 돌릴 명령과 기대 결과

| 완료 조건 | 명령(PowerShell, `bakerydemo`에서) | 기대 결과 |
|---|---|---|
| 목표 판 | `.\.venv312\Scripts\python.exe --version` · `.\.venv312\Scripts\python.exe -m pip show wagtail django` | Python 3.12.16 · Wagtail 8.1.x · Django 6.1.x |
| 의존성 충돌 없음 | `py -3.12 ..\setup\kituv.py pip check -p .venv312` | 충돌 없음 |
| 기동 | `.\.venv312\Scripts\python.exe manage.py check` · `… makemigrations --check --dry-run` | 오류 0 · No changes detected |
| 유저 기능 그대로 | `.\.venv312\Scripts\python.exe manage.py test tests` | `Ran 25 tests` · `OK`(건너뜀 0, 기준점보다 줄지 않음) |
| 원본도 같은 테스트를 통과 | `.\.venv\Scripts\python.exe manage.py test tests`(기준점 커밋에서) | `Ran 25 tests` · `OK` |
| 테스트 · 기대값 그대로 | `git diff --stat tests-fixed -- tests/` | 빈 출력 |
| 화면이 원본과 같다 | 새 서버 `runserver 8041`과 원본 서버 `runserver 8040`을 차례로 켜고 1부의 화면을 본다. 좁은 창에서 ☰ | 같다(아이콘 · ☰ 포함) |
| 실제 DB 데이터 그대로 | 올리기 전후 페이지 · 이미지 수, 검색어 · 일별 조회 수, 문의 수 | 같다(페이지 31 · 이미지 37 …) |
| 원본 가상환경 그대로 | `py -3.12 ..\setup\check_setup.py` 의 「원본 앱 … 패키지 38개 = lock-2022.txt」 | 통과 |
| 커밋 | `git log --oneline` · `git status` · `git tag` | `legacy-start` · `harness-v1` · `tests-fixed` 태그와 올린 커밋이 있고 바뀐 파일 없음 |

## 변경 범위

| 고쳐도 된다 | 고치면 안 된다 |
|---|---|
| `requirements/base.txt` · `requirements.txt`(목표 범위) | `tests/` 전부 — 기준점 `tests-fixed` 뒤로 |
| `bakerydemo/**/*.py`(앱 코드 · 설정 · URL · 마이그레이션 import) | `tests/expected/` — 언제나(원본 출력) |
| `bakerydemo/*/migrations/` 새 마이그레이션 | `.venv/` · 태그 `legacy-start` |
| `bakerydemo/templates/**` · `bakerydemo/static/**`(JS · 아이콘 · CSS) | `..\setup\` · `..\.tools\` · `..\optional-skills\` |
| `bakerydemo/base/fixtures/bakerydemo.json`(새 판의 형식으로만 — 내용은 같게) | `bakerydemo/media/`(셋업이 만든 것, git이 무시) |
| `notes/` · `readme.md`의 설치 안내 | 다른 실습 폴더(`..\..\module\`) |

## 테스트 작성 규칙

- 확인은 유저가 보는 글(공백을 줄인 글) · 순서 · 링크 주소 · 상태 코드 · API JSON · 저장된 수로 한다. 클래스 이름 · 태그 구조 · 그림 파일 이름 · CSRF 토큰은 확인하지 않는다.
- 테스트 DB는 앱의 `load_initial_data`(원본 서버와 같은 예제 데이터)로 채우고, 미디어는 임시 폴더에 둔다(`bakerydemo/media/`를 바꾸지 않는다).
- 시각에 따라 바뀌는 값(매장 영업 상태)은 시각을 고정한다.
- 기대값은 `.venv`(Wagtail 2.16)에서만 기록 모드로 쓴다. 기록 모드는 Wagtail 2.16이 아니면 멈춘다.

## 하네스 점검 — 막지 못하는 구멍(3부에서 점검, 고치지 않음)

| 구멍 | 근거 | 막을 규칙 · 확인 |
|---|---|---|
| 기대값 파일을 셸 명령으로 쓸 수 있다(`Set-Content` · `python -c "open(...).write"` · `cp`). 권한 파일의 `Edit/Write(tests/expected/**)` 거절은 편집 도구만 막는다 | `.claude/settings.json` deny는 Edit · Write와 명령 앞부분(접두어) 패턴만 본다 | 기준점 태그 `tests-fixed`와 `git diff --stat tests-fixed -- tests/`(완료 기준) · 기록 모드는 Wagtail 2.16에서만 돈다 · 기록 모드 환경 변수 이름이 든 명령은 거절 |
| 원본 `.venv`를 바꿀 길: `.venv\Scripts\python.exe -m pip`는 막았지만 `kituv.py pip install --python .venv …` 같은 다른 꼴은 접두어 패턴을 빠져나간다 | deny 패턴 `*-p .venv *` | 완료 기준의 셋업 점검 「패키지 38개 = lock-2022.txt」 · 설치 명령은 모두 ask |
| 실제 DB를 바꿀 길: `.venv312`로 `manage.py` 명령(서버 · 검색 · `update_index` · `migrate`)을 치면 기본 설정이 실제 DB `bakerydemodb`를 쓴다 | `settings/base.py:118-123` | `migrate`는 ask · 실제 DB는 테스트가 다 통과한 뒤 백업(`..\bakerydemodb.before`)하고 올린다 · 되돌리기 `Copy-Item ..\bakerydemodb.before bakerydemodb -Force` |
| 「됐다」를 말로만 할 수 있다 | — | 보고 틀: 테스트 출력의 마지막 줄을 그대로 붙인다 · review-diff 스킬이 명령을 다시 돌린다 |
| 커밋에 셋업 파일이 낄 수 있나 | `.gitignore:15,23,26` · `bakerydemo/media/.gitignore:2` | `.venv*/` · `bakerydemodb` · `settings.local.json` · `bakerydemo/media/*`는 git이 무시(확인: `git check-ignore -v`). DB 백업은 저장소 밖 |
