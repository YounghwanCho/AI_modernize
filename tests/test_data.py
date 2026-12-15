"""DATA — DB의 페이지 · 이미지 수."""
from tests.support import observe
from tests.support.base import BakeryTestCase, expected


class DataTest(BakeryTestCase):
    # 기능: DB의 페이지와 이미지 수가 그대로다 · F-DATA-001 · T-DATA-001-FUNC-001
    def test_f_data_001_counts(self):
        for source, want in expected("data_counts"):
            with self.subTest(source=source):
                # Given: 고정 백업의 복사본(목표 판에서는 migrate까지 마친 것)
                # When: 저장된 페이지 · 이미지 · 문서를 센다
                got = observe.data_counts(self.client, source)
                # Then: 수와 페이지 종류별 수가 원본 그대로다
                self.assertEqual(got, want)
