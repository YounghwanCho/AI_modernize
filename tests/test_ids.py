"""ID · 매핑 검사 테스트 — harness/check_ids.py 를 테스트 실행에 묶는다 (AGENTS.md §3.5).

기능 테스트가 아니라 하네스 검사라 기능 ID를 붙이지 않는다. 그래서 `test_` 메서드 대신
unittest 기본 메서드 `runTest`를 쓴다(check_ids.py는 `test_`로 시작하는 메서드만 기능 테스트로 본다).
기준점 뒤에도 사용자에게 묻고 고칠 수 있는 예외 파일이다(AGENTS.md §3.2).
"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_checker():
    spec = importlib.util.spec_from_file_location("check_ids", ROOT / "harness" / "check_ids.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class IdRulesTest(unittest.TestCase):
    """keep.md · 테스트 주석 · FEATURE_MAP.md 의 ID가 규칙대로이고 서로 맞는다."""

    maxDiff = None

    def runTest(self):
        violations = _load_checker().Checker(ROOT).run()
        self.assertEqual([f"{p}:{line} — {kind} — {ident}" for p, line, kind, ident in violations], [])
