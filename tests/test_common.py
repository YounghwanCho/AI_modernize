"""COMMON — 404 · 사이트맵 · About · 그림 · 푸터."""
from tests.support import observe
from tests.support.base import BakeryTestCase, expected


class CommonTest(BakeryTestCase):
    # 기능: 없는 주소는 404, 사이트맵에 공개 페이지가 모두 있다 · F-COMMON-001 · T-COMMON-001-FUNC-001
    def test_f_common_001_404_and_sitemap(self):
        for url, want in expected("common_status"):
            with self.subTest(status_of=url):
                # Given: 예제 데이터
                # When: 유저가 주소를 연다
                got = observe.status_of(self.client, url)
                # Then: 원본과 같은 상태 코드
                self.assertEqual(got, want)
        for url, want in expected("sitemap"):
            with self.subTest(sitemap=url):
                # When: 검색 엔진이 사이트맵을 읽는다
                got = observe.sitemap(self.client, url)
                # Then: 공개 페이지 주소 목록이 원본 그대로다
                self.assertEqual(got, want)

    # 기능: About 화면에 소개 글과 그림이 보인다 · F-COMMON-002 · T-COMMON-002-FUNC-001
    def test_f_common_002_about(self):
        for url, want in expected("about"):
            with self.subTest(url=url):
                # Given: 예제 데이터
                # When: 유저가 About을 연다
                got = observe.about(self.client, url)
                # Then: 제목 · 본문 글자 줄 · 그림 대체 글자가 원본 그대로다
                self.assertEqual(got, want)

    # 기능: 화면의 그림이 모두 뜬다 · F-COMMON-003 · T-COMMON-003-FUNC-001
    def test_f_common_003_images_present(self):
        for url, want in expected("page_images"):
            with self.subTest(url=url):
                # Given: 예제 데이터와 media 파일
                # When: 유저가 화면을 연다
                got = observe.page_images(self.client, url)
                # Then: 그림 수가 원본과 같고, 그림마다 파일이 실제로 있다(썸네일 이름은 판마다 달라 비교하지 않는다)
                self.assertEqual([got["count"], got["media_count"]], [want["count"], want["media_count"]])
                missing = [src for src in got["srcs"] if src.startswith("/media/") and not observe.media_file_exists(src)]
                self.assertEqual(missing, [])

    # 기능: 모든 화면 아래에 저작권 글과 아이콘 링크 셋이 보인다 · F-COMMON-004 · T-COMMON-004-FUNC-001
    def test_f_common_004_footer(self):
        for url, want in expected("footer"):
            with self.subTest(url=url):
                # Given: 예제 데이터(푸터 글 snippet)
                # When: 유저가 화면 아래를 본다
                got = observe.footer(self.client, url)
                # Then: 저작권 글과 아이콘 링크 셋(주소 · 순서)이 원본 그대로다
                self.assertEqual(got, want)
