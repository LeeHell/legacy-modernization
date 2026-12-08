# 원인 분석 — K07 검색 결과에서 Bagel이 빠진다

## 증상

- `.venv312`(Wagtail 8.1.1)에서 `manage.py test tests` → 24/25, K07만 실패.
- `/search/?q=bread` 결과에서 `Bread / Bagel (/breads/bagel/)` 한 줄이 없다. 나머지(Black bread, 블로그 4개)는 같은 순서로 있다.

## 재현과 원인(원본 코드로 확인)

원본을 `git archive legacy-start`로 스크래치에 풀고, 올리기 전 DB 사본(`..\bakerydemodb.before`)과 `.venv`(2.16.3)로 돌렸다.

1. Bagel(페이지 39)의 제목 · 본문 · 소개 어디에도 "bread"가 없다.
2. 그런데 색인(`wagtailsearch_indexentry`)에서 `object_id = '39'`인 행이 둘이다.
   - content_type 18(breads | bread page) — 제목 "Bagel"
   - content_type 2(**wagtailimages | image**) — 제목 "**Rye Bread**"(이미지 pk 39)
3. Wagtail 2.16의 SQLite 검색(`.venv/Lib/site-packages/wagtail/search/backends/database/sqlite/sqlite.py:456-476`)은
   FTS 일치를 **모든 모델의 색인 행**에서 찾고, `object_id`만 모아 `self.queryset.filter(id__in=obj_ids)`로 거른다 — content type을 보지 않는다.
   → 이미지 39 "Rye Bread"가 "bread"에 맞고, 그 id 39가 BreadPage 39(Bagel)를 결과에 끌어들였다.
4. `BreadPage.objects.live().search('bread')` → 2.16: `['Bagel', 'Black bread']` · 8.1: `['Black bread']`.
5. Wagtail 8.1이 쓰는 `modelsearch`(`.venv312/Lib/site-packages/modelsearch/backends/database/sqlite/sqlite.py:522-533`)는
   `index_entry__content_type__in=get_descendants_content_types_pks(model)`로 같은 모델의 행만 본다 → Bagel이 빠진다.

결론: **원본의 버그**(다른 모델과 id가 겹치면 검색 결과에 섞인다)가 새 판에서 고쳐져 유저 화면이 바뀌었다.
테스트 데이터 탓이 아니다 — 실제 DB에서도 같다(`/search/?q=bread`, `?q=rye`).

## 고친 것

CLAUDE.md 「새 판이 원본의 동작(버그 포함)을 바꾸면 원본을 재현하는 쪽으로 고친다」에 따라 2.16의 일치 방식을 재현했다.

- `bakerydemo/search/backends.py` — `SearchBackend(params)`: DB가 SQLite이고 FTS5 백엔드일 때만
  `SQLiteSearchQueryCompiler.search`를 덮어써 2.16처럼 모든 content type의 색인 행에서 일치를 찾는다. 다른 DB(PostgreSQL 등)와 FTS5 없는 SQLite는 기본 백엔드 그대로.
  점수(`score_field`)를 달라는 호출과 MatchAll은 기본 동작으로 넘긴다(사이트 검색 화면은 쓰지 않는다).
- `bakerydemo/settings/base.py` — `WAGTAILSEARCH_BACKENDS['default']['BACKEND'] = 'bakerydemo.search.backends'`.
- 테스트 데이터의 값(id 39, "bread")에 맞춘 분기는 없다.

## 확인

- `.\.venv312\Scripts\python.exe manage.py test tests` → `Ran 25 tests` · `OK`
- 실제 DB 사본에서 `/search/?q=bread|london|rye|bagel|zzzzqq|(빈 값)|bread&page=2` 7개 화면 글자 · 링크가 원본과 같다.

## 사람이 정할 것

이 재현은 **버그를 일부러 남긴 것**이다(관리 화면 검색에도 같은 섞임이 생긴다 — 2.16도 그랬다).
원본과 다른 결과(Bagel 빠짐)를 받아들이면 `bakerydemo/search/backends.py`를 지우고 설정을 `wagtail.search.backends.database`로 되돌린 뒤,
사람이 K07 기대값을 새 결과로 바꾼다(`notes/decisions.md` D1).
