"""BLOG — 목록 순서 · 태그 · 글 · 저자."""
from tests.support import observe
from tests.support.base import BakeryTestCase, expected


class BlogTest(BakeryTestCase):
    # 기능: 블로그 목록은 발행일이 최신인 글부터 보인다 · F-BLOG-001 · T-BLOG-001-FUNC-001
    def test_f_blog_001_newest_first(self):
        for url, want in expected("blog_order"):
            with self.subTest(url=url):
                # Given: 예제 데이터(블로그 글 6개)
                # When: 유저가 블로그 목록을 연다
                got = observe.blog_titles(self.client, url)
                # Then: 글 제목이 원본 순서(발행일 최신순) 그대로다
                self.assertEqual(got, want)

    # 기능: 블로그에서 태그 단추를 누르면 그 태그의 글만 남는다 · F-BLOG-002 · T-BLOG-002-FUNC-001
    def test_f_blog_002_tag_filter(self):
        for tag, want in expected("blog_tag_filter"):
            with self.subTest(tag=tag):
                # Given: 예제 데이터
                # When: 유저가 태그 화면을 연다(bakerydemo/blog/models.py 의 tags route)
                got = observe.blog_tag(self.client, tag)
                # Then: 그 태그의 글 제목만, 원본 순서대로 보인다
                # 원본 동작(버그 의심): 태그 화면의 순서는 발행일순이 아니라 페이지 트리 순서다
                self.assertEqual(got, want)

    # 기능: 블로그에서 태그 단추를 누르면 그 태그의 글만 남는다 · F-BLOG-002 · T-BLOG-002-REG-001
    def test_f_blog_002_tag_link_redirects(self):
        rows = expected("blog_tag_links")
        # Given: 블로그 목록 화면
        # When: 유저가 태그 단추들을 본다
        shown = [href for href, _ in observe.blog_tag_buttons(self.client, "/blog/")]
        # Then: 단추 주소가 원본과 같다(끝 / 없음)
        self.assertEqual(shown, [href for href, _ in rows])
        for href, want in rows:
            with self.subTest(href=href):
                # When: 유저가 태그 단추를 누른다
                got = observe.redirect_of(self.client, href)
                # Then: 원본처럼 한 번 301로 끝 / 붙은 주소로 간다
                # 원본 동작(버그 의심): 태그 링크에 끝 / 가 없어 늘 301을 거친다
                self.assertEqual(got, want)

    # 기능: 없는 태그 주소를 열면 블로그 목록으로 돌아가고 안내 문구가 뜬다 · F-BLOG-003 · T-BLOG-003-FUNC-001
    def test_f_blog_003_missing_tag(self):
        for url, want in expected("blog_missing_tag"):
            with self.subTest(url=url):
                # Given: 예제 데이터에 없는 태그
                # When: 유저가 그 태그 주소를 연다
                got = observe.blog_missing_tag(self.client, url)
                # Then: 블로그 목록으로 돌아가고(302) 안내 문구가 원본 그대로 뜬다
                self.assertEqual(got, want)

    # 기능: 블로그 목록의 글마다 발행일과 글쓴이가 보인다 · F-BLOG-004 · T-BLOG-004-FUNC-001
    def test_f_blog_004_date_and_authors(self):
        for url, want in expected("blog_card_dates"):
            with self.subTest(url=url):
                # Given: 예제 데이터
                # When: 유저가 블로그 목록을 연다
                got = observe.blog_card_dates(self.client, url)
                # Then: 글마다 「발행일 by 글쓴이」 줄이 원본 표기 그대로다
                self.assertEqual(got, want)

    # 기능: 블로그 글 화면에 제목 · 부제 · 글쓴이 · 발행일 · 본문 · 태그가 보인다 · F-BLOG-005 · T-BLOG-005-FUNC-001
    def test_f_blog_005_post_page(self):
        for url, want in expected("blog_post"):
            with self.subTest(url=url):
                # Given: 예제 데이터
                # When: 유저가 블로그 글을 연다
                got = observe.page_body(self.client, url)
                # Then: 제목 · 본문 글자 줄 · 태그 링크가 원본 그대로다
                self.assertEqual(got, want)
