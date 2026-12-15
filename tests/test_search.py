"""SEARCH — 사이트 검색."""
import re

from tests.support import observe
from tests.support.base import BakeryTestCase, expected


def _sections(results):
    return sorted({re.match(r"^/([^/]+)/", href).group(1) for href, _ in results})


class SearchTest(BakeryTestCase):
    # 기능: 검색하면 맞는 글 · 빵 · 매장이 종류 이름과 함께 나온다 · F-SEARCH-001 · T-SEARCH-001-FUNC-001
    def test_f_search_001_results(self):
        for url, want in expected("search_results"):
            with self.subTest(url=url):
                # Given: 예제 데이터와 그 검색 색인
                # When: 유저가 검색어로 검색한다
                got = observe.search(self.client, url)
                # Then: 결과 줄(종류 이름 포함)과 결과 링크가 원본 순서 그대로다
                self.assertEqual(got, want)

    # 기능: 검색하면 맞는 글 · 빵 · 매장이 종류 이름과 함께 나온다 · F-SEARCH-001 · T-SEARCH-001-INT-001
    def test_f_search_001_spans_blog_bread_location(self):
        # Given: 예제 데이터
        rows = expected("search_results")
        # When: 유저가 정답 데이터셋의 검색어들로 검색한다
        got = [r for url, _ in rows for r in observe.search(self.client, url)["results"]]
        # Then: 한 검색 기능이 글 · 빵 · 매장 세 영역을 원본과 똑같이 함께 찾는다
        want = [r for _, out in rows for r in out["results"]]
        self.assertEqual(_sections(got), _sections(want))

    # 기능: 검색어가 없거나 결과가 없으면 안내 문구가 보인다 · F-SEARCH-002 · T-SEARCH-002-FUNC-001
    def test_f_search_002_empty_messages(self):
        for url, want in expected("search_empty"):
            with self.subTest(url=url):
                # Given: 예제 데이터
                # When: 유저가 빈 검색어 · 없는 말로 검색한다
                got = observe.search(self.client, url)
                # Then: 안내 문구가 원본 그대로다
                self.assertEqual(got, want)

    # 기능: 넓은 화면의 머리글 검색창에 검색어를 넣으면 검색 결과 화면이 뜬다 · F-SEARCH-003 · T-SEARCH-003-FUNC-001
    def test_f_search_003_header_search(self):
        for url, want in expected("search_header_form"):
            with self.subTest(form_on=url):
                # Given: 예제 데이터
                # When: 유저가 화면 머리글의 검색창을 본다
                got = observe.header_search_form(self.client, url)
                # Then: 검색창(주소 · 방식 · 칸 이름 · 안내 글자)이 원본 그대로다
                self.assertEqual(got, want)
        for query, want in expected("search_header_submit"):
            with self.subTest(query=query):
                # When: 유저가 머리글 검색창에 검색어를 넣고 보낸다
                got = observe.header_search_submit(self.client, query)
                # Then: 원본처럼 한 번 301을 거쳐 같은 결과가 뜬다
                # 원본 동작(버그 의심): 폼 주소에 끝 / 가 없어 늘 301을 거친다
                self.assertEqual(got, want)
