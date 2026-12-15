"""CONTACT — 문의 폼 · 감사 화면 · 제출 저장 · 메일."""
from tests.support import observe
from tests.support.base import BakeryTestCase, expected


class ContactTest(BakeryTestCase):
    # 기능: 문의 폼을 채워 보내면 감사 화면이 뜬다 · F-CONTACT-001 · T-CONTACT-001-FUNC-001
    def test_f_contact_001_thanks_page(self):
        for url, want in expected("contact_form"):
            with self.subTest(form=url):
                # Given: 예제 데이터의 문의 폼
                # When: 유저가 문의 화면을 연다
                got = observe.contact_form(self.client, url)
                # Then: 입력 칸(이름표 · 필수 · 고를 값)이 원본 그대로다
                self.assertEqual(got, want)
        for data, want in expected("contact_submit"):
            with self.subTest(submit=data["url"]):
                # When: 유저가 다섯 칸을 채워 보낸다
                got = observe.contact_submit(self.client, data)
                # Then: 감사 화면 글자가 원본 그대로다
                self.assertEqual([got["status"], got["lines"]], [want["status"], want["lines"]])

    # 기능: 문의 폼을 채워 보내면 감사 화면이 뜬다 · F-CONTACT-001 · F-CONTACT-003 · T-CONTACT-001-INT-001
    def test_f_contact_001_submit_shows_saves_and_mails(self):
        for data, want in expected("contact_submit"):
            with self.subTest(submit=data["url"]):
                # Given: 예제 데이터의 문의 폼
                # When: 유저가 문의를 한 번 보낸다
                got = observe.contact_submit(self.client, data)
                # Then: 한 동작으로 감사 화면 · 저장 +1 · 메일 1통이 모두 원본 그대로 일어난다
                self.assertEqual(got, want)

    # 기능: 빈 문의를 보내면 감사 화면 대신 필수 칸 오류가 보이고 저장되지 않는다 · F-CONTACT-002 · T-CONTACT-002-FUNC-001
    def test_f_contact_002_required_errors(self):
        for data, want in expected("contact_empty"):
            with self.subTest(submit=data["url"]):
                # Given: 예제 데이터의 문의 폼
                # When: 유저가 아무것도 채우지 않고 보낸다
                got = observe.contact_submit(self.client, data)
                # Then: 오류 화면 글자가 원본 그대로이고, 저장 · 메일이 없다
                self.assertEqual(got, want)

    # 기능: 보낸 문의가 저장되고 담당 주소로 메일이 간다 (화면에 바로 안 보이는 결과) · F-CONTACT-003 · T-CONTACT-003-FUNC-001
    def test_f_contact_003_saved_and_mailed(self):
        for data, want in expected("contact_submit"):
            with self.subTest(submit=data["url"]):
                # Given: 예제 데이터의 문의 폼
                # When: 유저가 다섯 칸을 채워 보낸다
                got = observe.contact_submit(self.client, data)
                # Then: 저장 수가 하나 늘고, 메일(받는 이 · 제목 · 본문)이 원본 그대로 간다
                self.assertEqual([got["saved"], got["mails"]], [want["saved"], want["mails"]])
