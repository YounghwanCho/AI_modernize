# 차이 분석 (S2) — Wagtail 2.16.3 · Django 4.0.10 · Python 3.10 → Wagtail 8.1 · Django 6.0 · Python 3.12

> 갱신: 2026-12-15 · 근거 커밋 e6ce35a(legacy-start)
> 아무것도 고치거나 설치하지 않고 찾기만 했다. 참조는 AGENTS.md §5의 S2 줄(W-UPG · W-REL · W-81 · D-60 · D-DEP · P-312). 취약점 수는 pip-audit 대신 pip-audit이 쓰는 OSV DB를 직접 조회했다(**매핑 밖** — 설치 없이 같은 출처).
> 판단: **막음** = 이것을 풀지 않으면 목표 판이 설치되지 않거나 앱이 뜨지 않는다 · **깨짐 위험** = 뜨더라도 `notes/keep.md`의 기능 결과가 달라질 수 있다 · **낮음** = 유저가 보는 결과에 영향이 없거나 작다 · **해당 없음** = 확인 결과 이 저장소는 영향 없음
> 확인: **확인** = 파일 · 명령 출력 · 공식 문서로 직접 봤다 · **추측** = 근거는 있지만 목표 판에서 직접 돌려 보지 않았다

## 결론 (3줄)
1. 막는 줄은 **9개**. 판 요구(Django · Python), `wagtail.core` · 옛 패널 import, `wagtail.search.models.Query`, `wagtail.contrib.modeladmin`, `wagtailfontawesome`, debug-toolbar 판 묶음, fixture 형식이다. 모두 import · 설치 단계에서 실패하는 종류라 한 번에 올릴 때 함께 풀어야 한다.
2. 기능을 깨뜨릴 위험이 가장 큰 곳은 **검색**(검색 엔진이 외부 라이브러리 modelsearch로 바뀌고 SQLite 순위가 생김), **실제 DB 이관**(StreamField · Query 모델 이동), **푸터 아이콘**(FontAwesome)이다.
3. 지금까지의 전제 하나가 틀렸다. **Pillow 9.5.0에도 Python 3.12용 Windows 설치 파일이 있다.** 의존성이 묶인 진짜 원인은 Wagtail 2.16의 `Pillow<10` · `Django<4.1` 제약이다(G-03). AGENTS.md §1.2 문장 정정이 필요하다.

---

## 1. 패키지

| ID | 항목 | 판단 | 영향 기능 | 근거 | 확인 |
|---|---|---|---|---|---|
| G-01 | Django 4.0 → 6.0. Wagtail 2.16.3은 `Django<4.1,>=3.2`, Wagtail 8.1.1은 `Django>=5.2`를 요구한다 — 둘 중 하나만 올릴 수 없다 | **막음** | 전부 | `requirements/base.txt:1,3` · `.venv/Lib/site-packages/wagtail-2.16.3.dist-info/METADATA` · PyPI `wagtail/8.1.1` requires_dist · W-UPG 호환 표(2.16 = Django 3.2/4.0, 8.1 = 5.2/6.0/6.1) | 확인 |
| G-02 | Python 3.10 → 3.12. Wagtail 8.1은 Python 3.10 지원을 뺐고(`>=3.11`), Django 6.0은 3.12 이상이다 | **막음** | 전부 | W-81 「Removed support for Python 3.10」 · D-60 「Python compatibility」 · `runtime.txt`(`python-3.10.2`) | 확인 |
| G-03 | Pillow 9.5.0. Wagtail 2.16이 `Pillow<10.0.0`으로 묶는다. Wagtail 8.1은 `Pillow>=9.1.0`(상한 없음). **Pillow 9.5.0에도 cp312 Windows wheel이 있다**(`Pillow-9.5.0-cp312-cp312-win_amd64.whl`) — 「3.12용 설치 파일이 없다」는 틀렸다 | 낮음(묶음의 원인은 G-01과 같다) · 보안 위험(G-08) | F-COMMON-003 그림 · F-GALLERY-001 | wagtail 2.16.3 METADATA `Pillow (<10.0.0,>=4.0.0)` · PyPI `Pillow/9.5.0` 파일 목록 · W-REL 5.1 「Pillow dependency update」 | 확인 |
| G-04 | `wagtailfontawesome` 1.1.4. 마지막 릴리스 1.2.1(2020-01-20), Wagtail 3 이상 · Django 5/6 지원 선언 없음. 내부에서 `pkg_resources`를 import하는데(원본 실행 때 경고 확인), **키트 Python 3.12 가상환경에는 setuptools가 없다**(`ModuleNotFoundError: No module named 'setuptools'`) | **막음** | F-COMMON-004 푸터(아이콘) · 관리 화면 아이콘 | `requirements/base.txt:4` · `settings/base.py:65` · `.venv/.../wagtailfontawesome/wagtail_hooks.py:2`(pkg_resources) · P-312 「setuptools no longer pre-installed in venv」 · PyPI `wagtailfontawesome` | 확인(실패 원인) · 추측(대체: `wagtail-font-awesome-svg` 2.0은 Wagtail 5~7만 선언, Django 6 미선언) |
| G-05 | `django-debug-toolbar>=3.2,<4`. Django 6.0을 지원하는 판은 9.0.0(`django>=5.2`) | **막음**(판 묶음) · 개발용 | 없음(개발 도구) | `requirements/base.txt:5` · `settings/base.py:66,78` · `urls.py:5,24` · PyPI `django-debug-toolbar/9.0.0` | 확인 |
| G-06 | `django-dotenv==1.4.1`. 마지막 릴리스 2017, Python 3.12 선언 없음 | 낮음 | 없음(`.env`가 없으면 아무 일도 하지 않음) | `requirements/base.txt:2` · `manage.py:5,9` · `bakerydemo/wsgi.py:12,16` · PyPI `django-dotenv` | 추측(3.12에서 돈다) |
| G-07 | 운영용 의존성(`requirements/production.txt`: elasticsearch 5.5.3 · boto3 1.9 · psycopg2 <3 · whitenoise 5.0 · django-storages 1.8 …) | 낮음 · 범위 밖(C-12) | 없음 | `requirements/production.txt` · AGENTS.md C-12 | 확인 |
| G-08 | 알려진 취약점 **160건**(6개 패키지): Pillow 87 · Wagtail 38 · Django 20 · djangorestframework 9 · setuptools 3 · soupsieve 3 | 보안(목표 판으로 올려야 풀린다) | — | OSV `querybatch` 조회(2026-12-15) — 같은 취약점이 GHSA · PYSEC 두 ID로 겹쳐 셀 수 있어 **최댓값** | 확인(수) · 추측(중복 제거 뒤 정확한 수) |

## 2. 코드

| ID | 항목 | 판단 | 영향 기능 | 근거 | 확인 |
|---|---|---|---|---|---|
| G-10 | `wagtail.core` import — 앱 파일 10개 + 마이그레이션 8개. 3.0에서 `wagtail.*`로 옮겨지고(지원 중단) **5.0에서 제거**. 3.0에 codemod `wagtail updatemodulepaths`(`--list` · `--diff` · 적용)가 있다 | **막음** | 전부(앱이 뜨지 않는다) | `settings/base.py:60` · `urls.py:9` · `search/views.py` · `base/models.py` 등 10개 · W-REL 3.0 「Changes to module paths」 · 5.0 「Removal of deprecated features」 | 확인 · 추측(8.1에 `updatemodulepaths`가 남아 있는지) |
| G-11 | `wagtail.admin.edit_handlers` · `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` — 3.0에서 `FieldPanel`로 대체, **5.0에서 제거** | **막음**(모델 import 실패) · 화면은 관리 화면만 | 전부(모델을 못 읽으면 앱이 뜨지 않는다) | `base/models.py:8,19` · `blog/models.py:13,16,18` · `breads/models.py:7,14` · `locations/models.py:10,13` · W-REL 3.0 「Removal of special-purpose field panel types」 · 5.0 | 확인 |
| G-12 | `wagtail.search.models.Query` + `Query.get(q).add_hit()` — 5.0에서 `wagtail.contrib.search_promotions`로 이동, **6.0에서 옛 위치 제거**. `search_promotions`는 이미 `INSTALLED_APPS`에 있다 | **막음**(검색 화면 import 실패) | F-SEARCH-001 · 002 · 003 | `search/views.py:6,38-42` · `settings/base.py:44` · W-REL 5.0 「wagtailsearch.Query has moved…」 · 6.0 「Query model moved…」 | 확인 |
| G-13 | `wagtail.contrib.modeladmin` — 5.1 지원 중단, **6.0에서 제거**. 외부 패키지 `wagtail-modeladmin` 2.5.0이 Wagtail 7 · 8, Django 6.0 지원을 선언(유지 보수 모드) | **막음**(앱 로드 실패) · 화면은 관리 화면만(C-12 범위 밖) | 전부(앱이 뜨지 않는다) | `settings/base.py:57` · `base/wagtail_hooks.py:1-2,71-72` · W-REL 5.1 · 6.0 「Removal of ModelAdmin app」 · PyPI `wagtail-modeladmin` | 확인 |
| G-14 | 검색 엔진 — 7.2에서 Wagtail 검색이 외부 라이브러리 **modelsearch**로 옮겨졌고, 7.4(modelsearch 1.3)에서 **SQLite 순위(ranking)**가 생겼다. 이 앱은 결과를 `filter(id__in=…)`로 다시 뽑아 페이지 트리 순서로 내보낸다 | **깨짐 위험(높음)** | F-SEARCH-001 · 003(맞는 결과의 집합) | `search/views.py:23-34` · W-REL 7.2 · 7.4 「What's new」 · 5.0 · 6.0 `partial_match` 제거 | 추측(순서는 유지 가능성 높음, 결과 집합이 바뀔 수 있음) |
| G-15 | `USE_L10N = True` — Django 5.0에서 설정이 제거되었다(지역화는 늘 켜짐) | 낮음 | F-BLOG-004 날짜 표기(`Feb. 8, 2019`) | `settings/base.py:152` · D-DEP 5.0 · D-60 링크 5.0 「Features removed in 5.0」 | 확인(제거) · 추측(표기 그대로) |
| G-16 | `is_open()`의 `datetime.now()`(시간대 무시) — 판 변경으로 바뀌는 문서 항목 없음. 원본 동작 그대로 유지 대상 | 낮음 | F-LOCATION-002 | `locations/models.py:185-199` | 확인(관련 변경 없음) |
| G-17 | `TEMPLATES['DIRS'] = ['bakerydemo/templates']`(상대 경로) — 저장소 맨 위에서 실행할 때만 템플릿을 찾는다 | 낮음(원본 동작) · 테스트 실행 위치 주의 | 전부(다른 폴더에서 실행하면 실패) | `settings/base.py:97` · S1 수집 중 `TemplateDoesNotExist: base/home_page.html` | 확인 |
| G-18 | `RoutablePageMixin`의 정규식 `@route` — 4.0에서 `re_path`로 넘겨 계속 동작, 제거 계획 없음 | 낮음 | F-BLOG-002 · 003 | `blog/models.py:181-183` · W-REL 4.0 「Optional replacement for regex only route decorator」 | 확인 |
| G-19 | 문의 폼 메일 — Django 6.0이 Python 최신 email API를 쓰고, `send_mail` 위치 인자를 지원 중단했다. 메일은 Wagtail `AbstractEmailForm`이 보낸다 | 깨짐 위험(중) | F-CONTACT-003 | `base/models.py:342` · D-60 「Adoption of Python's modern email API」 · 「Positional arguments in django.core.mail APIs」 | 추측(Wagtail 8.1이 맞춰 두었을 것) |
| G-20 | `DEFAULT_AUTO_FIELD`가 명시되어 있어 Django 6.0의 기본값 변경(`BigAutoField`)과 무관 | 해당 없음 | — | `settings/base.py:91` · D-60 「DEFAULT_AUTO_FIELD setting now defaults to BigAutoField」 | 확인 |

## 3. 템플릿

| ID | 항목 | 판단 | 영향 기능 | 근거 | 확인 |
|---|---|---|---|---|---|
| G-21 | `{% load wagtailfontawesome %}{% fontawesome_css %}` + 푸터 `fa fa-github` · `fa-twitter` · `fa-link` 아이콘 — G-04가 풀리지 않으면 템플릿 태그를 못 읽어 **모든 화면이 500**이 된다 | **막음**(G-04와 한 묶음) | 전부 · F-COMMON-004 | `templates/includes/head.html:30-31` · `templates/includes/footer.html:9-27` | 확인(코드) · 추측(대체 패키지의 태그 이름) |
| G-22 | `{% wagtailuserbar %}` — 4.2에서 web component로 바뀜. 로그인한 편집자에게만 보인다 | 낮음 | 없음(비로그인 유저) | `templates/base.html:1,8` · W-REL 4.2 「Wagtail userbar as a web component」 | 확인 |
| G-23 | `{% image %}` 썸네일 — 7.3에서 JPEG 기본 품질 85 → 76. 새로 만드는 썸네일 파일의 바이트 · 이름이 달라진다 | 낮음(그림은 뜬다) | F-COMMON-003 · F-GALLERY-001(개수 · 200으로 확인하므로 영향 없음) | `templates/base/home_page.html:7,31,49,87,112` 등 · W-REL 7.3 「New image quality defaults」 | 확인(변경) · 추측(화면 차이 없음) |
| G-24 | StreamField 블록 출력에 `w-block-<이름>` 클래스가 더해진다(7.4). 글자는 같다 | 낮음 | F-BLOG-005 · F-NAV-003 · F-COMMON-002 본문 | W-REL 7.4 「New StreamField blocks CSS class prefix」 · 블록 템플릿 `templates/blocks/*.html` | 확인 |
| G-25 | 문의 폼 HTML — Django 5.0 · 5.2가 입력 칸에 `aria-describedby` · `aria-invalid`를 더한다. 이 앱은 칸을 직접 돌며 그린다 | 낮음(보이는 글자 같음) | F-CONTACT-001 · 002 | `templates/base/form_page.html:27-51` · D-60 링크 5.0 · 5.2 「Forms」 | 확인(코드) · 추측(글자 같음) |
| G-26 | 사용자 정의 블록의 `get_template` 시그니처 변경(5.2 · 7.0), `ajax_template` 헤더 변경(8.1) — 이 저장소는 둘 다 쓰지 않는다 | 해당 없음 | — | `git grep get_template ajax_template` 결과 0 · W-REL 7.0 · W-81 | 확인 |

## 4. 프런트

| ID | 항목 | 판단 | 영향 기능 | 근거 | 확인 |
|---|---|---|---|---|---|
| G-30 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond — 정적 파일이라 Wagtail · Django 판과 **무관하게 그대로 돈다**. 다만 지원이 끝났다 | 올리기를 막지 않음 · 보안 · 유지보수 위험 | F-NAV-002 ☰ 메뉴(이 둘에 기댄다) | `templates/base.html:42-43` · `templates/includes/head.html:46-47` · S1 Playwright 확인(jQuery `1.12.4`, Bootstrap collapse 사용) | 확인 |
| G-31 | Bootstrap 3 CSS · FontAwesome 글꼴 아이콘 | 낮음(G-21을 풀 때 아이콘 방식이 바뀔 수 있다) | F-COMMON-004 · 전 화면 배치 | `static/css/bootstrap.min.css` · `templates/includes/footer.html` | 확인 |

## 5. 데이터

| ID | 항목 | 판단 | 영향 기능 | 근거 | 확인 |
|---|---|---|---|---|---|
| G-40 | **fixture `bakerydemo.json`** — 페이지 31건에 `locale` 필드가 없다(Wagtail 7.3부터 빠진 locale을 기본값으로 채워 주지 않는다). 또 `wagtailsearch.query` 3건 · `querydailyhits` 3건이 들어 있다(6.0에서 모델 이동). → 목표 판에서 `loaddata` · `load_initial_data`가 실패할 가능성이 높다 | **막음**(테스트 데이터 · 초기 데이터 적재) | S5 테스트 전부(테스트 DB를 fixture로 채운다면) | `base/fixtures/bakerydemo.json`(252건, `wagtailcore.locale` 0건) · `base/management/commands/load_initial_data.py:43` · W-REL 7.3 「Loading of fixtures containing models referencing Locale」 · 6.0 | 확인(형식) · 추측(실패 지점) |
| G-41 | 실제 DB 이관 — 2.16 → 8.1의 마이그레이션을 한 번에 적용한다: StreamField 7개 TextField → JSONField(저장값은 이미 JSON 글자), `wagtailsearch_query` → `search_promotions`, 그 밖의 코어 마이그레이션 | **깨짐 위험(높음)** · 되돌리기 어려움 | F-DATA-001 · F-API-001 · 본문이 있는 모든 화면 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` · DB 복사본 조회(`typeof(body)='text'`, JSON 글자) · W-REL 3.0 「use_json_field…」 · 5.0 · 6.0 | 확인(현재 형식) · 추측(이관 결과) |
| G-42 | 검색 색인 — 7.2에서 색인이 modelsearch로 옮겨졌다. 이관 뒤 `update_index`를 다시 돌려야 검색이 결과를 낸다 | 깨짐 위험(중) | F-SEARCH-001 · 003 | W-REL 7.2 · AGENTS.md §5 S9(W-SEARCH) | 추측 |
| G-43 | 사이트맵이 모든 locale의 페이지를 넣는다(8.1). 이 DB는 locale이 `en` 하나뿐이고 페이지 31개가 모두 그 locale이다 | 낮음 | F-COMMON-001(`<url>` 30개 유지 예상) | `settings/base.py:189-195`(I18N 켜짐, 언어 3개) · DB 복사본: `wagtailcore_locale` = `en` 1건, 페이지 31건 모두 locale 1 · W-81 「Sitemaps include pages from all locales」 | 확인(데이터) · 추측(결과) |
| G-44 | v2 API — 8.1에서는 「변경 없이 지원」, **8.2부터 지원 중단 경고, 9.0에서 Wagtail 밖 별도 패키지로 분리**. 대체는 v3 API(8.0 미리보기) | 위험(장래) — 8.1에서 돌면 그대로 둔다(`notes/decisions.md`) | F-API-001 · 002 | `bakerydemo/api.py` · W-81 「Upcoming deprecation of the v2 API」 | 확인 |
| G-45 | Images · Documents API의 비공개 컬렉션 노출 보안 수정(7.4 · 8.0) — 이 DB에는 비공개 컬렉션 제한이 없다 | 해당 없음 | F-API-002(`total_count` 37 유지) | DB 복사본: `wagtailcore_collectionviewrestriction` 0건 · W-REL 7.4 CVE-2026-44201 · 8.0 | 확인 |

## 6. 환경 · 테스트

| ID | 항목 | 판단 | 영향 | 근거 | 확인 |
|---|---|---|---|---|---|
| G-50 | 키트 Python 3.12.16 — SQLite 3.54.1, JSON1 사용 가능(Wagtail 3.0의 SQLite JSON1 요구 충족). setuptools 없음(G-04) | 해당 없음(JSON1) · G-04와 연결 | — | `..\.tools\python\cpython-3.12.16-*\python.exe`로 `sqlite3.sqlite_version`과 `json()` 실행 · W-REL 3.0 「SQLite now requires the JSON1 extension」 | 확인 |
| G-51 | 테스트가 0개 — 원본(2.16)과 목표(8.1) **양쪽에서 같은 데이터로** 돌 테스트 DB 준비 방법이 필요하다. fixture는 G-40 때문에 목표 판에서 그대로 쓸 수 없을 수 있다 | **막음**(S5 설계) | S3 · S5 | G-40 · AGENTS.md §2.4-5 | 추측 |

---

## 7. 기능별 위험 (`notes/keep.md` 26개)

| 기능 | 위험 | 관련 줄 |
|---|---|---|
| F-NAV-001 메뉴 링크 | 낮음 — 공통 막음만 풀리면 유지 | G-10 · G-11 · G-21 |
| F-NAV-002 ☰ 메뉴 | 낮음(판 올리기만으로는) · 프런트를 바꾸면 **높음** | G-30 |
| F-NAV-003 홈 블록 | 중 — 본문 StreamField 이관 | G-41 · G-24 |
| F-BLOG-001 · 002 · 003 · 004 | 낮음 — 라우팅 · 날짜 표기 유지 예상 | G-18 · G-15 |
| F-BLOG-005 블로그 글 | 중 — StreamField 본문 | G-41 · G-24 |
| F-BREAD-001 원산지 · 종류 | 낮음 | 공통 막음 |
| F-LOCATION-001 · 002 · 003 | 낮음 — 시각 판정 코드 변경 없음 | G-16 |
| F-SEARCH-001 · 003 검색 결과 | **높음** — 검색 엔진 교체 · 순위 · 색인 재생성 · Query 이동 | G-12 · G-14 · G-42 |
| F-SEARCH-002 안내 문구 | 중 — Query 이동 | G-12 |
| F-CONTACT-001 · 002 문의 화면 | 낮음 | G-25 |
| F-CONTACT-003 문의 저장 · 메일 | 중 — Django 6.0 email API | G-19 |
| F-API-001 · 002 | 중 — 8.1 변경 없음, 장래 지원 중단 · DB 이관 결과에 따라 id · 수 | G-44 · G-41 · G-45 |
| F-DATA-001 페이지 · 그림 수 | **높음** — 한 번에 하는 DB 이관 | G-41 |
| F-GALLERY-001 · F-COMMON-003 그림 | 낮음 — 썸네일 이름 · 품질만 바뀜 | G-23 · G-03 |
| F-COMMON-001 404 · 사이트맵 | 낮음 | G-43 |
| F-COMMON-002 About | 중 — StreamField 본문 | G-41 |
| F-COMMON-004 푸터 | **높음** — FontAwesome 패키지 교체 | G-04 · G-21 · G-31 |

> F-COMMON-004(푸터 — 저작권 글 · 아이콘 링크 셋)는 이번 분석에서 찾은 기존 기능이라 `notes/keep.md`에 더했다(「기존 기능이면 넣는다」 결정).
