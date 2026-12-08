"""기능 중심 테스트의 도구 — 판에 기대지 않는다(표준 라이브러리 · Django 테스트 클라이언트만 쓴다).

화면은 「유저가 보는 글 · 순서 · 링크」로 줄인다. 클래스 이름 · 태그 구조 · 그림 파일 이름은 보지 않는다.
기대값은 tests/expected/<이름>.json 에 있고, 2022 원본(Wagtail 2.16)에서 기록 모드로만 쓴다.
"""
import json
import os
import re
from html.parser import HTMLParser

EXPECTED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expected")
CAPTURE_ENV = "BAKERY_CAPTURE_EXPECTED"

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# 줄을 나누는 요소 — 이 요소의 경계에서 줄이 바뀐다. 그 밖의 태그 경계는 빈칸 하나.
BLOCK = {
    "address", "article", "aside", "blockquote", "br", "dd", "div", "dl", "dt", "figcaption", "figure",
    "footer", "form", "h1", "h2", "h3", "h4", "h5", "h6", "header", "hr", "li", "main", "nav", "ol", "p",
    "pre", "section", "table", "td", "th", "tr", "ul", "time", "label", "select", "option", "textarea", "button",
}
SKIP = {"script", "style", "head", "template", "noscript"}


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children = []  # Node 또는 str

    def iter(self):
        yield self
        for c in self.children:
            if isinstance(c, Node):
                yield from c.iter()

    def find(self, pred):
        for n in self.iter():
            if pred(n):
                return n
        return None

    def find_all(self, pred):
        return [n for n in self.iter() if pred(n)]


class _TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", {})
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def parse(html):
    b = _TreeBuilder()
    b.feed(html)
    b.close()
    return b.root


def lines(node):
    """노드 안의 보이는 글을 줄 목록으로. 공백은 하나로 줄이고 빈 줄은 뺀다."""
    out = []

    def walk(n):
        if isinstance(n, str):
            out.append(n)
            return
        if n.tag in SKIP:
            return
        sep = "\n" if n.tag in BLOCK else " "
        out.append(sep)
        for c in n.children:
            walk(c)
        out.append(sep)

    walk(node)
    text = "".join(out)
    result = []
    for line in text.split("\n"):
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            result.append(line)
    return result


def links(node):
    """노드 안의 링크 [보이는 글, 주소] 목록(나온 순서)."""
    return [[" ".join(lines(a)), a.attrs.get("href")] for a in node.find_all(lambda n: n.tag == "a")]


def by_id(root, ident):
    return root.find(lambda n: n.attrs.get("id") == ident)


def first(root, tag):
    return root.find(lambda n: n.tag == tag)


def main_of(root):
    """본문 영역: <main>(없으면 <body>, 그것도 없으면 문서 전체)."""
    return first(root, "main") or first(root, "body") or root


def normalize(value):
    """JSON으로 한 번 오가게 해서 튜플 · 키 순서를 기대값 파일과 같은 꼴로 맞춘다."""
    return json.loads(json.dumps(value, ensure_ascii=False))


def capture_mode():
    return os.environ.get(CAPTURE_ENV) == "1"


def expected(name, observed):
    """기록 모드면 원본(Wagtail 2.16)의 출력을 기대값으로 쓰고 그대로 돌려준다. 아니면 기대값 파일을 읽어 돌려준다."""
    path = os.path.join(EXPECTED_DIR, name + ".json")
    observed = normalize(observed)
    if capture_mode():
        import wagtail

        if tuple(wagtail.VERSION[:2]) != (2, 16):
            raise RuntimeError(
                "기대값은 2022 원본(Wagtail 2.16, .venv)에서만 기록한다 — 지금 Wagtail %s" % (wagtail.__version__,)
            )
        os.makedirs(EXPECTED_DIR, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(observed, f, ensure_ascii=False, indent=2)
            f.write("\n")
        return observed
    with open(path, encoding="utf-8") as f:
        return json.load(f)
