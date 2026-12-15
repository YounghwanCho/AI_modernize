# 결정 기록

> 갱신: 2026-12-15 · 근거 커밋 e6ce35a
> 사용자의 판단을 `날짜 · 판단 · 까닭`으로 한 줄씩 적는다. 에이전트는 사용자의 말만 받아 적는다.

- 2026-12-15 · v2 API(`/api/v2/pages/`)는 8.1에서 돌면 그대로 두고, 「Upcoming deprecation of the v2 API」(Wagtail 8.1 릴리스 노트)를 S2 차이 분석의 위험 줄로 올린다 · 유지할 기능이고 8.1에서는 아직 동작한다
- 2026-12-15 · 목표 Django는 6.0(`Django>=6.0,<6.1`) · 공식 bakerydemo main과 같게 맞춘다
- 2026-12-15 · 목표 판으로 한 번에 올린다(Wagtail 공식의 「한 판씩」 절차를 따르지 않는다) · AGENTS.md C-06 유지
- 2026-12-15 · 공식 bakerydemo main은 막혔을 때 비교용으로만 쓴다 · 정답 코드를 베끼면 이관 과정의 의미가 줄어든다(AGENTS.md C-15)
- 2026-12-15 · 키트의 `upgrade-wagtail` 스킬은 쓰지 않고 AGENTS.md 규칙(C-03 · C-04)을 유지한다 · 단계마다 커밋 · 테스트 수정 지시가 규칙과 부딪힌다(AGENTS.md C-16)
- 2026-12-15 · 지킬 기능 체크리스트에는 request.md에 없더라도 원본에 있는 기존 기능을 모두 넣는다(`notes/keep.md` 24개) · 기존 기능이면 올린 뒤에도 그대로여야 한다
- 2026-12-15 · 권장 MCP(Playwright MCP)만 설치한다 — `@playwright/mcp@0.0.87` 판 고정, 프로젝트 범위 `.mcp.json` · Chrome DevTools · Context7 · GitHub MCP는 채택하지 않는다
- 2026-12-15 · PR-04 modeladmin은 (a) 외부 패키지 `wagtail-modeladmin`으로 바꾼다 · `notes/problems.md` 초안의 선택지 중
- 2026-12-15 · PR-05 FontAwesome은 (a) `wagtail-font-awesome-svg`로 바꾼다 · `notes/problems.md` 초안의 선택지 중
- 2026-12-15 · PR-06 테스트 데이터는 (a) 실제 DB의 복사본을 쓴다 · `notes/problems.md` 초안의 선택지 중
- 2026-12-15 · PR-11 jQuery · bootstrap.js 교체는 (a) 이번 범위에서 빼고 위험만 기록한다 · `notes/problems.md` 초안의 선택지 중
- 2026-12-15 · AGENTS.md §1.2의 「Pillow 9.5는 Python 3.12용 설치 파일이 없다」는 틀린 전제이지만, 작업에 문제가 없으면 표시만 하고 진행한다 · 묶음의 실제 원인은 Wagtail 2.16의 `Pillow<10` · `Django<4.1` 제약(`notes/gap.md` G-03)
- 2026-12-15 · `notes/problems.md` 초안(PR-01~PR-11)을 위 선택으로 확정한다
- 2026-12-15 · 테스트 러너(실제 DB 복사본)는 settings를 고치지 않고 명령 옵션 `--testrunner tests.support.runner.DbCopyRunner`으로 쓴다 · S3 초안의 (가)
- 2026-12-15 · 용어 사전(DOMAIN 10 · TYPE 4)을 AGENTS.md §3.4 초안 그대로 확정한다 → `notes/glossary.md`
- 2026-12-15 · ☰ 메뉴(F-NAV-002)는 테스트로 고정하지 않고 Playwright MCP 확인 기록으로 둔다
- 2026-12-15 · 현재까지의 하네스 · 기록 문서를 git에 커밋한다 · 사용자가 커밋을 맡김(C-04 예외, 이번 한 번)
- 2026-12-15 · `git commit` · `tag` · `push`는 권한 규칙에서 deny가 아니라 ask로 둔다 · 사용자가 맡긴 그 한 번만 진행할 수 있게
- 2026-12-15 · 기준점 태그 이름은 `baseline-tests` · S5 전 「테스트 없는 기능」은 ID 검사에서 위반 그대로 둔다(정직한 상태)
- 2026-12-15 · S5 테스트 데이터 출처는 고정 백업 `..\bakerydemodb.before`(SHA256 f44facd6…e013, 사용자가 직접 복사) · 기대값 추출과 뮤테이션(앱 코드 임시 수정 후 `git restore`) 승인
- 2026-12-15 · 훅 안내 문구 인코딩(UTF-8) 수정 승인
- 2026-12-15 · 기준점 뒤 예외 파일 `tests/test_ids.py` 작성 승인 · 공용 코드에 `tests/support/` · `harness/`를 더한다
