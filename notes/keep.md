# 지킬 기능 체크리스트 — bakerydemo (2022 원본 기준)

한 줄 = 기능 하나 = 4부의 기능 중심 테스트 하나. 형식: 「유저가 하는 일 → 보이는 결과 — 값」.
값은 2022 원본(태그 `legacy-start`, `.venv`)의 서버 `runserver 8040`에서 화면으로 확인한 것이다(2026-12-08).
범위: 유저 화면(`/`)과 외부 연동 API(`/api/v2/pages/`). 관리 화면(`/admin/`)은 넣지 않는다.
⚠ = 원본 버그. 고치지 않고 그대로 지킨다(테스트가 버그도 고정한다).

## 요청(notes/request.md)의 여덟 줄

- 메뉴: 어느 화면에서든 위 메뉴를 누르면 그 화면이 열린다 → 메뉴 이름과 순서가 같다 — Breads · Locations · Blog · Gallery · Contact Us · About
- 메뉴(좁은 화면): 창을 좁혀 ☰ 단추(Mobile menu)를 누르면 위 메뉴가 펼쳐지고, 다시 누르면 접힌다 — ☰ 단추가 메뉴 영역(main-navigation)을 가리킨다
- 블로그: /blog/ 의 글 목록이 발행일 최신순이다 → 날짜와 작성자가 보인다 — The Great Icelandic Baking Show(March 21, 2019) → Desserts with Benefits → Bread and Circuses → The Joy of (Baking) Soda → The Greatest Thing Since Sliced Bread → Tracking Wild Yeast(Jan. 12, 2019)
- 블로그 태그: 태그 yeast를 누르면 그 태그의 글만 남는다 → 「Viewing all blog posts by yeast」 — Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda(3개, 트리 순서) ⚠ 태그 화면에는 제목 「Blog」 · 태그 목록 · 길잡이가 없다
- 빵: /breads/ 에서 빵마다 원산지와 종류가 보인다 → 최근 발행순 11개 — 첫 줄 Bolani: Origin Afghanistan · Type Flatbread, 끝 줄 Anadama: United States (New England) · Yeast bread
- 매장: 매장 화면에 요일별 영업시간과 영업 상태 문구가 보인다 → 지금 시각이 영업시간 안이면 「This location is currently open」, 밖이면 「Sorry, this location is currently closed」 — Reykjavik: MON 9 a.m. - 6 p.m. … SUN Closed ⚠ 화(TUES) · 목(THUR)요일은 영업시간 안이어도 closed로 나온다(요일 코드가 TUE · THU와 안 맞음)
- 검색: /search/?q=bread 로 검색하면 맞는 글 · 빵 · 매장이 나온다 — Bread Bagel · Bread Black bread · Blog post: Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread(6개, 이 순서) ⚠ 빵 결과 앞말이 「Bread」(콜론 없음)
- 문의: /contact-us/ 에서 필수 칸을 채워 보내면 감사 화면이 뜬다 — 「Thanks!」 「We've received your message and will get back to you shortly.」
- 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다 — total_count 30, 항목 = id · meta(type · detail_url · html_url · slug · first_published_at · locale) · title, 첫 항목 60 base.HomePage
- 데이터: DB의 페이지와 이미지가 그대로다 — 페이지 31 · 이미지 37(실제 DB `bakerydemodb`와, 예제 데이터를 넣은 테스트 DB 모두)

## 화면을 둘러보며 더한 줄(2부)

- 홈: / 에 제목 · 소개 문구 · 「Learn more about Wagtail」(→ /about/) · 프로모 「Our most excellent bread」와 추천 칸 셋이 보인다 — Breads 4개(Anadama · Anpan · Appam · Arepa) · Locations 3개(Hof · Reykjavik · Vik) · Blog 6개
- 길잡이: 하위 화면 위에 Home › 상위 화면 링크가 보인다 — /blog/wild-yeast/ → Home(/) › Blog(/blog/) › Tracking Wild Yeast
- 없는 태그: /blog/tags/<없는 태그>/ 로 가면 블로그 목록으로 돌아가고 안내가 뜬다 — 「There are no blog posts tagged with "nope"」
- 블로그 글: 글 화면에 부제 · 소개 · 작성자 · 발행일 · 본문(소제목 · 문단 · 그림 설명 · 인용) · 태그 링크가 보인다 — /blog/wild-yeast/: The art of cultivating yeast · Roberta Johnson · Jan. 12, 2019 · 소제목 Contrast with Molds · 그림 설명 「Raised Yummy - Creative Commons」 · 태그 yeast · fermentation
- 빵 상세: 빵 화면에 원산지 · 종류(재료가 있으면 재료)가 보인다 — /breads/bhakri/: Origin India / Pakistan · Type Unleavened Flatbread
- 매장 목록: /locations/ 에서 매장 6곳이 이름순이고 주소와 Map 링크가 보인다 — Akranes → Hof → Höfn → Reykjavik → Selfoss → Vik, Map → https://google.com/maps/?q=<위도,경도>
- 검색(빈 검색 · 없는 말): 빈 검색은 「You didn’t search for anything!」, 맞는 것이 없으면 「No results found」
- 검색어 기록(화면 밖 결과): 검색하면 그 검색어의 조회 수(hits)가 1 늘어난다 — 관리 화면의 검색 프로모션 · 인기 검색어가 이 기록을 쓴다
- 문의(화면 밖 결과 · 잘못된 입력): 보내면 문의가 1건 저장되고 입력한 값이 그대로 남는다. 필수 칸을 비우면 감사 화면이 아니라 폼이 다시 나오고 저장되지 않는다
- 갤러리: /gallery/ 에 그림 11장의 제목이 보인다 — Breads 1 … Breads 6 · Yeast · Bedouins · Ølandshvedebrød · Soda Bread · Sandwich Bread
- 소개: /about/ 에 본문(제목 · 문단 · 목록 · 링크)이 보인다 — 「Welcome to the Wagtail Demo Site!」
- 바닥글: 모든 화면 아래에 GitHub · Twitter · wagtail.org 링크와 저작권 문구가 보인다 — 「Copyright The Wagtail Bakery, 2019. All rights reserved.」
- API 상세: /api/v2/pages/62/ 의 항목 이름과 값이 그대로다 — meta(type · detail_url · html_url · slug · show_in_menus · seo_title · search_description · first_published_at · alias_of · parent · locale) · title
- 사이트맵: /sitemap.xml 에 공개 페이지 주소와 마지막 수정일이 그대로다 — 30개 주소
- 없는 주소: 없는 주소로 가면 404와 「Page not found」 화면이 뜬다(DEBUG 끔)
