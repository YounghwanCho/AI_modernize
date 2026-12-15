"""PreToolUse 훅 — 기준점 뒤 테스트 · 기대값 수정 금지 (AGENTS.md C-03 · §3.2).

기준점 태그 `baseline-tests`가 있으면 `tests/` 아래 파일을 고치는 편집 도구 호출을 막는다(exit 2).
예외: `tests/test_ids.py`(ID 검사 테스트 — 사용자에게 묻고 고친다, §3.2).
태그 확인에 실패하면 `tests/` 편집은 막는 쪽으로 둔다(fail closed).
표준 라이브러리만 쓴다.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

BASELINE_TAG = "baseline-tests"
PROTECTED = "tests"
EXEMPT = {"tests/test_ids.py"}


def block(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def main():
    # Windows 콘솔 기본 코드 페이지(cp949)로 내보내면 Claude Code 화면에서 한글이 깨진다
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0  # 입력을 읽지 못하면 판단하지 않는다(권한 규칙이 그대로 적용된다)
    tool_input = data.get("tool_input") or {}
    target = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not target:
        return 0

    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".").resolve()
    path = Path(target)
    if not path.is_absolute():
        path = Path(data.get("cwd") or root) / path
    try:
        rel = path.resolve().relative_to(root).as_posix()
    except ValueError:
        return 0  # 저장소 밖 — 이 훅의 대상이 아니다
    if not (rel == PROTECTED or rel.startswith(PROTECTED + "/")) or rel in EXEMPT:
        return 0

    try:
        out = subprocess.run(
            ["git", "-C", str(root), "tag", "-l", BASELINE_TAG],
            capture_output=True, text=True, timeout=10,
        )
        tagged = out.returncode == 0 and out.stdout.strip() == BASELINE_TAG
        failed = out.returncode != 0
    except (OSError, subprocess.SubprocessError):
        tagged, failed = False, True

    if failed:
        block(f"[guard] 기준점 태그 `{BASELINE_TAG}` 확인에 실패해 `{rel}` 편집을 막았습니다. "
              "git 상태를 확인하고 사용자에게 보고하세요(AGENTS.md C-03).")
    if tagged:
        block(f"[guard] 기준점 태그 `{BASELINE_TAG}` 뒤에는 `{rel}`을 고치지 않습니다(AGENTS.md C-03). "
              "테스트가 실패하면 고치지 말고 멈춰 원인을 사용자에게 보고하세요.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
