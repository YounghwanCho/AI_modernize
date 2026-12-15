"""공통 기반 — BakeryTestCase · 기대값 읽기 · 시각 고정 (AGENTS.md §2.4-5)."""
import datetime as _dt
import json
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

from django.test import TestCase

EXPECTED_DIR = Path(__file__).resolve().parent.parent / "expected"
# 매장의 영업 판정이 읽는 시각 — bakerydemo/locations/models.py:1 `from datetime import datetime`
LOCATION_CLOCK = "bakerydemo.locations.models.datetime"


def expected(name):
    """tests/expected/<name>.json 의 정답 데이터셋 — [(입력, 원본 출력)] (한 줄 = subTest 한 행)."""
    data = json.loads((EXPECTED_DIR / f"{name}.json").read_text(encoding="utf-8"))
    return [(row["input"], row["output"]) for row in data["rows"]]


@contextmanager
def frozen_time(moment):
    """매장 영업 판정의 '지금'을 moment(naive datetime)로 고정한다 — 새 패키지 없이 mock.patch."""

    class FrozenDateTime(_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return moment if tz is None else moment.replace(tzinfo=tz)

    with mock.patch(LOCATION_CLOCK, FrozenDateTime):
        yield


class BakeryTestCase(TestCase):
    """모든 기능 테스트의 기반. 데이터는 DbCopyRunner가 고정 백업의 복사본으로 준비하고,
    테스트마다 트랜잭션으로 되돌려진다(검색 기록 · 문의 저장이 다음 테스트에 남지 않음)."""

    maxDiff = None
