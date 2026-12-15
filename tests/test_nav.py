"""NAV — 홈 · 위 메뉴 · 화면 열림. (☰ 모바일 메뉴 F-NAV-002는 Playwright 기록 — notes/glossary.md §4)"""
from tests.support import observe
from tests.support.base import BakeryTestCase, expected


class NavTest(BakeryTestCase):
    # 기능: 홈과 위 메뉴의 링크를 누르면 그 화면이 열린다 · F-NAV-001 · T-NAV-001-FUNC-001
    def test_f_nav_001_menu_opens_pages(self):
        for url, want in expected("nav_menu"):
            with self.subTest(menu_on=url):
                # Given: 예제 데이터(DbCopyRunner가 고정 백업의 복사본을 준비)
                # When: 유저가 화면을 열고 위 메뉴를 본다
                got = observe.top_menu(self.client, url)
                # Then: 메뉴 링크(주소 · 글자)가 원본 순서 그대로다
                self.assertEqual(got, want)
        for url, want in expected("nav_pages"):
            with self.subTest(page=url):
                # When: 유저가 메뉴의 화면을 연다
                got = observe.page_heading(self.client, url)
                # Then: 원본과 같은 상태 코드와 제목
                self.assertEqual(got, want)

    # 기능: 홈 화면에 소개와 빵 · 매장 · 블로그 묶음이 보이고, 누르면 그 화면으로 간다 · F-NAV-003 · T-NAV-003-FUNC-001
    def test_f_nav_003_home_blocks(self):
        for url, want in expected("home_blocks"):
            with self.subTest(url=url):
                # Given: 예제 데이터
                # When: 유저가 홈을 연다
                got = observe.home_blocks(self.client, url)
                # Then: 제목 묶음과 링크(주소 · 글자)가 원본 순서 그대로다
                # 원본 동작(버그 의심): 홈의 블로그 묶음은 발행일순이 아니라 페이지 트리 순서다
                self.assertEqual(got, want)
