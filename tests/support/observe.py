"""관측 — 유저처럼 요청하고(When) 보이는 결과만 꺼낸다(Then의 재료).

기대값 추출(capture.py)과 테스트가 **같은 함수**로 관측한다. 그래서 기대값 = 원본이 이 함수로 낸 출력이다.
함수마다 첫 인자는 Django 테스트 Client, 둘째는 정답 데이터셋 한 줄의 입력이다.
"""
import re
from datetime import datetime

from django.conf import settings
from django.core import mail

from .screen import Screen

POST_HREF = r"^/blog/[^/]+/$"
TAG_HREF = r"^/blog/tags/"
BREAD_HREF = r"^/breads/[^/]+/$"
LOCATION_HREF = r"^/locations/[^/]+/$"
RESULT_HREF = r"^/(blog|breads|locations)/[^/]+/$"


def screen(response):
    return Screen(response.content)


def _match(links, pattern):
    rx = re.compile(pattern)
    return [[href, text] for href, text in links if rx.search(href)]


# ---------------------------------------------------------------- NAV
def page_heading(client, url):
    r = client.get(url)
    return {"status": r.status_code, "h1": Screen.headings(screen(r).main, (1,))}


def top_menu(client, url):
    nav = screen(client.get(url)).region("navigation", "Primary site navigation")
    return [[href, text] for href, text in Screen.links(nav)]


def home_blocks(client, url):
    main = screen(client.get(url)).main
    return {"headings": Screen.headings(main), "links": [[h, t] for h, t in Screen.links(main)]}


# ---------------------------------------------------------------- BLOG
def blog_titles(client, url):
    cards = Screen.link_cards(screen(client.get(url)).main, POST_HREF)
    return [c["headings"][0] if c["headings"] else None for c in cards]


def blog_card_dates(client, url):
    cards = Screen.link_cards(screen(client.get(url)).main, POST_HREF)
    return [[c["headings"][0] if c["headings"] else None, c["lines"][-1] if c["lines"] else None] for c in cards]


def blog_tag_buttons(client, url):
    return _match(Screen.links(screen(client.get(url)).main), TAG_HREF)


def blog_tag(client, tag):
    r = client.get(f"/blog/tags/{tag}/")
    cards = Screen.link_cards(screen(r).main, POST_HREF)
    return {"status": r.status_code, "titles": [c["headings"][0] if c["headings"] else None for c in cards]}


def redirect_of(client, url):
    r = client.get(url)
    return {"status": r.status_code, "location": r.get("Location")}


def blog_missing_tag(client, url):
    first = client.get(url)
    landed = client.get(first["Location"], follow=True) if first.get("Location") else first
    return {"status": first.status_code, "location": first.get("Location"), "alerts": screen(landed).alerts()}


def page_body(client, url):
    """글 · 빵 · About 화면 — 제목들, 본문 글자 줄, 태그 링크."""
    r = client.get(url)
    main = screen(r).main
    return {"status": r.status_code, "headings": Screen.headings(main), "lines": main.segments(),
            "tag_links": _match(Screen.links(main), TAG_HREF)}


# ---------------------------------------------------------------- BREAD
def bread_cards(client, url):
    cards = Screen.link_cards(screen(client.get(url)).main, BREAD_HREF)
    return [[c["href"], c["lines"]] for c in cards]


# ---------------------------------------------------------------- LOCATION
def location_links(client):
    return [h for h, _ in _match(Screen.links(screen(client.get("/locations/")).main), LOCATION_HREF)]


def location_hours(client, url):
    r = client.get(url)
    main = screen(r).main
    return {"status": r.status_code, "h1": Screen.headings(main, (1,)), "hours": Screen.times(main)}


def location_status_line(client, url):
    """제목(h1) 바로 다음 글자 줄 — 영업 상태 문구."""
    main = screen(client.get(url)).main
    lines = main.segments()
    h1 = Screen.headings(main, (1,))
    if not h1 or h1[0] not in lines:
        return None
    i = lines.index(h1[0])
    return lines[i + 1] if i + 1 < len(lines) else None


def location_open_at(client, when):
    """when = "YYYY-MM-DDTHH:MM" — 그 시각으로 고정하고 매장마다 상태 문구."""
    from .base import frozen_time

    with frozen_time(datetime.fromisoformat(when)):
        return {url: location_status_line(client, url) for url in location_links(client)}


def location_list(client, url):
    main = screen(client.get(url)).main
    return {"links": _match(Screen.links(main), LOCATION_HREF), "addresses": Screen.addresses(main)}


# ---------------------------------------------------------------- SEARCH
def search(client, url):
    r = client.get(url)
    main = screen(r).main
    return {"status": r.status_code, "lines": main.segments(),
            "results": _match(Screen.links(main), RESULT_HREF)}


def header_search_form(client, url):
    banner = screen(client.get(url)).region("banner")
    return screen(client.get(url)).forms(banner)


def header_search_submit(client, query):
    form = header_search_form(client, "/")[0]
    field = form["fields"][0]["name"]
    first = client.get(form["action"], {field: query})
    landed = client.get(first["Location"], follow=True) if first.get("Location") else first
    return {"status": first.status_code, "location": first.get("Location"),
            "results": _match(Screen.links(screen(landed).main), RESULT_HREF)}


# ---------------------------------------------------------------- CONTACT
def contact_form(client, url):
    return screen(client.get(url)).forms(screen(client.get(url)).main)


def contact_submit(client, data):
    """data = {"url": 폼 주소, "fields": {칸 이름: 값}} — 보낸 뒤 화면 · 저장 수 · 메일."""
    from wagtail.contrib.forms.models import FormSubmission

    before = FormSubmission.objects.count()
    mail.outbox = []
    r = client.post(data["url"], data["fields"])
    main = screen(r).main
    return {
        "status": r.status_code,
        "lines": main.segments(),
        "saved": FormSubmission.objects.count() - before,
        "mails": [{"to": list(m.to), "subject": m.subject, "body": m.body.splitlines()} for m in mail.outbox],
    }


# ---------------------------------------------------------------- API
def api_get(client, url):
    r = client.get(url)
    try:
        body = r.json()
    except ValueError:
        body = None
    return {"status": r.status_code, "json": body}


# ---------------------------------------------------------------- DATA
def data_counts(client, _):
    from django.contrib.contenttypes.models import ContentType
    from wagtail.documents import get_document_model
    from wagtail.images import get_image_model

    try:
        from wagtail.models import Page  # Wagtail 3.0+
    except ImportError:
        from wagtail.core.models import Page  # Wagtail 2.16
    by_type = {}
    for ct_id in Page.objects.values_list("content_type", flat=True):
        ct = ContentType.objects.get_for_id(ct_id)
        key = f"{ct.app_label}.{ct.model}"
        by_type[key] = by_type.get(key, 0) + 1
    return {"pages": Page.objects.count(), "live_pages": Page.objects.filter(live=True).count(),
            "pages_by_type": dict(sorted(by_type.items())),
            "images": get_image_model().objects.count(), "documents": get_document_model().objects.count()}


# ---------------------------------------------------------------- GALLERY · COMMON
def gallery(client, url):
    r = client.get(url)
    main = screen(r).main
    return {"status": r.status_code, "h1": Screen.headings(main, (1,)), "lines": main.segments(),
            "captions": Screen.captions(main), "images": len(Screen.images(main))}


def status_of(client, url):
    return client.get(url).status_code


def sitemap(client, url):
    r = client.get(url)
    return {"status": r.status_code, "locs": re.findall(r"<loc>\s*(.*?)\s*</loc>", r.content.decode("utf-8"))}


def about(client, url):
    r = client.get(url)
    main = screen(r).main
    return {"status": r.status_code, "headings": Screen.headings(main), "lines": main.segments(),
            "image_alts": [alt for _, alt in Screen.images(main)]}


def page_images(client, url):
    """그림 수와 주소 — 주소(썸네일 이름)는 판마다 달라지므로 테스트는 수와 「파일이 있는가」만 본다."""
    imgs = Screen.images(screen(client.get(url)).root)
    return {"count": len(imgs), "media_count": sum(1 for src, _ in imgs if src.startswith(settings.MEDIA_URL)),
            "srcs": [src for src, _ in imgs]}


def media_file_exists(src):
    """MEDIA_URL 아래 주소가 실제 파일로 있는가 — 테스트(DEBUG=False)는 개발 서버의 media 제공이 꺼져 있어
    200 대신 「그 주소의 파일이 있고 비어 있지 않음」으로 확인한다."""
    from pathlib import Path
    from urllib.parse import unquote

    rel = unquote(src[len(settings.MEDIA_URL):])
    path = Path(settings.MEDIA_ROOT) / rel
    return path.is_file() and path.stat().st_size > 0


def footer(client, url):
    foot = screen(client.get(url)).region("contentinfo")
    return {"lines": foot.segments() if foot else None,
            "links": [h for h, _ in Screen.links(foot)] if foot else None}
