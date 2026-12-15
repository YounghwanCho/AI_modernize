"""ID · 매핑 자동 검사 (AGENTS.md §3.3 · §3.5).

위반마다 `파일:줄 — 위반 종류 — ID`를 출력하고, 하나라도 있으면 종료 코드 1.
표준 라이브러리만 쓴다(원본 .venv · 목표 .venv312 양쪽에서 돈다).

사용: python harness/check_ids.py [--root 저장소경로]
"""
import argparse
import ast
import re
import sys
from pathlib import Path

FEATURE_RE = re.compile(r"^F-[A-Z]+-\d{3}$")
TEST_RE = re.compile(r"^T-[A-Z]+-\d{3}-(FUNC|INT|REG|PERF)-\d{3}$")
# 형식이 틀린 것까지 잡도록 느슨하게 찾은 뒤 위의 정규식으로 판정한다
TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_-])([FT]-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)+)")
KEEP_DEF_RE = re.compile(r"^- (?:\*\*)?([FT]-[A-Za-z0-9-]+?)(?:\*\*)?\s")
BACKTICK_RE = re.compile(r"`([^`]+)`")

# 보고 순서를 고정하려고 위반 종류에 번호를 둔다
FORMAT = "형식 위반"
UNKNOWN_DOMAIN = "사전에 없는 DOMAIN"
UNKNOWN_TYPE = "사전에 없는 TYPE"
DUPLICATE = "ID 중복"
RETIRED = "폐기된 ID 재사용"
NO_COMMENT = "주석 없는 테스트 메서드"
NO_FEATURE_IN_TEST = "기능 ID가 없는 테스트"
NO_TEST_ID = "테스트 ID가 없는 테스트"
PREFIX_MISMATCH = "테스트 ID 앞부분이 주석의 기능 ID와 다름"
FEATURE_WITHOUT_TEST = "테스트 없는 기능 ID"
BROKEN_FEATURE = "끊어진 참조: keep.md에 없는 기능 ID"
BROKEN_PATH = "끊어진 참조: 매핑의 소스 파일 없음"
BROKEN_LABEL = "끊어진 참조: 매핑의 테스트 라벨 없음"
NO_MAP = "매핑 파일 없음"
SYNC = "동기화 위반"


class Checker:
    def __init__(self, root: Path):
        self.root = root
        self.violations = []  # (파일, 줄, 종류, ID)

    def add(self, path, line, kind, ident):
        self.violations.append((self.rel(path), line, kind, ident))

    def rel(self, path):
        try:
            return Path(path).relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    def read(self, rel):
        p = self.root / rel
        return p, (p.read_text(encoding="utf-8").splitlines() if p.exists() else None)

    # ---- 사전 · 폐기 목록 ----
    def load_glossary(self):
        path, lines = self.read("notes/glossary.md")
        domains, types, exempt = set(), set(), set()
        if lines is None:
            self.add(path, 0, "용어 사전 파일 없음", "-")
            return domains, types, exempt
        section = None
        for line in lines:
            if line.startswith("## 1."):
                section = domains
            elif line.startswith("## 2."):
                section = types
            elif line.startswith("## 4."):
                section = exempt  # 테스트로 고정하지 않는 기능(사용자 결정)
            elif line.startswith("## "):
                section = None
            elif section is not None and line.startswith("| `"):
                m = re.match(r"\|\s*`([A-Z]+|F-[A-Z]+-\d{3})`", line)
                if m:
                    section.add(m.group(1))
        return domains, types, exempt

    def load_retired(self):
        path, lines = self.read("notes/id-registry.md")
        retired = {}
        if lines is None:
            return retired  # S6 전에는 없다 — 폐기 목록이 비어 있는 것과 같다
        in_retired = False
        for no, line in enumerate(lines, 1):
            if line.startswith("#"):
                in_retired = "폐기" in line
            elif in_retired:
                for tok in TOKEN_RE.findall(line):
                    retired[tok] = (path, no)
        return retired

    # ---- 세 곳에서 ID 모으기 ----
    def collect_keep(self):
        path, lines = self.read("notes/keep.md")
        defs = []  # (ID, 줄)
        if lines is None:
            self.add(path, 0, "체크리스트 파일 없음", "-")
            return path, defs
        for no, line in enumerate(lines, 1):
            m = KEEP_DEF_RE.match(line)
            if m:
                defs.append((m.group(1), no))
        return path, defs

    def collect_tests(self):
        """tests/test_*.py 의 test_ 메서드마다 바로 위 주석 묶음에서 ID를 읽는다."""
        tests = []  # dict(path, line, name, features, test_ids)
        tdir = self.root / "tests"
        if not tdir.is_dir():
            return tests
        for path in sorted(tdir.glob("test_*.py")):
            src = path.read_text(encoding="utf-8")
            lines = src.splitlines()
            tree = ast.parse(src, filename=str(path))
            for node in ast.walk(tree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if not node.name.startswith("test_"):
                    continue
                first = min([node.lineno] + [d.lineno for d in node.decorator_list])
                comment = []
                i = first - 2  # def(또는 데코레이터) 바로 윗줄, 0부터 센 번호
                while i >= 0 and lines[i].strip().startswith("#"):
                    comment.insert(0, lines[i])
                    i -= 1
                text = "\n".join(comment)
                tokens = TOKEN_RE.findall(text)
                tests.append({
                    "path": path,
                    "line": node.lineno,
                    "name": node.name,
                    "has_comment": bool(comment),
                    "features": [t for t in tokens if t.startswith("F-")],
                    "test_ids": [t for t in tokens if t.startswith("T-")],
                })
        return tests

    def collect_map(self):
        path, lines = self.read("notes/FEATURE_MAP.md")
        rows = []  # dict(line, features, test_ids, paths, labels)
        if lines is None:
            self.add(path, 0, NO_MAP, "notes/FEATURE_MAP.md")
            return path, rows
        for no, line in enumerate(lines, 1):
            if not line.startswith("|"):
                continue
            tokens = TOKEN_RE.findall(line)
            feats = [t for t in tokens if t.startswith("F-")]
            if not feats:
                continue
            paths, labels = [], []
            for tick in BACKTICK_RE.findall(line):
                tick = tick.strip()
                if TOKEN_RE.fullmatch(tick):
                    continue
                if tick.startswith("tests."):
                    labels.append(tick)
                elif "/" in tick or re.search(r"\.(py|html|txt|json|js|css)$", tick):
                    paths.append(tick)
            rows.append({"line": no, "features": feats,
                         "test_ids": [t for t in tokens if t.startswith("T-")],
                         "paths": paths, "labels": labels})
        return path, rows

    # ---- 판정 ----
    def check_format(self, path, line, ident, domains, types):
        if ident.startswith("F-"):
            if not FEATURE_RE.match(ident):
                self.add(path, line, FORMAT, ident)
                return
        elif not TEST_RE.match(ident):
            self.add(path, line, FORMAT, ident)
            return
        parts = ident.split("-")
        if domains and parts[1] not in domains:
            self.add(path, line, UNKNOWN_DOMAIN, ident)
        if ident.startswith("T-") and types and parts[3] not in types:
            self.add(path, line, UNKNOWN_TYPE, ident)

    def label_exists(self, label):
        parts = label.split(".")
        # tests.test_blog[.Class[.method]]
        for cut in range(len(parts), 0, -1):
            mod = self.root.joinpath(*parts[:cut]).with_suffix(".py")
            pkg = self.root.joinpath(*parts[:cut], "__init__.py")
            target = mod if mod.exists() else (pkg if pkg.exists() else None)
            if target is None:
                continue
            rest = parts[cut:]
            if not rest:
                return True
            tree = ast.parse(target.read_text(encoding="utf-8"))
            scope = tree.body
            for name in rest:
                found = [n for n in scope if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                         and n.name == name]
                if not found:
                    return False
                scope = getattr(found[0], "body", [])
            return True
        return False

    def run(self):
        domains, types, exempt = self.load_glossary()
        retired = self.load_retired()
        keep_path, keep_defs = self.collect_keep()
        tests = self.collect_tests()
        map_path, map_rows = self.collect_map()
        map_exists = (self.root / "notes/FEATURE_MAP.md").exists()

        # 형식 · 사전
        for ident, no in keep_defs:
            self.check_format(keep_path, no, ident, domains, types)
            if ident.startswith("T-"):
                self.add(keep_path, no, "keep.md에 테스트 ID 정의", ident)
        for t in tests:
            for ident in t["features"] + t["test_ids"]:
                self.check_format(t["path"], t["line"], ident, domains, types)
        for r in map_rows:
            for ident in r["features"] + r["test_ids"]:
                self.check_format(map_path, r["line"], ident, domains, types)

        # 중복(정의는 keep.md의 기능, 테스트 메서드의 테스트 ID)
        seen = {}
        for ident, no in keep_defs:
            if ident in seen:
                self.add(keep_path, no, DUPLICATE, ident)
            seen[ident] = no
        seen_t = {}
        for t in tests:
            for ident in t["test_ids"]:
                if ident in seen_t:
                    self.add(t["path"], t["line"], DUPLICATE, ident)
                seen_t[ident] = t

        # 폐기 재사용
        used = [(keep_path, no, i) for i, no in keep_defs]
        used += [(t["path"], t["line"], i) for t in tests for i in t["features"] + t["test_ids"]]
        used += [(map_path, r["line"], i) for r in map_rows for i in r["features"] + r["test_ids"]]
        for path, no, ident in used:
            if ident in retired:
                self.add(path, no, RETIRED, ident)

        # 테스트 쪽 누락 · 앞부분 일치
        keep_set = {i for i, _ in keep_defs if i.startswith("F-")}
        for t in tests:
            where = (t["path"], t["line"])
            if not t["has_comment"]:
                self.add(*where, NO_COMMENT, t["name"])
                continue
            if not t["features"]:
                self.add(*where, NO_FEATURE_IN_TEST, t["name"])
            if not t["test_ids"]:
                self.add(*where, NO_TEST_ID, t["name"])
            feat_keys = {f[2:] for f in t["features"]}
            for tid in t["test_ids"]:
                if TEST_RE.match(tid) and "-".join(tid.split("-")[1:3]) not in feat_keys:
                    self.add(*where, PREFIX_MISMATCH, tid)
            for f in t["features"]:
                if f not in keep_set:
                    self.add(*where, BROKEN_FEATURE, f)

        # 매핑 쪽 끊어진 참조
        for r in map_rows:
            for f in r["features"]:
                if f not in keep_set:
                    self.add(map_path, r["line"], BROKEN_FEATURE, f)
            for p in r["paths"]:
                if not (self.root / p).exists():
                    self.add(map_path, r["line"], BROKEN_PATH, p)
            for lab in r["labels"]:
                if not self.label_exists(lab):
                    self.add(map_path, r["line"], BROKEN_LABEL, lab)

        # 테스트 없는 기능
        test_feats = {f for t in tests for f in t["features"]}
        keep_line = {i: no for i, no in keep_defs}
        for f in sorted(keep_set - test_feats - exempt):
            self.add(keep_path, keep_line[f], FEATURE_WITHOUT_TEST, f)

        # 동기화: keep.md · 테스트 주석 · FEATURE_MAP.md
        if map_exists:
            map_feats = {f for r in map_rows for f in r["features"]}
            for f in sorted(keep_set - map_feats):
                self.add(map_path, 0, SYNC + ": 매핑에 없음", f)
            test_tids = {i for t in tests for i in t["test_ids"]}
            map_tids = {i for r in map_rows for i in r["test_ids"]}
            for tid in sorted(test_tids - map_tids):
                self.add(map_path, 0, SYNC + ": 테스트에는 있고 매핑에 없음", tid)
            for tid in sorted(map_tids - test_tids):
                self.add(map_path, 0, SYNC + ": 매핑에는 있고 테스트에 없음", tid)

        return self.violations


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = ap.parse_args(argv)
    violations = Checker(args.root.resolve()).run()
    for path, line, kind, ident in violations:
        print(f"{path}:{line} — {kind} — {ident}")
    print(f"위반 {len(violations)}건" if violations else "위반 0건 — 통과")
    return 1 if violations else 0


if __name__ == "__main__":
    sys.exit(main())
