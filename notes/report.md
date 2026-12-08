# 전후 비교 보고 — bakerydemo 2022(Wagtail 2.16) → Wagtail 8.1 · Django 6.1 · Python 3.12

## 1. 결론

유저 기능 25개(K01 ~ K25)가 원본 기대값 그대로 통과하고 실제 DB의 데이터가 같은 채로 목표 판에 올랐다. 커밋 · 태그만 남았다(사람이 한다, 5절).

## 2. 판 · 의존성

| 항목 | 전(`.venv`, legacy-start) | 후(`.venv312`) | 근거 |
|---|---|---|---|
| Python | 3.10.22 | 3.12.16 | `.\.venv312\Scripts\python.exe --version` |
| Wagtail | 2.16.3 | 8.1.1 | `pip show wagtail` |
| Django | 4.0.10 | 6.1.4 | `pip show django` |
| Pillow | 9.x | 13.0.0 | `notes/lock-py312.txt` |
| 패키지 수 | 38(`..\setup\lock-2022.txt`) | 41(`notes/lock-py312.txt`) | pip freeze |
| 알려진 취약점(OSV) | **160**(Pillow 87 · Wagtail 38 · Django 20 · DRF 9 · setuptools 3 · soupsieve 3) | **0** | api.osv.dev querybatch, 2026-12-08 |
| 의존성 충돌 | — | 없음 | `pip check` → `No broken requirements found.` |
| 지원 끝난 프런트 JS | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond.js | 없음(`static/js/navigation.js` 114줄) | `git status` D 4개 |

## 3. 완료 기준(`harness/CONTRACT.md`)

| 완료 조건 | 결과 | 근거 |
|---|---|---|
| 목표 판 | 통과 | Python 3.12.16 · Wagtail 8.1.1 · Django 6.1.4 |
| 기동 | 통과 | `manage.py check` → `System check identified no issues (0 silenced).` · `makemigrations --check --dry-run` → `No changes detected` |
| 유저 기능 그대로 | 통과 | `.\.venv312\Scripts\python.exe manage.py test tests` → `Ran 25 tests in 4.035s` · `OK` |
| 경고 | 1건 남김(D10) | `-Wa` → `Ran 25 tests` · `OK`, `RemovedInDjango2028Warning: The EMAIL_BACKEND setting is deprecated` 1건 + Wagtail 내부 `ResourceWarning`(images/models.py:602) |
| 테스트 · 기대값 그대로 | 통과(태그 전) | `sha256sum -c --quiet notes/tests-fixed.sha256` 출력 없음. 태그 뒤 `git diff --stat tests-fixed -- tests/`는 사람이 본다 |
| 원본도 같은 테스트를 통과 | 통과(4부 기능 고정 때) | `.\.venv\Scripts\python.exe manage.py test tests` → `Ran 25 tests` · `OK`, 돌연변이 25/25 잡음(`notes/mutations.md`) |
| 화면이 원본과 같다 | 통과(기계 비교) · ☰ 누르기는 사람 | 아래 4절 |
| 실제 DB 데이터 그대로 | 통과 | 아래 4절 |
| 원본 가상환경 · OS 그대로 | 통과 | `check_setup.py` → `[통과] 원본 앱 Python 3.10.22 · 패키지 38개 = lock-2022.txt` · `[통과] OS 무변경`(아래 주의) |
| 커밋 | **남음** | 5절 명령 |

`check_setup.py`의 [실패] 3줄(`manage.py check` · 원본 앱 서버 · git status 바뀐 파일 44개)은 올리기 전 상태를 보는 점검이라 올린 뒤에는 당연히 나온다 — `bootstrap.py --force`는 올린 작업을 지우므로 돌리지 않는다.

## 4. 문제(P1 ~ P8)와 확인

| 문제 | 한 일 | 확인 |
|---|---|---|
| P1 판 묶음 | `.venv312` 새로 · `requirements/base.txt` 범위 4줄 | 2절 |
| P2 모듈 경로 · 패널 | `wagtail updatemodulepaths`(18파일, 옛 마이그레이션 포함) · `*Panel` → `FieldPanel` | `manage.py check` 통과 · grep 0줄 |
| P3 StreamField | 새 마이그레이션 4개(base 0007 · blog 0004 · breads 0004 · locations 0005) | `No changes detected` · K11 · K14 · K15 · K21 통과 · 실제 DB 본문 해시 같음 |
| P4 Query 이동 | `wagtail.contrib.search_promotions.models.Query` · 실제 DB 복사(D4) | K17 · K18 통과 · 검색어 5 · 일별 조회 5 같음 |
| P5 fixture | 새 형식으로만 변환(D6) | 빈 DB에 `load_initial_data` → 페이지 31 · 이미지 37(테스트 DB) |
| P6 modeladmin · fontawesome · debug-toolbar | snippets ViewSet(D7) · SVG 아이콘(D8) · debug-toolbar 9 | K01 · K12 · K22 통과 · 관리 화면 14곳 200(로그인 · 대시보드 · 페이지 · 편집 · 이미지 · snippets 5 · 폼 · 사용자 · 기록) |
| P7 프런트 JS | `navigation.js`(D9) | K02 통과 · ☰ 누르기는 사람 |
| P8 API · 사이트맵 · 날짜 · 폼 | 바꿀 일 없었음 | K09 · K23(API) · K24(사이트맵) · K03(날짜) · K06(영업시간) · K08 · K19(문의) 통과 |
| (추가) 검색 결과 | 2.16 검색 버그 재현(D1) | K07 통과 · `notes/analysis-search.md` |

### 실제 DB(서버를 끈 채, 백업 `..\bakerydemodb.before` 뒤)

| 항목 | 전 | 후 |
|---|---|---|
| 마이그레이션 | 2.16 | 미적용 0(`showmigrations`) |
| 페이지 · 이미지 | 31 · 37 | 31 · 37(경로 · 제목 · slug · 게시일 · 파일 · 크기 모두 같음) |
| StreamField 본문(7개 표) | 해시 | 같음 |
| 검색어 · 일별 조회 | `wagtailsearch_*` 5 · 5 | `wagtailsearchpromotions_*` 5 · 5(같은 id · 날짜 · hits) |
| 문의 제출 | 2 | 2(값 같음) |
| 렌디션(캐시) | 56 | 61(D15 — 8041 화면 확인 때 생김) |

### 화면 · API(실제 DB 사본, 원본 코드 + `.venv` ↔ 새 코드 + `.venv312`)

- Django 테스트 클라이언트로 유저 화면 30개 + API 3개 + `sitemap.xml` + 검색 7개를 그려 견줌: 글자 · 링크 · 그림 src · API JSON · 사이트맵이 **41/42 같음**. 다른 하나는 DEBUG 404 화면(개발용 — 내부 모듈 이름이 보인다).
- headless Chrome 스크린숏(11개 화면 × 1280px · 420px)을 픽셀로 견줌: 바뀐 픽셀 0 ~ 0.21%. 바뀐 곳은 아이콘 안티에일리어싱(글꼴 → SVG)과 사진 렌디션의 JPEG 재압축(Pillow 9 → 13). 이 비교에서 **홈 히어로 버튼의 화살표 아이콘이 빈 네모로 나오는 것**을 찾아 고쳤다(`main.css` — D8).

## 5. 사람이 할 일

1. 판단: `notes/decisions.md`의 **물음** 4개 — D1(검색 버그 재현을 둘지) · D5(옛 권한 4개) · D10(EMAIL_BACKEND) · D12(잠금 파일 위치).
2. 브라우저: `.\.venv312\Scripts\python.exe manage.py runserver 8041` → 창을 좁혀 ☰를 눌러 열고 닫기, 「Breads」 하위 메뉴, 바닥글 · 길잡이 · 홈 버튼 아이콘.
3. 커밋(PowerShell, `bakerydemo`에서 한 줄씩 — 차례가 중요하다: 기준점 `tests-fixed`는 원본 코드 + 테스트여야 한다):

```
git add CLAUDE.md .claude/settings.json .claude/skills harness notes/request.md notes/keep.md notes/gap.md notes/problems.md
git commit -m "하네스: CLAUDE.md, 권한, 스킬, 계약, 현재 상태 · 차이 · 문제 노트"
git tag harness-v1
git add tests notes/mutations.md notes/tests-fixed.sha256
git commit -m "기능 고정: K01-K25 기능 중심 테스트와 2022 원본 기대값"
git tag tests-fixed
git add -A
git status
git commit -m "Wagtail 8.1, Django 6.1, Python 3.12로 올리기"
git diff --stat tests-fixed -- tests/
```

- `git add -A` 전 `git status`에 `.venv312` · `bakerydemodb`가 없는지 본다(지금은 git이 무시한다).
