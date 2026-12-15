"""화면 읽기 — 유저가 보는 것(글자 · 제목 · 링크 · 그림 · 폼 · 랜드마크)만 꺼낸다.

CSS 클래스 · id · 태그 배치는 보지 않는다(AGENTS.md §2.4-3). 영역은 접근성 랜드마크
(banner · navigation · main · contentinfo · alert)와 그 이름(aria-label)으로만 고른다.
표준 라이브러리 html.parser만 쓴다.
"""
import re
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
HIDDEN = {"script", "style", "template", "noscript", "head", "title", "svg"}
# 글자 덩어리를 나누는 경계 — 줄이 바뀌어 보이는 요소
BLOCK = {"address", "article", "aside", "blockquote", "br", "dd", "div", "dl", "dt", "figcaption", "figure",
         "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "li", "main", "nav", "ol",
         "p", "section", "table", "td", "th", "tr", "ul", "time", "option", "label", "button", "select",
         "textarea"}
LANDMARK_TAGS = {"header": "banner", "nav": "navigation", "main": "main", "footer": "contentinfo"}


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs, parent):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []
        self.parent = parent

    # ---- 찾기 ----
    def iter(self):
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.iter()

    def find_all(self, tag):
        return [n for n in self.iter() if n.tag == tag]

    @property
    def role(self):
        return self.attrs.get("role") or LANDMARK_TAGS.get(self.tag)

    # ---- 글자 ----
    def segments(self):
        """보이는 글자를 줄(덩어리) 단위로 — 빈 덩어리는 버린다."""
        out, buf = [], []

        def flush():
            s = norm("".join(buf))
            if s:
                out.append(s)
            buf.clear()

        def walk(node):
            for child in node.children:
                if isinstance(child, str):
                    buf.append(child)
                elif child.tag in HIDDEN:
                    continue
                else:
                    if child.tag in BLOCK:
                        flush()
                    walk(child)
                    if child.tag in BLOCK:
                        flush()

        walk(self)
        flush()
        return out

    @property
    def text(self):
        return norm(" ".join(self.segments()))


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {}, None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        # 짝이 맞지 않는 닫는 태그는 열린 것 중 가장 가까운 같은 태그까지 닫는다(없으면 무시)
        node = self.cur
        while node is not None and node.tag != tag:
            node = node.parent
        if node is not None and node.parent is not None:
            self.cur = node.parent

    def handle_data(self, data):
        self.cur.children.append(data)


class Screen:
    """한 화면(HTML 응답)을 유저 눈높이로 읽는다."""

    def __init__(self, html):
        if isinstance(html, bytes):
            html = html.decode("utf-8")
        builder = _Builder()
        builder.feed(html)
        builder.close()
        self.root = builder.root

    # ---- 영역 ----
    def landmarks(self, role, name=None):
        found = []
        for n in self.root.iter():
            if n.role == role and (name is None or n.attrs.get("aria-label") == name):
                found.append(n)
        return found

    def region(self, role, name=None):
        found = self.landmarks(role, name)
        if not found:
            return None
        return found[0]

    @property
    def main(self):
        return self.region("main") or self.root

    # ---- 보이는 것 ----
    @staticmethod
    def headings(node, levels=(1, 2, 3, 4, 5, 6)):
        tags = {f"h{i}" for i in levels}
        return [n.text for n in node.iter() if n.tag in tags and n.text]

    @staticmethod
    def links(node):
        """[(주소, 보이는 글자)] — 문서 순서."""
        return [(n.attrs.get("href", ""), n.text) for n in node.iter() if n.tag == "a" and n.attrs.get("href")]

    @staticmethod
    def link_cards(node, href_pattern):
        """주소가 패턴에 맞는 링크마다 (주소, 안의 제목들, 안의 글자 줄들)."""
        rx = re.compile(href_pattern)
        cards = []
        for n in node.iter():
            if n.tag == "a" and rx.search(n.attrs.get("href", "")):
                cards.append({"href": n.attrs["href"], "headings": Screen.headings(n), "lines": n.segments()})
        return cards

    @staticmethod
    def images(node):
        """[(주소, 대체 글자)]"""
        return [(n.attrs.get("src", ""), n.attrs.get("alt", "")) for n in node.iter() if n.tag == "img"]

    @staticmethod
    def captions(node):
        return [n.text for n in node.iter() if n.tag == "figcaption"]

    @staticmethod
    def times(node):
        return [n.text for n in node.iter() if n.tag == "time"]

    @staticmethod
    def addresses(node):
        return [n.text for n in node.iter() if n.tag == "address"]

    def alerts(self):
        return [n.text for n in self.root.iter() if n.attrs.get("role") == "alert"]

    def forms(self, node=None):
        """폼마다 주소 · 방식 · 칸(이름 · 종류 · 이름표 · 필수 · 고를 수 있는 값)."""
        node = node or self.root
        labels = {n.attrs.get("for"): n.text for n in self.root.iter() if n.tag == "label" and n.attrs.get("for")}
        out = []
        for form in node.iter():
            if form.tag != "form":
                continue
            fields = []
            for f in form.iter():
                if f.tag not in ("input", "select", "textarea"):
                    continue
                ftype = f.attrs.get("type", f.tag) if f.tag == "input" else f.tag
                if ftype in ("hidden", "submit"):
                    continue
                fields.append({
                    "name": f.attrs.get("name"),
                    "type": ftype,
                    "label": labels.get(f.attrs.get("id")) or f.attrs.get("aria-label") or f.attrs.get("placeholder"),
                    "required": "required" in f.attrs,
                    "choices": [o.text for o in f.iter() if o.tag == "option"],
                })
            out.append({"action": form.attrs.get("action"), "method": (form.attrs.get("method") or "get").lower(),
                        "fields": fields})
        return out
