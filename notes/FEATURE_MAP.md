# 기능 ↔ 소스 파일 ↔ 테스트 매핑

> 갱신: 2026-12-15 · 근거 커밋 c067834(태그 `baseline-tests`)
> 쓰는 법(AGENTS.md §2.4-7): `git diff --name-only baseline-tests`의 파일을 아래 「소스 파일」 칸에서 찾아 그 줄의 테스트 라벨만 먼저 돌린다. 표에 없는 파일이나 「공용 코드」가 바뀌면 전체를 돌린다. 단계를 끝내기 전과 최종 통합에는 늘 전체를 돌린다.
> 실행: `.\.venv\Scripts\python.exe manage.py test <라벨> --testrunner tests.support.runner.DbCopyRunner` · 검사: `harness/check_ids.py`가 이 표의 ID · 경로 · 라벨을 검사한다. 소스 경로는 저장소 맨 위 기준.

## 1. 주 표 — 기능마다 한 줄

| 기능 ID | 기능 | 소스 파일 | 테스트 ID | 테스트 라벨 |
|---|---|---|---|---|
| F-NAV-001 | 위 메뉴 링크로 화면이 열린다 | `bakerydemo/base/templatetags/navigation_tags.py` · `bakerydemo/templates/tags/top_menu.html` · `bakerydemo/templates/includes/header.html` | T-NAV-001-FUNC-001 | `tests.test_nav.NavTest.test_f_nav_001_menu_opens_pages` |
| F-NAV-002 | 좁은 화면의 ☰ 메뉴 펼침 · 접힘 | `bakerydemo/templates/includes/header.html` · `bakerydemo/static/js/jquery-1.12.4.min.js` · `bakerydemo/static/js/bootstrap.min.js` | (없음 — Playwright MCP 기록, `notes/glossary.md` §4) | (없음) |
| F-NAV-003 | 홈의 소개와 빵 · 매장 · 블로그 묶음 | `bakerydemo/templates/base/home_page.html` | T-NAV-003-FUNC-001 | `tests.test_nav.NavTest.test_f_nav_003_home_blocks` |
| F-BLOG-001 | 블로그 목록 최신순 | `bakerydemo/blog/models.py` · `bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-001-FUNC-001 | `tests.test_blog.BlogTest.test_f_blog_001_newest_first` |
| F-BLOG-002 | 태그로 거르기 | `bakerydemo/blog/models.py` · `bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-002-FUNC-001 · T-BLOG-002-REG-001 | `tests.test_blog.BlogTest.test_f_blog_002_tag_filter` · `tests.test_blog.BlogTest.test_f_blog_002_tag_link_redirects` |
| F-BLOG-003 | 없는 태그 → 목록과 안내 | `bakerydemo/blog/models.py` · `bakerydemo/templates/includes/messages.html` | T-BLOG-003-FUNC-001 | `tests.test_blog.BlogTest.test_f_blog_003_missing_tag` |
| F-BLOG-004 | 목록의 발행일 · 글쓴이 | `bakerydemo/blog/models.py` · `bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-004-FUNC-001 | `tests.test_blog.BlogTest.test_f_blog_004_date_and_authors` |
| F-BLOG-005 | 블로그 글 화면 | `bakerydemo/blog/models.py` · `bakerydemo/templates/blog/blog_page.html` · `bakerydemo/templates/blocks/paragraph_block.html` · `bakerydemo/templates/blocks/heading_block.html` · `bakerydemo/templates/blocks/image_block.html` · `bakerydemo/templates/blocks/blockquote.html` · `bakerydemo/templates/blocks/embed_block.html` | T-BLOG-005-FUNC-001 | `tests.test_blog.BlogTest.test_f_blog_005_post_page` |
| F-BREAD-001 | 빵의 원산지 · 종류 | `bakerydemo/breads/models.py` · `bakerydemo/templates/breads/breads_index_page.html` · `bakerydemo/templates/breads/bread_page.html` | T-BREAD-001-FUNC-001 | `tests.test_bread.BreadTest.test_f_bread_001_origin_and_type` |
| F-LOCATION-001 | 요일별 영업시간 | `bakerydemo/locations/models.py` · `bakerydemo/templates/locations/location_page.html` | T-LOCATION-001-FUNC-001 · T-LOCATION-001-REG-001 | `tests.test_location.LocationTest.test_f_location_001_opening_hours` · `tests.test_location.LocationTest.test_f_location_001_slug_title_mismatch` |
| F-LOCATION-002 | 영업 중 문구 | `bakerydemo/locations/models.py` · `bakerydemo/templates/locations/location_page.html` | T-LOCATION-002-FUNC-001 · T-LOCATION-002-REG-001 | `tests.test_location.LocationTest.test_f_location_002_open_status` · `tests.test_location.LocationTest.test_f_location_002_closing_time_inclusive` |
| F-LOCATION-003 | 매장 목록 이름순 | `bakerydemo/locations/models.py` · `bakerydemo/templates/locations/locations_index_page.html` | T-LOCATION-003-FUNC-001 | `tests.test_location.LocationTest.test_f_location_003_list` |
| F-SEARCH-001 | 검색 결과와 종류 이름 | `bakerydemo/search/views.py` · `bakerydemo/templates/search/search_results.html` | T-SEARCH-001-FUNC-001 · T-SEARCH-001-INT-001 | `tests.test_search.SearchTest.test_f_search_001_results` · `tests.test_search.SearchTest.test_f_search_001_spans_blog_bread_location` |
| F-SEARCH-002 | 빈 검색 · 결과 없음 안내 | `bakerydemo/search/views.py` · `bakerydemo/templates/search/search_results.html` | T-SEARCH-002-FUNC-001 | `tests.test_search.SearchTest.test_f_search_002_empty_messages` |
| F-SEARCH-003 | 머리글 검색창 | `bakerydemo/templates/includes/header.html` · `bakerydemo/search/views.py` | T-SEARCH-003-FUNC-001 | `tests.test_search.SearchTest.test_f_search_003_header_search` |
| F-CONTACT-001 | 문의 보내기 → 감사 화면 | `bakerydemo/templates/base/form_page.html` · `bakerydemo/templates/base/form_page_landing.html` | T-CONTACT-001-FUNC-001 · T-CONTACT-001-INT-001 | `tests.test_contact.ContactTest.test_f_contact_001_thanks_page` · `tests.test_contact.ContactTest.test_f_contact_001_submit_shows_saves_and_mails` |
| F-CONTACT-002 | 빈 문의 → 필수 칸 오류 | `bakerydemo/templates/base/form_page.html` | T-CONTACT-002-FUNC-001 | `tests.test_contact.ContactTest.test_f_contact_002_required_errors` |
| F-CONTACT-003 | 문의 저장 · 메일 | `bakerydemo/templates/base/form_page.html` | T-CONTACT-003-FUNC-001 · T-CONTACT-001-INT-001 | `tests.test_contact.ContactTest.test_f_contact_003_saved_and_mailed` · `tests.test_contact.ContactTest.test_f_contact_001_submit_shows_saves_and_mails` |
| F-API-001 | 페이지 API 응답 | `bakerydemo/api.py` · `bakerydemo/urls.py` | T-API-001-FUNC-001 · T-API-001-REG-001 | `tests.test_api.ApiTest.test_f_api_001_pages` · `tests.test_api.ApiTest.test_f_api_001_limit_cap` |
| F-API-002 | 이미지 · 문서 API | `bakerydemo/api.py` · `bakerydemo/urls.py` | T-API-002-FUNC-001 | `tests.test_api.ApiTest.test_f_api_002_images_and_documents` |
| F-DATA-001 | 페이지 · 이미지 수 | `bakerydemo/blog/migrations` · `bakerydemo/breads/migrations` · `bakerydemo/locations/migrations` | T-DATA-001-FUNC-001 | `tests.test_data.DataTest.test_f_data_001_counts` |
| F-GALLERY-001 | 갤러리 그림 제목 | `bakerydemo/base/templatetags/gallery_tags.py` · `bakerydemo/templates/base/gallery_page.html` · `bakerydemo/templates/tags/gallery.html` | T-GALLERY-001-FUNC-001 | `tests.test_gallery.GalleryTest.test_f_gallery_001_captions` |
| F-COMMON-001 | 404 · 사이트맵 | `bakerydemo/urls.py` · `bakerydemo/templates/404.html` | T-COMMON-001-FUNC-001 | `tests.test_common.CommonTest.test_f_common_001_404_and_sitemap` |
| F-COMMON-002 | About 화면 | `bakerydemo/templates/base/standard_page.html` · `bakerydemo/templates/base/include/header-hero.html` | T-COMMON-002-FUNC-001 | `tests.test_common.CommonTest.test_f_common_002_about` |
| F-COMMON-003 | 화면 그림 | `bakerydemo/templates/base/home_page.html` · `bakerydemo/templates/tags/gallery.html` · `bakerydemo/templates/base/include/header-hero.html` | T-COMMON-003-FUNC-001 | `tests.test_common.CommonTest.test_f_common_003_images_present` |
| F-COMMON-004 | 푸터 글 · 아이콘 링크 | `bakerydemo/templates/includes/footer.html` · `bakerydemo/base/templatetags/navigation_tags.py` | T-COMMON-004-FUNC-001 | `tests.test_common.CommonTest.test_f_common_004_footer` |

## 2. 다대다 매핑 — 한 테스트가 여러 기능을 지킨다

| 테스트 ID | 지키는 기능 ID | 까닭 |
|---|---|---|
| T-CONTACT-001-INT-001 | F-CONTACT-001 · F-CONTACT-003 | 문의 한 번 보내기로 감사 화면(001)과 저장 · 메일(003)을 함께 확인한다 |

## 3. 공용 코드 — 바뀌면 테스트 전체를 돌린다

| 경로 | 까닭 |
|---|---|
| `bakerydemo/settings/` | 모든 화면 · API의 설정 |
| `bakerydemo/base/` (앱 전체 — `models.py` · `blocks.py` · `wagtail_hooks.py` · `migrations/` · `templatetags/`) | 홈 · 문의 · 갤러리 · About · 푸터 모델이 한 파일에 있다. 위 표의 `base/` 줄은 참고용이고, 실제로는 전체를 돌린다 |
| `bakerydemo/templates/base.html` · `bakerydemo/templates/includes/head.html` | 모든 화면의 뼈대 |
| `bakerydemo/urls.py` · `bakerydemo/wsgi.py` · `manage.py` | 주소 연결 · 실행 진입점 |
| `requirements/` · `requirements.txt` | 판 · 의존성 |
| `tests/support/` · `harness/` | 테스트 공통 기반 · 검사 도구(사용자 승인 2026-12-15) |
