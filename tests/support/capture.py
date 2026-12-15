"""기대값 추출 — 원본(legacy-start + .venv)에서 **한 번만** 돌려 tests/expected/*.json 을 쓴다.

    set BAKERY_CAPTURE=1   (PowerShell: $env:BAKERY_CAPTURE="1")
    .\\.venv\\Scripts\\python.exe manage.py test tests.support.capture --testrunner tests.support.runner.DbCopyRunner

환경 변수가 없으면 건너뛴다. 기준점 태그(baseline-tests) 뒤에는 돌리지 않는다(AGENTS.md C-03).
입력(아래 CASES)이 곧 정답 데이터셋의 입력 줄이고, 출력은 observe.py 함수가 원본에서 낸 값이다.
사례를 늘리려면 CASES의 입력 목록에 한 줄을 더한다(기준점 전에만).
"""
import json
import os
import unittest

from django.db import transaction
from django.test import Client

from . import observe as o
from .base import EXPECTED_DIR, BakeryTestCase

MON = "2024-01-01"  # 월요일
SUN = "2024-01-07"  # 일요일


def _blog_posts(client):
    return [href for href, _ in o._match(o.Screen.links(o.screen(client.get("/blog/")).main), o.POST_HREF)]


def _bread_pages(client):
    return [href for href, _ in o.bread_cards(client, "/breads/")]


def _tags(client):
    return [text for _, text in o.blog_tag_buttons(client, "/blog/")]


def _contact_inputs(client):
    form = o.contact_form(client, "/contact-us/")[0]
    filled = {}
    for f in form["fields"]:
        if f["type"] == "email":
            filled[f["name"]] = "tester@example.com"
        elif f["choices"]:
            filled[f["name"]] = f["choices"][0]
        else:
            filled[f["name"]] = f"Test {f['label']}"
    return [{"url": "/contact-us/", "fields": filled}]


# 이름 → (기능 ID, 관측 함수, 입력 목록 또는 원본에서 입력을 읽는 함수)
CASES = {
    # NAV
    "nav_pages": ("F-NAV-001", o.page_heading,
                  ["/", "/breads/", "/locations/", "/blog/", "/gallery/", "/contact-us/", "/about/"]),
    "nav_menu": ("F-NAV-001", o.top_menu, ["/", "/blog/"]),
    "home_blocks": ("F-NAV-003", o.home_blocks, ["/"]),
    # BLOG
    "blog_order": ("F-BLOG-001", o.blog_titles, ["/blog/"]),
    "blog_tag_filter": ("F-BLOG-002", o.blog_tag, _tags),
    "blog_tag_links": ("F-BLOG-002", lambda c, href: o.redirect_of(c, href),
                       lambda c: [h for h, _ in o.blog_tag_buttons(c, "/blog/")]),
    "blog_missing_tag": ("F-BLOG-003", o.blog_missing_tag,
                         ["/blog/tags/no-such-tag/", "/blog/tags/", "/blog/tags/Yeast/"]),
    "blog_card_dates": ("F-BLOG-004", o.blog_card_dates, ["/blog/"]),
    "blog_post": ("F-BLOG-005", o.page_body, _blog_posts),
    # BREAD
    "bread_list": ("F-BREAD-001", o.bread_cards, ["/breads/"]),
    "bread_page": ("F-BREAD-001", o.page_body, _bread_pages),
    # LOCATION
    "location_hours": ("F-LOCATION-001", o.location_hours, o.location_links),
    "location_open": ("F-LOCATION-002", o.location_open_at, [f"{MON}T10:00", f"{MON}T03:00", f"{SUN}T12:00"]),
    "location_open_boundary": ("F-LOCATION-002", o.location_open_at, [f"{MON}T18:00", f"{MON}T18:01"]),
    "location_list": ("F-LOCATION-003", o.location_list, ["/locations/"]),
    # SEARCH
    "search_results": ("F-SEARCH-001", o.search,
                       ["/search/?q=bread", "/search/?q=sourdough", "/search/?q=Hofn", "/search/?q=yeast"]),
    "search_empty": ("F-SEARCH-002", o.search, ["/search/", "/search/?q=zzzznothing"]),
    "search_header_form": ("F-SEARCH-003", o.header_search_form, ["/", "/blog/"]),
    "search_header_submit": ("F-SEARCH-003", o.header_search_submit, ["bread"]),
    # CONTACT
    "contact_form": ("F-CONTACT-001", o.contact_form, ["/contact-us/"]),
    "contact_submit": ("F-CONTACT-001", o.contact_submit, _contact_inputs),
    "contact_empty": ("F-CONTACT-002", o.contact_submit, [{"url": "/contact-us/", "fields": {}}]),
    # API
    "api_pages": ("F-API-001", o.api_get,
                  ["/api/v2/pages/", "/api/v2/pages/?offset=20", "/api/v2/pages/60/", "/api/v2/pages/34/",
                   "/api/v2/pages/64/", "/api/v2/pages/?type=blog.BlogPage", "/api/v2/pages/?type=breads.BreadPage",
                   "/api/v2/pages/?type=locations.LocationPage", "/api/v2/pages/?type=base.HomePage"]),
    "api_limit": ("F-API-001", o.api_get, ["/api/v2/pages/?limit=50", "/api/v2/pages/?limit=20"]),
    "api_media": ("F-API-002", o.api_get,
                  ["/api/v2/images/", "/api/v2/images/?offset=20", "/api/v2/documents/"]),
    # DATA
    "data_counts": ("F-DATA-001", o.data_counts, ["db"]),
    # GALLERY · COMMON
    "gallery": ("F-GALLERY-001", o.gallery, ["/gallery/"]),
    "common_status": ("F-COMMON-001", o.status_of, ["/no-such-page/", "/sitemap.xml"]),
    "sitemap": ("F-COMMON-001", o.sitemap, ["/sitemap.xml"]),
    "about": ("F-COMMON-002", o.about, ["/about/"]),
    "page_images": ("F-COMMON-003", o.page_images, ["/", "/about/", "/gallery/"]),
    "footer": ("F-COMMON-004", o.footer, ["/", "/blog/", "/contact-us/"]),
}


@unittest.skipUnless(os.environ.get("BAKERY_CAPTURE") == "1", "기대값 추출은 BAKERY_CAPTURE=1 일 때만")
class CaptureExpected(BakeryTestCase):
    def test_capture(self):
        EXPECTED_DIR.mkdir(exist_ok=True)
        for name, (feature, fn, inputs) in CASES.items():
            if callable(inputs):
                inputs = inputs(Client())
            rows = []
            for value in inputs:
                with transaction.atomic():
                    output = fn(Client(), value)  # 사례마다 새 유저(세션)
                    transaction.set_rollback(True)  # 검색 기록 · 문의 저장을 남기지 않는다
                rows.append({"input": value, "output": output})
            doc = {"name": name, "feature": feature,
                   "source": "legacy-start + .venv (Wagtail 2.16.3 · Django 4.0.10) — tests/support/capture.py",
                   "rows": rows}
            path = EXPECTED_DIR / f"{name}.json"
            path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
            print(f"  {path.name}: {len(rows)}줄")
