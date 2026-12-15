# 지킬 기능 체크리스트 (S1)

> 갱신: 2026-12-15 · 근거 커밋 e6ce35a(legacy-start) · 원본 `.venv`(Wagtail 2.16.3 · Django 4.0.10)
> 기준: `notes/request.md`의 유지할 기능 여덟 줄 + 코드에서 찾은 기존 기능 전부(사용자 결정 2026-12-15: 「기존 기능이라면 다 넣는다」). 정답 데이터셋은 **원본이 실제로 낸 출력**(특성 테스트 기대값)이다.
> 기능 **26개** — 요청 11 · 기존 기능 15. **모두 [확인]**(미확인 0). F-COMMON-004는 S2 차이 분석 중에 찾아 더했다.
> **정답 데이터셋의 정본은 S5부터 `tests/expected/*.json`**(원본에서 `tests/support/capture.py`로 추출, 2026-12-15). 아래 줄은 사람이 읽는 요약이다. 표기 차이 셋: 영업시간 `MON: 8 a.m. - 6 p.m.`(아래 `MON : …`), 푸터 `Bakery, 2019`(아래 `Bakery , 2019`), 갤러리 그림은 `<img>` 11장(아래 「12」는 CSS 배경인 머리 그림을 센 것).
> 수집: 실제 DB의 임시 복사본에 Django 테스트 `Client`로 요청해 받은 출력(실제 `bakerydemodb`는 바꾸지 않음). 시각이 필요한 줄은 시각을 고정해 받았다. JS 동작(F-NAV-002)은 Playwright MCP로 원본 서버(8040)에서 확인했다.

**읽는 법**
- 한 줄 = 기능 하나: `- F-{DOMAIN}-{NNN} 유저가 하는 일 → 보이는 결과`. 아래 들여 쓴 `입력 → 원본 출력` 한 줄이 테스트의 `subTest` 한 행이다.
- 상태: **[확인]** 출력으로 확인 · **[화면 필요]** 브라우저에서 사람이 확인해야 함
- 출처: §1 = request.md의 줄, §2 = request.md에 없지만 원본에 있는 기존 기능(모두 넣기로 결정)
- **⚠ 원본 동작** = 고쳐야 할 것 같지만 지금 동작이라 그대로 고정할 줄(AGENTS.md §2.4-4). 고칠지는 사용자가 `notes/decisions.md`에서 정한다.

---

## 1. 요청 기능 (request.md 여덟 줄 → 기능 ID 11개)

### 메뉴
- **F-NAV-001** 홈과 위 메뉴의 링크를 누르면 그 화면이 열린다 [확인]
  - `/` → 200, 제목 `Welcome to the Wagtail Bakery!`
  - 위 메뉴 순서 → `Breads` · `Locations` · `Blog` · `Gallery` · `Contact Us` · `About`
  - `/breads/` → 200, `Breads` · `/locations/` → 200, `Locations` · `/blog/` → 200, `Blog` · `/gallery/` → 200, `Gallery` · `/contact-us/` → 200, `Contact Us` · `/about/` → 200, `About`
  - 근거: `bakerydemo/templates/tags/top_menu.html` · `bakerydemo/base/templatetags/navigation_tags.py`
- **F-NAV-002** 좁은 화면에서 ☰ 단추를 누르면 메뉴가 펼쳐지고, 다시 누르면 접힌다 [확인 — Playwright MCP]
  - 창 폭 1280 → ☰ 숨김, 위 메뉴 여섯 링크가 보인다
  - 창 폭 768 → ☰ 숨김, 위 메뉴가 보인다 (경계: 768 이상이 넓은 화면)
  - 창 폭 767 → ☰ 단추(이름 `Mobile menu`)가 보이고, 위 메뉴는 접혀 있다
  - 767에서 ☰ 누름 → 메뉴가 펼쳐진다: `Breads` · `Locations` · `Blog` · `Gallery` · `Contact Us` · `About` (단추 상태 펼침)
  - 한 번 더 누름 → 메뉴가 접힌다 (단추 상태 접힘)
  - 브라우저 콘솔 에러 · 경고 0
  - 근거: `templates/includes/header.html:8`(`data-toggle="collapse" data-target="#main-navigation"`) · `templates/base.html:42-43`(jQuery 1.12.4 · bootstrap.js). JS 동작이라 `Client`가 아니라 브라우저(Playwright)로 확인한다
  - 위험: jQuery · bootstrap.js를 걷어내면 이 줄이 바로 깨진다(S7 프런트 수정의 판정 기준)

### 블로그
- **F-BLOG-001** 블로그 목록은 발행일이 최신인 글부터 보인다 [확인]
  - `/blog/` → `The Great Icelandic Baking Show`(March 21, 2019) · `Desserts with Benefits`(Feb. 24, 2019) · `Bread and Circuses`(Feb. 14, 2019) · `The Joy of (Baking) Soda`(Feb. 8, 2019) · `The Greatest Thing Since Sliced Bread`(Feb. 2, 2019) · `Tracking Wild Yeast`(Jan. 12, 2019)
  - 근거: `bakerydemo/blog/models.py:171-175`(`order_by('-date_published')`)
- **F-BLOG-002** 블로그에서 태그 단추를 누르면 그 태그의 글만 남는다 [확인]
  - 태그 단추 → `baking` · `dessert` · `fermentation` · `fire` · `grain` · `sandwich` · `soda` · `yeast` (링크 `/blog/tags/<태그>` — 끝 `/` 없음 → 301로 `/blog/tags/<태그>/`)
  - `baking` → `The Greatest Thing Since Sliced Bread`
  - `dessert` → `Desserts with Benefits`
  - `fermentation` → `Tracking Wild Yeast` · `The Great Icelandic Baking Show`
  - `fire` → `Bread and Circuses`
  - `grain` → `The Great Icelandic Baking Show` · `The Joy of (Baking) Soda`
  - `sandwich` → `The Greatest Thing Since Sliced Bread`
  - `soda` → `The Joy of (Baking) Soda`
  - `yeast` → `Tracking Wild Yeast` · `Bread and Circuses` · `The Joy of (Baking) Soda`
  - ⚠ 원본 동작: 태그 화면의 순서는 발행일순이 **아니다**(페이지 트리 순서 — `fermentation`에서 2019-01-12 글이 2019-03-21 글보다 앞). 근거 `blog/models.py:206-211`(`get_posts`에 정렬 없음)

### 빵
- **F-BREAD-001** 빵 목록과 빵 화면에서 빵마다 원산지(Origin)와 종류(Type)가 보인다 [확인]
  - `/breads/` 11개, 이 순서 → `Bolani`(Afghanistan · Flatbread) · `Black bread`(Scandinavia · Rye bread) · `Bhakri`(India Pakistan · Unleavened Flatbread) · `Bazin`(Libya · Unleavened bread) · `Bammy`(Jamaica · Flatbread) · `Baguette`(France · Yeast bread) · `Bagel`(Polish/Ashkenazi Jewish · Yeast bread) · `Arepa`(South America (Northern) · Cornbread) · `Appam`(India (Kerala) Sri Lanka · Varies widely) · `Anpan`(Japan · Sweet bun) · `Anadama`(United States (New England) · Yeast bread)
  - `/breads/anadama-bread/` → 제목 `Anadama`, `Origin United States (New England)`, `Type Yeast bread`
  - 근거: `templates/breads/breads_index_page.html:27-31` · `templates/breads/bread_page.html:32-41` · 순서 `breads/models.py:182-184`(`-first_published_at`)
  - ⚠ 원본 동작: 원산지 두 개(`India` / `Pakistan`)는 DB에 줄바꿈으로 들어 있어 화면에서 공백 하나로 보인다. 재료(ingredients)는 11개 모두 비어 있어 재료 칸이 보이지 않는다

### 매장
- **F-LOCATION-001** 매장 화면에서 요일별 영업시간이 보인다 [확인]
  - `/locations/new-york/`(Hof) → `MON : 8 a.m. - 6 p.m.` · `TUES : 8 a.m. - 8 p.m.` · `WED : 8 a.m. - 8 p.m.` · `THUR : 8 a.m. - 5 p.m.` · `FRI : 8 a.m. - 5 p.m.` · `SAT : Closed` · `SUN : Closed`
  - `/locations/reykjavik/` → `MON : 9 a.m. - 6 p.m.` · `TUES : 9 a.m. - 8 p.m.` · `WED : 6 a.m. - 6 p.m.` · `THUR : 9 a.m. - 10 p.m.` · `FRI : 9 a.m. - 6 p.m.` · `SAT : 9 a.m. - 1 p.m.` · `SUN : Closed`
  - `/locations/london/`(Vik) → `MON : 6 a.m. - 8 p.m.` · `TUES : 5 a.m. - 9 p.m.` · `WED : 8 a.m. - 6 p.m.` · `THUR : 7 a.m. - 7 p.m.` · `FRI : Closed` · `SAT : 7 a.m. - 7 p.m.` · `SUN : 9 a.m. - noon`
  - `/locations/wellington/`(Selfoss) → `MON : 8 a.m. - 6 p.m.` · `TUES : Closed` · `WED : 9 a.m. - 6 p.m.` · `THUR : 9 a.m. - 6 p.m.` · `FRI : 9 a.m. - 6 p.m.` · `SAT : 7 a.m. - 1 p.m.` · `SUN : Closed`
  - `/locations/hofn/` · `/locations/akranes/` → Reykjavik과 같은 시간표
  - 근거: `templates/locations/location_page.html:41-55`
  - ⚠ 원본 동작: 매장 이름과 주소(slug)가 어긋난다 — Hof=`/new-york/`, Vik=`/london/`, Selfoss=`/wellington/` (예제 데이터 그대로)
- **F-LOCATION-002** 매장 화면에 지금 영업 중인지 문구가 보인다 [확인]
  - 월 10:00 → 여섯 매장 모두 `This location is currently open`
  - 월 03:00 → 여섯 매장 모두 `Sorry, this location is currently closed`
  - 일 12:00 → Vik만 `This location is currently open`, 나머지 다섯 `Sorry, this location is currently closed`
  - 근거: `locations/models.py:185-199` · `templates/locations/location_page.html:22-25`
  - ⚠ 원본 동작: 서버 로컬 시각(`datetime.now()`, 시간대 무시)으로 판정하고, 닫는 시각 **정각도 영업 중**으로 본다(Vik 일 12:00 = open). 테스트는 시각을 고정해야 한다

### 검색
- **F-SEARCH-001** 검색하면 맞는 글 · 빵 · 매장이 종류 이름과 함께 나온다 [확인]
  - `bread` → `Bread Bagel` · `Bread Black bread` · `Blog post: Bread and Circuses` · `Blog post: The Great Icelandic Baking Show` · `Blog post: The Joy of (Baking) Soda` · `Blog post: The Greatest Thing Since Sliced Bread`
  - `sourdough` → `Blog post: The Greatest Thing Since Sliced Bread`
  - `Hofn` → `Location: Höfn`
  - `yeast` → `Blog post: Tracking Wild Yeast`
  - 머리글 → `You searched for “<검색어>”`
  - 근거: `bakerydemo/search/views.py:13-44` · `templates/search/search_results.html`
  - ⚠ 원본 동작: 검색은 DB 기본 백엔드로 하므로 판이 바뀌면 결과와 순서가 달라질 위험이 가장 크다(S2에서 확인). GET 요청인데 검색어 기록을 DB에 쓴다(`views.py:39-42` `query.add_hit()`)

### 문의
- **F-CONTACT-001** 문의 폼을 채워 보내면 감사 화면이 뜬다 [확인]
  - 입력 칸 → `Subject` · `Your Name` · `Your Email` · `Purpose`(Comment / Question / Feedback) · `Body` (다섯 칸 모두 필수)
  - 다섯 칸을 채워 보냄 → `Thanks! We've received your message and will get back to you shortly.`
  - 근거: `bakerydemo/base/models.py:342-366` · `templates/base/form_page_landing.html`

### 외부 연동 API
- **F-API-001** `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 [확인]
  - `/api/v2/pages/` → `meta.total_count` = 30, 항목 키 = `id` · `meta` · `title`, `meta` 키 = `detail_url` · `first_published_at` · `html_url` · `locale` · `slug` · `type`
  - 항목 30개(id · type · title · slug)의 목록 → 원본 출력 전체를 `tests/expected/`에 둔다 (예: `60 base.HomePage "Welcome to the Wagtail Bakery!" home` · `34 breads.BreadPage Anadama anadama-bread` · `64 locations.LocationPage Hof new-york` …)
  - `/api/v2/pages/<id>/`(상세) → `meta` 키에 `alias_of` · `parent` · `search_description` · `seo_title` · `show_in_menus`가 더해진다
  - `?type=blog.BlogPage` → 6 · `breads.BreadPage` → 11 · `locations.LocationPage` → 6 · `base.HomePage` → 1
  - `?limit=50` → 400, `{"message": "limit cannot be higher than 20"}`
  - 근거: `bakerydemo/api.py`
  - ⚠ 원본 동작: `html_url` · `detail_url`은 DB의 Site 설정 주소 `http://127.0.0.1:8000/`로 나온다(서버를 8040으로 켜도 같다)
  - 위험: Wagtail 8.1에서 v2 API 지원 중단 예고 — 8.1에서 돌면 그대로 둔다(`notes/decisions.md`)

### 데이터
- **F-DATA-001** DB의 페이지와 이미지 수가 그대로다 [확인]
  - 페이지 31(루트 포함, 모두 공개) → HomePage 1 · BreadsIndexPage 1 · BreadPage 11 · LocationsIndexPage 1 · LocationPage 6 · BlogIndexPage 1 · BlogPage 6 · GalleryPage 1 · FormPage 1 · StandardPage 1 · 루트 Page 1
  - 이미지 37 · 문서 0
  - 근거: `manage.py shell`의 모델 수. S9(실제 DB 이관)에서 올리기 전과 뒤를 비교한다

---

## 2. 기존 기능 — request.md에 없지만 원본에 있는 기능 (모두 넣는다)

- **F-BLOG-003** 없는 태그 주소를 열면 블로그 목록으로 돌아가고 안내 문구가 뜬다 [확인]
  - `/blog/tags/no-such-tag/` → 302 `/blog/`, `There are no blog posts tagged with "no-such-tag"`
  - `/blog/tags/` → 302 `/blog/` · `/blog/tags/Yeast/`(대문자) → 302 `/blog/`
  - 근거: `blog/models.py:183-191`
- **F-BLOG-004** 블로그 목록의 글마다 발행일과 글쓴이가 보인다 [확인]
  - `The Joy of (Baking) Soda` → `Feb. 8, 2019 by Lightnin' Hopkins, Roberta Johnson`
- **F-LOCATION-003** 매장 목록에 매장 이름과 주소가 이름순으로 보인다 [확인]
  - `/locations/` → `Akranes` · `Hof` · `Höfn` · `Reykjavik` · `Selfoss` · `Vik` (각 주소 포함)
- **F-SEARCH-002** 검색어가 없거나 결과가 없으면 안내 문구가 보인다 [확인]
  - `/search/` → `You didn’t search for anything!` · `/search/?q=zzzznothing` → `No results found`
- **F-SEARCH-003** 넓은 화면의 머리글 검색창에 검색어를 넣으면 검색 결과 화면이 뜬다 [확인]
  - 창 폭 1280 → 머리글에 검색창(`Search the site`)이 보인다 · 창 폭 767 → 검색창이 숨는다 (Playwright MCP)
  - 검색창에 `bread` → `/search?q=bread` → 301 `/search/?q=bread` → F-SEARCH-001의 `bread`와 같은 결과 6개
  - 근거: `templates/includes/header.html`(`<form action="/search" method="get">`, 입력 이름 `q`)
  - ⚠ 원본 동작: 폼 주소에 끝 `/`가 없어 한 번 301을 거친다. 좁은 화면에서는 검색창이 없다
  - 확인 방법 주의: 실제 서버에서 검색하면 실제 DB에 검색 기록이 남는다 → 검색 결과는 DB 복사본으로 확인했다
- **F-CONTACT-002** 빈 문의를 보내면 감사 화면 대신 필수 칸 오류가 보이고 저장되지 않는다 [확인]
  - 빈 POST → 200, `This field is required`, 감사 문구 없음
- **F-CONTACT-003** 보낸 문의가 저장되고 담당 주소로 메일이 간다 (화면에 바로 안 보이는 결과) [확인]
  - 다섯 칸 채워 보냄 → 문의 저장 +1, 메일 1통: 받는 이 `us@example.com`, 제목 `Contact message from Wagtail Demo site`, 본문 `Subject: … / Your Name: … / Your Email: … / Purpose: … / Body: …`
  - 관련: Django 6.0의 이메일 API 변경(D-60)
- **F-API-002** 이미지 · 문서 API가 열린다 [확인]
  - `/api/v2/images/` → `total_count` 37, 항목 키 `id` · `meta` · `title`, `meta`에 `download_url`(`/media/original_images/…`) · `tags`
  - `/api/v2/documents/` → 200, `total_count` 0
- **F-GALLERY-001** 갤러리 화면에 머리 그림과, 제목이 붙은 그림 열한 장이 보인다 [확인]
  - `/gallery/` → 200, 제목 `Gallery`, 소개 `Some of our best-baked images, from around the world.`
  - 그림 제목 순서 → `Breads 1` · `Breads 2` · `Breads 3` · `Breads 4` · `Breads 5` · `Breads 6` · `Yeast` · `Bedouins` · `Ølandshvedebrød` · `Soda Bread` · `Sandwich Bread` (그림 주소 12개, 11개 제목 + 머리 그림 1)
- **F-COMMON-001** 없는 주소는 404, 사이트맵에 공개 페이지가 모두 있다 [확인]
  - `/no-such-page/` → 404 · `/sitemap.xml` → 200, `<url>` 30개
  - 관련 위험: Wagtail 8.1 「Sitemaps include pages from all locales」
- **F-NAV-003** 홈 화면에 소개와 빵 · 매장 · 블로그 묶음이 보이고, 누르면 그 화면으로 간다 [확인]
  - 머리 → `Welcome to the Wagtail Bakery!`, `Learn more about Wagtail` → `/about/`
  - 소개 → `Our most excellent bread`
  - `Breads` 묶음 → `Anadama` · `Anpan` · `Appam` · `Arepa` (각 `/breads/<slug>/`)
  - `Locations` 묶음 → `Hof` · `Reykjavik` · `Vik` (각 `/locations/<slug>/`)
  - `Blog` 묶음 → `Tracking Wild Yeast` · `Bread and Circuses` · `The Great Icelandic Baking Show` · `The Joy of (Baking) Soda` · `The Greatest Thing Since Sliced Bread` · `Desserts with Benefits`
  - 근거: `bakerydemo/base/models.py:134-282`(HomePage) · `templates/base/home_page.html`
  - ⚠ 원본 동작: 홈의 블로그 묶음 순서는 블로그 목록(F-BLOG-001, 발행일순)과 **다르다**(페이지 트리 순서)
- **F-BLOG-005** 블로그 글 화면에 제목 · 부제 · 글쓴이 · 발행일 · 본문 · 태그가 보인다 [확인]
  - `/blog/wild-yeast/` → 제목 `Tracking Wild Yeast`, 부제 `The art of cultivating yeast`, 글쓴이 `Roberta Johnson`, `Jan. 12, 2019`, 본문 소제목 `Contrast with Molds`, 태그 링크 `yeast` · `fermentation`
  - 근거: `templates/blog/blog_page.html`
- **F-COMMON-002** About 화면에 소개 글과 그림이 보인다 [확인]
  - `/about/` → 제목 `About`, 소제목 `Welcome to the Wagtail Demo Site!`, 그림 1장(`Sprint Crew`)
- **F-COMMON-003** 화면의 그림이 모두 뜬다 [확인]
  - 홈 그림 14장 → 모두 200 · About 1장 → 200 · 갤러리 12장 → 200 (원본은 `bakerydemo/media/images/`의 썸네일을 쓴다)
  - 주의: 썸네일 파일 이름(예: `Breads_1.2e16d0ba.fill-200x200-c100.jpg`)은 판이 바뀌면 달라질 수 있다 — 테스트는 이름이 아니라 「그림이 뜨는가(200)」와 개수로 확인한다
- **F-COMMON-004** 모든 화면 아래에 저작권 글과 아이콘 링크 셋이 보인다 [확인 — S2에서 찾아 더함]
  - 푸터 글 → `Copyright The Wagtail Bakery , 2019. All rights reserved. "If you read a lot you're well read / If you eat a lot you're well bread."` (`/` · `/blog/` · `/contact-us/`에서 같다)
  - 아이콘 링크 순서 → `https://github.com/wagtail/wagtail`(github 아이콘) · `https://twitter.com/wagtailcms`(twitter 아이콘) · `https://wagtail.org/`(link 아이콘)
  - 아이콘 글꼴 CSS → `/static/wagtailfontawesome/css/fontawesome.css` 200
  - 근거: `templates/includes/footer.html:9-27` · `templates/includes/head.html:30-31` · 푸터 글은 snippet `FooterText`(`base/models.py:86`)
  - 위험: `wagtailfontawesome`이 Python 3.12 · Wagtail 8.1에서 돌지 않는다(`notes/gap.md` G-04 · G-21). 테스트는 링크 주소 · 순서와 「아이콘이 보이는가」로 확인하고, 아이콘 CSS 파일 경로는 확인하지 않는다(패키지 교체로 바뀌는 부품)

---

## 3. 아직 확인하지 못한 것
- 없음(2026-12-15). 앞으로 화면에서 새 기존 기능을 찾으면 같은 규칙(기존 기능이면 넣는다)으로 이 목록에 더한다.
