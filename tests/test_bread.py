"""BREAD — 빵 목록 · 원산지 · 종류."""
from tests.support import observe
from tests.support.base import BakeryTestCase, expected


class BreadTest(BakeryTestCase):
    # 기능: 빵 목록과 빵 화면에서 빵마다 원산지(Origin)와 종류(Type)가 보인다 · F-BREAD-001 · T-BREAD-001-FUNC-001
    def test_f_bread_001_origin_and_type(self):
        for url, want in expected("bread_list"):
            with self.subTest(list=url):
                # Given: 예제 데이터(빵 11개)
                # When: 유저가 빵 목록을 연다
                got = observe.bread_cards(self.client, url)
                # Then: 빵마다 이름 · Origin · Type 줄이 원본 순서 그대로다
                self.assertEqual(got, want)
        for url, want in expected("bread_page"):
            with self.subTest(page=url):
                # When: 유저가 빵 화면을 연다
                got = observe.page_body(self.client, url)
                # Then: 제목 · 본문 · Origin · Type이 원본 그대로다
                self.assertEqual(got, want)
