"""DbCopyRunner — 고정 백업 DB의 복사본으로 테스트한다 (notes/glossary.md §3).

    manage.py test --testrunner tests.support.runner.DbCopyRunner

1. 원본 DB(기본 `..\\bakerydemodb.before`, 환경 변수 BAKERY_TEST_SOURCE_DB로 바꿈)를
   SQLite backup API로 임시 파일에 복사한다(원본은 읽기 전용으로 연다).
2. 복사본에 `migrate`를 돌린다 — 원본 판에서는 할 일이 없고, 목표 판에서는 이관이 일어난다.
3. 테스트마다 TestCase 트랜잭션으로 격리되고, 끝나면 임시 파일을 지운다.
"""
import os
import sqlite3
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.db import connections
from django.test.runner import DiscoverRunner

ENV_SOURCE = "BAKERY_TEST_SOURCE_DB"


def source_db_path():
    configured = os.environ.get(ENV_SOURCE)
    if configured:
        return Path(configured).resolve()
    repo_root = Path(settings.BASE_DIR).resolve()  # settings/base.py:17 — BASE_DIR = 저장소 맨 위
    return (repo_root.parent / "bakerydemodb.before").resolve()


def copy_sqlite(src: Path, dst: Path):
    """실행 중인 서버가 원본을 쓰고 있어도 일관된 사본을 만든다."""
    source = sqlite3.connect(src.as_uri() + "?mode=ro", uri=True)
    target = sqlite3.connect(str(dst))
    try:
        source.backup(target)
    finally:
        target.close()
        source.close()


class DbCopyRunner(DiscoverRunner):
    def setup_databases(self, **kwargs):
        src = source_db_path()
        if not src.is_file():
            raise RuntimeError(
                f"테스트 원본 DB가 없습니다: {src} — "
                f"백업을 만들거나 {ENV_SOURCE} 환경 변수로 경로를 지정하세요(notes/glossary.md §3)."
            )
        fd, tmp = tempfile.mkstemp(prefix="bakery-test-", suffix=".sqlite3")
        os.close(fd)
        self._tmp_db = Path(tmp)
        copy_sqlite(src, self._tmp_db)

        conn = connections["default"]
        conn.close()
        conn.settings_dict["NAME"] = str(self._tmp_db)
        conn.settings_dict.setdefault("TEST", {})["NAME"] = str(self._tmp_db)
        call_command("migrate", verbosity=0, interactive=False)
        if self.verbosity >= 1:
            print(f"테스트 DB: {src} 의 복사본 {self._tmp_db}")
        return None

    def teardown_databases(self, old_config, **kwargs):
        for conn in connections.all():
            conn.close()
        tmp = getattr(self, "_tmp_db", None)
        if tmp is not None and tmp.exists():
            tmp.unlink()
