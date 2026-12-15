# 검증 기준 (CONTRACT)

> 갱신: 2026-12-15 · 근거 커밋 66e6aab
> 이 이관이 「끝났다」고 말할 수 있는 기준 한 장. 내용은 각 단일 출처를 가리키기만 한다(AGENTS.md §2.3 「한 사실은 한 파일에」).

## 1. 목표
| 항목 | 지금 | 목표 | 출처 |
|---|---|---|---|
| Wagtail | 2.16.3 | `wagtail>=8.1,<8.2` | AGENTS.md §1.3 |
| Django | 4.0.10 | `Django>=6.0,<6.1` | AGENTS.md §1.3 · `notes/decisions.md` |
| Python | 3.10.22 (`.venv`) | 3.12 (`.venv312`) | AGENTS.md §0 |
| 방식 | — | 한 번에 올린다 | AGENTS.md C-06 |

## 2. 유지할 기능
- `notes/keep.md`의 기능 **26개**(F-NAV · BLOG · BREAD · LOCATION · SEARCH · CONTACT · GALLERY · API · DATA · COMMON). 이 수는 줄지 않는다.
- 기대값은 원본(`legacy-start` + `.venv`)이 실제로 낸 출력이다(`tests/expected/`, 기준점 태그 `baseline-tests` 뒤 수정 금지).
- 풀 문제와 고른 길: `notes/problems.md`(PR-01 ~ PR-11, 확정).

## 3. 완료 조건 — 모두 참이어야 끝이다
| # | 조건 | 확인 명령 · 문서 |
|---|---|---|
| 1 | 목표 판으로 돈다 | `.\.venv312\Scripts\python.exe -m pip show wagtail django` · `.\.venv312\Scripts\python.exe --version` · `manage.py check` |
| 2 | 유저 기능이 그대로다 | `.\.venv312\Scripts\python.exe manage.py test --testrunner tests.support.runner.DbCopyRunner` 전부 통과, 테스트 수가 `baseline-tests` 때보다 줄지 않음 · F-NAV-002는 Playwright MCP 확인 기록(`notes/glossary.md` §3) |
| 3 | API 응답 · DB 데이터가 그대로다 | 같은 테스트(F-API · F-DATA) · 페이지 31 · 이미지 37 수 비교(`notes/report.md`) |
| 4 | ID · 매핑이 맞다 | `.\.venv\Scripts\python.exe harness\check_ids.py` 종료 코드 0 |
| 5 | 기준점과 결과가 커밋되어 있다 | `git log --oneline` · `git status` (커밋 · 태그는 사용자) |

## 4. 변경 범위
| 바꿔도 되는 것 | 바꾸지 않는 것 |
|---|---|
| 승인된 계획의 앱 코드 · 템플릿 · static (`bakerydemo/`), `requirements/` | `.venv` · `legacy-start` · `..\setup\` · `..\.tools\` |
| `.venv312`(새로 만듦, 승인 후) | `baseline-tests` 뒤의 `tests/` · `tests/expected/` (예외: `tests/test_ids.py`, 묻고) |
| 실제 DB — `..\bakerydemodb.before` 백업 뒤, 승인 후 | `/admin/` 화면 동작, Docker · Vagrant · Heroku 설정(C-12) |
| `notes/` | 프런트 JS 교체(jQuery · bootstrap.js) — PR-11 (a) 범위 밖 |

## 5. 기계로 지키는 것 (S4 하네스)
| 규칙 | 장치 |
|---|---|
| C-03 기준점 뒤 테스트 · 기대값 수정 금지 | `.claude/hooks/guard.py` — `baseline-tests` 태그가 있으면 `tests/` 편집을 막는다(exit 2) |
| C-04 커밋 · 태그 · push는 사용자 | `.claude/settings.json` ask, 되돌릴 수 없는 git 조작은 deny |
| C-05 원본 환경 · 키트 · DB 보호, 설치 · DB 이관은 매번 묻기 | `.claude/settings.json` deny · ask |
| §3.5 ID · 매핑 | `harness/check_ids.py` |
> 권한 규칙은 보안 경계가 아니다(code.claude.com/docs/en/permissions — 셸 우회 가능). 장치가 막지 못하는 길은 AGENTS.md 규칙(C-10 등)이 지킨다.
