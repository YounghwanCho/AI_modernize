"""LOCATION — 매장 · 영업시간 · 영업 상태 문구."""
from tests.support import observe
from tests.support.base import BakeryTestCase, expected


class LocationTest(BakeryTestCase):
    # 기능: 매장 화면에서 요일별 영업시간이 보인다 · F-LOCATION-001 · T-LOCATION-001-FUNC-001
    def test_f_location_001_opening_hours(self):
        for url, want in expected("location_hours"):
            with self.subTest(url=url):
                # Given: 예제 데이터(매장 6개)
                # When: 유저가 매장 화면을 연다
                got = observe.location_hours(self.client, url)
                # Then: 요일별 영업시간 줄이 원본 표기 그대로다
                self.assertEqual(got["hours"], want["hours"])

    # 기능: 매장 화면에서 요일별 영업시간이 보인다 · F-LOCATION-001 · T-LOCATION-001-REG-001
    def test_f_location_001_slug_title_mismatch(self):
        for url, want in expected("location_hours"):
            with self.subTest(url=url):
                # Given: 예제 데이터
                # When: 유저가 매장 주소를 연다
                got = observe.location_hours(self.client, url)
                # Then: 그 주소에서 원본과 같은 매장 이름이 보인다
                # 원본 동작(버그 의심): 이름과 주소가 어긋난다 — Hof=/new-york/, Vik=/london/, Selfoss=/wellington/
                self.assertEqual([got["status"], got["h1"]], [want["status"], want["h1"]])

    # 기능: 매장 화면에 지금 영업 중인지 문구가 보인다 · F-LOCATION-002 · T-LOCATION-002-FUNC-001
    def test_f_location_002_open_status(self):
        for when, want in expected("location_open"):
            with self.subTest(when=when):
                # Given: 서버 시각을 그 시각으로 고정(observe.location_open_at → frozen_time)
                # When: 유저가 매장 화면들을 연다
                got = observe.location_open_at(self.client, when)
                # Then: 매장마다 영업 중 / 닫힘 문구가 원본 그대로다
                self.assertEqual(got, want)

    # 기능: 매장 화면에 지금 영업 중인지 문구가 보인다 · F-LOCATION-002 · T-LOCATION-002-REG-001
    def test_f_location_002_closing_time_inclusive(self):
        for when, want in expected("location_open_boundary"):
            with self.subTest(when=when):
                # Given: 닫는 시각 정각과 1분 뒤로 시각을 고정
                # When: 유저가 매장 화면들을 연다
                got = observe.location_open_at(self.client, when)
                # Then: 원본처럼 정각에는 영업 중, 1분 뒤에는 닫힘
                # 원본 동작(버그 의심): 닫는 시각 정각도 영업 중으로 보고, 시간대 없이 서버 로컬 시각으로 판정한다
                self.assertEqual(got, want)

    # 기능: 매장 목록에 매장 이름과 주소가 이름순으로 보인다 · F-LOCATION-003 · T-LOCATION-003-FUNC-001
    def test_f_location_003_list(self):
        for url, want in expected("location_list"):
            with self.subTest(url=url):
                # Given: 예제 데이터
                # When: 유저가 매장 목록을 연다
                got = observe.location_list(self.client, url)
                # Then: 매장 링크(이름)와 주소가 원본 순서 그대로다
                self.assertEqual(got, want)
