"""GALLERY — 갤러리 화면 · 이미지."""
from tests.support import observe
from tests.support.base import BakeryTestCase, expected


class GalleryTest(BakeryTestCase):
    # 기능: 갤러리 화면에 머리 그림과, 제목이 붙은 그림 열한 장이 보인다 · F-GALLERY-001 · T-GALLERY-001-FUNC-001
    def test_f_gallery_001_captions(self):
        for url, want in expected("gallery"):
            with self.subTest(url=url):
                # Given: 예제 데이터(갤러리 컬렉션)
                # When: 유저가 갤러리를 연다
                got = observe.gallery(self.client, url)
                # Then: 제목 · 소개 · 그림 제목 순서 · 그림 수가 원본 그대로다
                self.assertEqual(got, want)
