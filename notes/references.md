# 참조 선정 보고서 (S0) — 단계별 공식 문서 · MCP 추천

> 갱신: 2026-12-15 · 근거 커밋 e6ce35a · 탐색 시점 기준 Wagtail 최신 안정판 8.1.1(2026-12-07)
> 이 문서는 **추천만** 담는다. 적용(§5 매핑 · MCP 설치)은 사용자가 고른 뒤 지시하면 한다(AGENTS.md C-14).
> **적용 완료 2026-12-15** — 사용자 결정은 `notes/decisions.md`, 확정 매핑은 AGENTS.md §5. 이 문서와 §5가 다르면 §5를 따른다.

## 결론 (3줄)
1. 기준 문서는 **판이 고정된 공식 문서 셋**: Wagtail `docs.wagtail.org/en/v8.1/` · Django `docs.djangoproject.com/en/6.0/` · Python `docs.python.org/3.12/`. 단계마다 이 셋 안의 특정 쪽만 가리킨다.
2. MCP는 **Playwright MCP 하나를 필수 추천**한다. 화면 기능 확인(☰ 메뉴 포함)과 전후 화면 비교를 같은 방식으로 되풀이할 수 있다. 그 밖의 MCP는 선택 또는 비추천이다.
3. 판단이 필요한 위험이 둘 있다. ① Wagtail 8.1이 **v2 API의 지원 중단을 예고**했다(유지할 기능 `/api/v2/pages/`). ② 공식 bakerydemo main이 이미 8.1 · Django 6.0으로 올라가 있어 「정답 참조」로 쓸지 정해야 한다.

---

## 1. 공통 기준 문서 (모든 단계)

| 키 | 문서 | URL |
|---|---|---|
| W-UPG | Wagtail 「Upgrading Wagtail」 — 판 호환 표 · 올리는 절차 | https://docs.wagtail.org/en/v8.1/releases/upgrading.html |
| W-REL | Wagtail 릴리스 노트 목록(2.16 → 8.1 각 판의 「Upgrade considerations」) | https://docs.wagtail.org/en/v8.1/releases/index.html |
| W-81 | Wagtail 8.1 릴리스 노트 | https://docs.wagtail.org/en/v8.1/releases/8.1.html |
| W-LLM | Wagtail 문서 색인(LLM용, 쪽마다 `.html.md` 원문 링크) | https://docs.wagtail.org/en/v8.1/llms.txt |
| D-60 | Django 6.0 릴리스 노트 | https://docs.djangoproject.com/en/6.0/releases/6.0/ |
| D-DEP | Django 지원 중단 일정(판마다 없어진 기능) | https://docs.djangoproject.com/en/6.0/internals/deprecation/ |
| P-312 | Python 3.12 「What's New」(제거된 모듈 · 바뀐 동작) | https://docs.python.org/3.12/whatsnew/3.12.html |

- 확인한 사실: W-UPG 호환 표에서 **2.16 = Django 3.2/4.0 · Python 3.7~3.10**, **8.1 = Django 5.2/6.0/6.1 · Python 3.11~3.15**. LTS는 4.1 · 5.2 · 6.3 · 7.0 · 7.4다.
- URL 꼴은 `/en/v8.1/`이다. `/en/8.1/`은 404가 난다(직접 확인). `stable` · `latest`는 내용이 바뀌므로 쓰지 않는다.

---

## 2. 단계별 추천

### S1 체크리스트 설계
**참조: Playwright MCP, W-API(Wagtail API v2 사용법), 공식 bakerydemo 원본 코드(로컬 `legacy-start`)**
- **Playwright MCP** — 화면을 접근성 트리(글자 · 링크 · 단추)로 읽는다. 「유저가 하는 일 → 보이는 결과」를 사람과 같은 기준으로 확인할 수 있고, 창 폭을 좁혀 ☰ 메뉴도 확인할 수 있다.
- **W-API** `https://docs.wagtail.org/en/v8.1/advanced_topics/api/v2/usage.html` — `/api/v2/pages/`의 필드 · 필터 · 정렬 규칙. API 기능 줄을 「항목 이름과 값」 단위로 쪼개는 기준이 된다.
- 근거는 문서가 아니라 로컬 코드(`bakerydemo/urls.py` · `api.py` · 앱마다 `models.py`)다. 파일:줄로 댄다.

### S2 차이 분석 · 문제 선정
**참조: W-UPG, W-REL, D-60 · D-DEP, P-312, (도구) pip-audit**
- **W-UPG + W-REL** — 2.16에서 8.1 사이 각 판의 「Upgrade considerations」가 「올리기를 막는 것」의 공식 목록이다. 판마다 읽어 gap 표의 근거 URL로 단다.
  - 특히 볼 판: **3.0**(import 경로 변경 — `wagtail updatemodulepaths` codemod), StreamField JSON 저장 전환, **8.1**(Python 3.10 제거, v2 API 지원 중단 예고, sitemap이 모든 locale 포함, `ajax_template` 페이지 응답 변화).
- **D-60 · D-DEP** — Django 4.0에서 6.0 사이에 없어진 API를 판별로 찾는다. 6.0은 Python 3.12 이상이 필요하고, 이메일 API가 바뀌었다(문의 폼 메일과 관련).
- **P-312** — `distutils` 제거 등 3.10에서 3.12 사이에 바뀐 점.
- **pip-audit** `https://github.com/pypa/pip-audit` — 「취약점 100건 이상」을 명령 출력으로 재현하고, 올린 뒤 0건인지 확인하는 객관적 근거가 된다(MCP가 아니라 명령줄 도구, 설치 필요).

### S3 테스트 기준 설계
**참조: D-TEST, PY-UT, W-TEST**
- **D-TEST** `https://docs.djangoproject.com/en/6.0/topics/testing/tools/` — `TestCase` · 테스트 `Client` · fixture. 「외부 관측만 확인」(AGENTS.md §2.4)의 수단이다. 원본(Django 4.0)과 목표(6.0)에서 같은 API로 돈다.
- **PY-UT** `https://docs.python.org/3.12/library/unittest.html#distinguishing-test-iterations-using-subtests` · `https://docs.python.org/3.12/library/unittest.mock.html#patch` — `subTest` 매개변수화와 시각 고정. 새 패키지 없이 표준 라이브러리만으로 §2.4의 5 · 6번을 채운다.
- **W-TEST** `https://docs.wagtail.org/en/v8.1/advanced_topics/testing.html` — `WagtailPageTestCase` · `assertPageIsRenderable`. fixture를 쓸 때 treebeard 필드(`path` · `depth` · `numchild`)를 반드시 채워야 한다는 주의가 있다. 단 2.16에 없는 도우미가 있을 수 있어, **원본과 목표 양쪽에 있는 것만** 쓰는 기준이 필요하다.

### S4 하네스 구축
**참조: CC-MEM, CC-PERM, CC-SKILL, upgrade-wagtail 스킬(키트 `..\optional-skills\`)**
- **CC-MEM** `https://docs.claude.com/en/docs/claude-code/memory` — `CLAUDE.md`가 `@AGENTS.md`를 불러 읽는 방식과 그 범위.
- **CC-PERM** `https://docs.claude.com/en/docs/claude-code/settings` · `https://docs.claude.com/en/docs/claude-code/iam` — `.claude/settings.json`의 allow · ask · deny 문법. C-03 · C-04(기대값 · commit 막기)를 실제 deny 규칙으로 옮길 때 쓴다.
- **upgrade-wagtail** — Wagtail 코어 팀이 만든 판 올리기 절차 스킬(MIT, 키트에 고정본). 다만 「단계마다 커밋」「동작이 바뀌면 테스트를 고쳐라」는 C-03 · C-04와 **부딪힌다**. 가져온다면 이 두 줄을 이 저장소 규칙에 맞게 바꿔야 한다.
- CC-* URL은 판 고정판이 없다(추측: 쪽 주소가 바뀔 수 있음). 적용할 때 한 번 더 확인한다.

### S5 테스트 구축
**참조: D-TEST, W-TEST, PY-UT, Playwright MCP**
- 문서는 S3과 같다. 기대값을 원본 출력에서 뽑을 때는 D-TEST의 `Client`로 HTML · JSON을 받아 `tests/expected/`에 저장한다.
- **Playwright MCP** — ☰ 메뉴처럼 JS가 필요한 기능은 Django `Client`로 볼 수 없다. 테스트로 고정할지, 화면 확인 절차로 남길지 이 단계에서 정한다(추측: 테스트로 고정하려면 `playwright` 파이썬 패키지 설치가 추가로 필요하다).

### S6 기능-코드-테스트 매핑
**참조: 외부 문서 없음 — 로컬 근거만**
- 매핑의 근거는 `git diff --name-only` · `manage.py test <라벨>` 출력 · 코드 파일:줄이다. 외부 문서는 판단을 더하지 않는다. 탐색하지 않는 것이 맞다.
- D-TEST의 「테스트 라벨」(앱 · 모듈 · 클래스 · 메서드 단위 지정)만 선별 실행 명령의 기준으로 쓴다.

### S7 단계별 수정(이관)
**참조: W-UPG(절차), W-REL(판별 수정 목록), D-60, P-312, 공식 bakerydemo main(비교용 — 판단 필요), (도구) django-upgrade**
- **W-UPG 절차** — 공식 권장은 「feature 판을 하나씩」「경고를 먼저 해결(`-Wa`)」「Django · Python은 따로」다. 이 저장소의 「한 번에 올리기」(C-06)와 **다르다**. 한 번에 올리다 막히면 돌아갈 순서(LTS 4.1 → 5.2 → 6.3 → 7.0 → 7.4 → 8.1)의 근거로 쓴다.
- **공식 bakerydemo main** `https://github.com/wagtail/bakerydemo` — 같은 사이트를 Wagtail 8.1 · Django 6.0으로 이미 올린 공식 저장소다(`requirements/base.txt`: `wagtail>=8.1,<8.2` · `Django>=6.0,<6.1` · `wagtail-font-awesome-svg` · jQuery 없이 `js/main.js`). 바뀐 패키지 · 템플릿의 근거로 가장 강하다. 하지만 **베끼면 이관 과정을 건너뛰게 된다** — 쓸지, 어디까지 쓸지는 사용자가 정한다.
- **django-upgrade** `https://github.com/adamchainz/django-upgrade` — Django 판별 코드 변경을 기계적으로 적용하는 codemod. 같은 입력이면 같은 결과라 수작업 차이를 줄인다(설치 필요 · 선택).
- 프런트(jQuery · bootstrap.js 제거)는 공식 문서가 범위 밖이다. ☰ 메뉴 동작은 S1에서 고정한 기능으로 판정한다.

### S8 코드 리뷰
**참조: D-DEP, D-SEC, W-81, pip-audit, 키트 `code-review` · `requesting-code-review` 스킬**
- **D-DEP · W-81** — 리뷰 기준 「지원 중단 API를 새로 쓰지 않았나」. `-Wa` 테스트 출력과 맞춰 본다.
- **D-SEC** `https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/` — `manage.py check --deploy` 기준. `SECRET_KEY` 하드코딩 · `DEBUG` · `ALLOWED_HOSTS`를 리뷰 항목으로 만든다.
- **pip-audit** — 올린 뒤 알려진 취약점이 남지 않았는지 명령 출력으로 확인한다.
- 키트 스킬은 용어집 · 이슈 트래커가 있다고 가정한다(SOURCE.md). 쓸 때는 그 부분을 건너뛰게 해야 한다.

### S9 실제 DB 이관 · 전후 비교
**참조: W-UPG(DB 백업 · migrate 절차), W-SEARCH, D-MIG, Playwright MCP**
- **W-UPG** — 「DB를 백업 → `makemigrations` → `migrate`」 순서의 공식 근거.
- **W-SEARCH** `https://docs.wagtail.org/en/v8.1/topics/search/backends.html` — `update_index`(검색 색인 재생성). 올린 뒤 검색 기능(F-SEARCH)을 되살리는 단계다.
- **D-MIG** `https://docs.djangoproject.com/en/6.0/topics/migrations/` — 마이그레이션 충돌 · `--check` 판정.
- **Playwright MCP** — 원본(8040)과 목표 서버의 같은 화면을 같은 절차로 읽어 「화면이 같다」를 근거와 함께 비교한다.

---

## 3. MCP 판단 요약

| MCP | 추천 | 쓰는 단계 | 이유 | 비용 · 주의 |
|---|---|---|---|---|
| **Playwright MCP** (Microsoft, `@playwright/mcp`) | **필수 추천** | S1 · S5 · S9 | 접근성 트리로 화면을 읽어 확인이 일관되다. 창 폭을 바꿔 ☰ 메뉴를 확인할 수 있다 | Node 필요(설치됨 v26). `claude mcp add playwright npx @playwright/mcp@latest`. 브라우저를 처음 받을 때 내려받기가 있다 |
| Chrome DevTools MCP (Google) | 선택 | S7 | jQuery를 뺀 뒤 콘솔 JS 에러 · 네트워크 실패를 본다 | Playwright와 겹친다. 성능 도구는 CrUX로 URL을 보낼 수 있다(끄는 옵션 있음) |
| Context7 MCP (Upstash) | 비추천 | — | 판별 문서를 찾아 주지만 커뮤니티가 올린 색인이다. Wagtail 색인 여부는 확인하지 못했다 | 고정 URL(§1)과 다른 출처가 섞여 C-13의 「단일 기준」을 흐린다. W-LLM이 같은 일을 공식으로 한다 |
| GitHub MCP | 비추천 | — | `gh`가 이미 로그인되어 있어 같은 일을 한다 | 토큰을 하나 더 관리해야 하고, 이관 판단에 더하는 근거가 없다 |

---

## 4. 반드시 파악할 것

1. **v2 API 지원 중단 예고 (W-81 「Upcoming deprecation of the v2 API」)**
   - 왜: 유지할 기능 `/api/v2/pages/`가 8.1에서는 아직 돌지만, 다음 판에서 사라질 수 있다. 「API 응답이 그대로」는 8.1까지만 보장된다.
   - 확인: W-81의 그 절. S2 gap 표에 위험 줄로 올릴지 정한다.
2. **목표 Django 판이 6.0인지 6.1인지 정해지지 않았다**
   - 왜: 「Django 6」은 둘 다 해당하고, Wagtail 8.1은 5.2 · 6.0 · 6.1을 모두 지원한다. 공식 bakerydemo는 6.0을 쓴다. 참조 URL(`/en/6.0/` vs `/en/6.1/`)과 설치 판이 이 선택에 따라 달라진다.
   - 확인: W-UPG 호환 표. 정해지면 `notes/decisions.md`에 남긴다.
3. **공식 절차와 이 저장소 규칙이 다르다**
   - 왜: W-UPG는 「한 판씩」, AGENTS.md C-06은 「한 번에」다. 에이전트가 공식 문서를 근거로 한 판씩 올리자고 할 수 있다. 이것은 C-01에 따라 되물을 지점이다.
   - 확인: W-UPG 「Upgrade process」 절, AGENTS.md C-06.
4. **공식 bakerydemo main은 사실상 정답 코드다**
   - 왜: 근거로는 가장 강하지만, 그대로 가져오면 기능 고정 → 이관 → 비교 과정의 의미가 줄어든다. 또 원본과 다르게 바뀐 화면 · 데이터까지 딸려 올 수 있다.
   - 선택지: (a) 참조 금지 (b) 막혔을 때 비교용으로만 (c) 적극 참조.
5. **추측으로 남은 것**: Claude Code 문서 URL의 장기 고정성, Context7의 Wagtail 색인 여부, ☰ 메뉴 자동 테스트에 필요한 추가 패키지.

## 5. 사용자가 판단할 것
- MCP: Playwright MCP 설치 여부(추천), Chrome DevTools MCP 여부.
- 위 4번 bakerydemo main 참조 범위(a · b · c), 2번 Django 6.0 / 6.1.
- 다시 요청할 말: 「S<n>의 참조를 <기준>으로 다시 골라 줘」 또는 「<URL>은 빼고 다시 써 줘」.

## 출처 (이번 탐색에서 직접 열거나 검색으로 확인)
- Wagtail: [upgrading (v8.1)](https://docs.wagtail.org/en/v8.1/releases/upgrading.html) · [8.1 release notes](https://docs.wagtail.org/en/stable/releases/8.1.html) · [testing](https://docs.wagtail.org/en/stable/advanced_topics/testing.html) · [llms.txt](https://docs.wagtail.org/en/stable/llms.txt) · [release process](https://docs.wagtail.org/en/stable/releases/release_process.html) · [endoflife.date/wagtail](https://endoflife.date/wagtail)
- bakerydemo: [repo](https://github.com/wagtail/bakerydemo) · [requirements/base.txt](https://github.com/wagtail/bakerydemo/blob/main/requirements/base.txt) · [base.html](https://github.com/wagtail/bakerydemo/blob/main/bakerydemo/templates/base.html)
- Django: [6.0 release notes](https://docs.djangoproject.com/en/6.0/releases/6.0/) · [deprecation timeline](https://docs.djangoproject.com/en/6.0/internals/deprecation/)
- MCP · 도구: [Playwright MCP](https://playwright.dev/mcp/introduction) · [Chrome DevTools MCP](https://developer.chrome.com/blog/chrome-devtools-mcp) · [Context7](https://github.com/upstash/context7) · [GitHub MCP install guide](https://raw.githubusercontent.com/github/github-mcp-server/main/docs/installation-guides/install-claude.md) · [pip-audit](https://pypi.org/project/pip-audit/)
- 키트: `..\optional-skills\SOURCE.md` · `..\optional-skills\upgrade-wagtail\SKILL.md`
- 내용은 읽지 않고 열리는지(HTTP 200)만 확인한 URL(2026-12-15): W-REL · W-API · W-SEARCH · D-TEST · D-SEC · D-MIG · PY-UT · P-312 · CC-* · django-upgrade · pip-audit(GitHub). 내용 근거는 적용할 때 그 쪽을 읽고 단다
