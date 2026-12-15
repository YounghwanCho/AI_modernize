"""API — /api/v2/pages/ · images · documents 응답."""
from tests.support import observe
from tests.support.base import BakeryTestCase, expected


class ApiTest(BakeryTestCase):
    # 기능: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 · F-API-001 · T-API-001-FUNC-001
    def test_f_api_001_pages(self):
        for url, want in expected("api_pages"):
            with self.subTest(url=url):
                # Given: 예제 데이터(공개 페이지 30개)
                # When: 외부 프로그램이 페이지 API를 부른다
                got = observe.api_get(self.client, url)
                # Then: 상태 코드와 JSON(항목 이름 · 값 · 순서)이 원본 그대로다
                self.assertEqual(got, want)

    # 기능: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 · F-API-001 · T-API-001-REG-001
    def test_f_api_001_limit_cap(self):
        for url, want in expected("api_limit"):
            with self.subTest(url=url):
                # Given: 예제 데이터
                # When: 외부 프로그램이 한 번에 20개보다 많이 달라고 한다
                got = observe.api_get(self.client, url)
                # Then: 원본처럼 21 이상은 400과 안내 문구, 20은 200
                self.assertEqual(got, want)

    # 기능: 이미지 · 문서 API가 열린다 · F-API-002 · T-API-002-FUNC-001
    def test_f_api_002_images_and_documents(self):
        for url, want in expected("api_media"):
            with self.subTest(url=url):
                # Given: 예제 데이터(이미지 37 · 문서 0)
                # When: 외부 프로그램이 이미지 · 문서 API를 부른다
                got = observe.api_get(self.client, url)
                # Then: 상태 코드와 JSON이 원본 그대로다
                self.assertEqual(got, want)
