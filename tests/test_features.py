"""기능 중심 테스트(특성 테스트) — notes/keep.md 한 줄 = 테스트 하나(harness/CONTRACT.md 「유지할 기능」 K01 ~ K25).

지키는 것은 「옳은 동작」이 아니라 「2022 원본이 실제로 낸 동작」이다. 기대값: tests/expected/kNN_*.json.
테스트 DB는 앱의 load_initial_data(원본 서버와 같은 예제 데이터)로 채우고, 미디어는 임시 폴더에 둔다.
실행: .\\.venv312\\Scripts\\python.exe manage.py test tests   (원본: .\\.venv\\…)
"""
import contextlib
import datetime as real_datetime
import io
import json
import os
import shutil
import tempfile
from unittest import mock

from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.test import TestCase, override_settings

from . import support
from .support import by_id, expected, first, lines, links, main_of, parse

_MEDIA = tempfile.mkdtemp(prefix="bakery-test-media-")


def tearDownModule():
    shutil.rmtree(_MEDIA, ignore_errors=True)


def model(app_label, name):
    return apps.get_model(app_label, name)


def search_query_model():
    """검색어 기록 모델 — 판에 따라 앱이 다르다(원본 wagtailsearch, 새 판 wagtailsearchpromotions)."""
    for label in ("wagtailsearchpromotions", "wagtailsearch"):
        try:
            return apps.get_model(label, "Query")
        except LookupError:
            continue
    raise LookupError("Query 모델이 없다")


class FixedDatetime(real_datetime.datetime):
    """매장 영업 상태를 정해진 시각으로 본다."""

    fixed = None

    @classmethod
    def now(cls, tz=None):
        return cls.fixed


# 시각을 고정해 볼 때(2022-04-11은 월요일)
FIXED_TIMES = {
    "mon_10": real_datetime.datetime(2022, 4, 11, 10, 0),
    "tue_10": real_datetime.datetime(2022, 4, 12, 10, 0),
    "sun_10": real_datetime.datetime(2022, 4, 17, 10, 0),
}

MENU_PAGES = [
    "/", "/breads/", "/locations/", "/blog/", "/gallery/", "/contact-us/", "/about/",
    "/blog/wild-yeast/", "/breads/bagel/", "/locations/reykjavik/", "/search/?q=bread",
]

CONTACT_POST = {
    "subject": "Hello",
    "your_name": "Kim",
    "your_email": "kim@example.com",
    "purpose": "Question",
    "body": "Is the bread fresh?",
}


@override_settings(MEDIA_ROOT=_MEDIA)
class BakeryFeatureTests(TestCase):
    maxDiff = None

    @classmethod
    def setUpTestData(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command("load_initial_data")

    # ---- 도구 -------------------------------------------------------------

    def get(self, url, status=200, **kw):
        r = self.client.get(url, **kw)
        self.assertEqual(r.status_code, status, url)
        return r

    def page(self, url, status=200):
        """화면 하나를 유저가 보는 것으로 줄인다: 본문의 글 줄 · 링크 · 그림 수 · 그림 파일이 있는 수."""
        r = self.get(url, status)
        root = parse(r.content.decode("utf-8"))
        main = main_of(root)
        imgs = main.find_all(lambda n: n.tag == "img")
        ok = 0
        for img in imgs:
            src = img.attrs.get("src") or ""
            if src.startswith(settings.MEDIA_URL):
                rel = src[len(settings.MEDIA_URL):]
                ok += os.path.exists(os.path.join(settings.MEDIA_ROOT, *rel.split("/")))
        return {"lines": lines(main), "links": links(main), "images": len(imgs), "images_found": ok}

    def root(self, url):
        return parse(self.get(url).content.decode("utf-8"))

    def menu_nav(self, root):
        """☰ 단추가 가리키는 메뉴 영역."""
        button = root.find(
            lambda n: n.tag == "button" and (
                n.attrs.get("aria-label") == "Mobile menu" or "Toggle navigation" in " ".join(lines(n))
            )
        )
        self.assertIsNotNone(button, "☰ 단추가 없다")
        target = (
            button.attrs.get("aria-controls")
            or button.attrs.get("data-target")
            or button.attrs.get("data-bs-target")
            or ""
        ).lstrip("#")
        nav = by_id(root, target)
        self.assertIsNotNone(nav, "☰ 단추가 가리키는 영역(%r)이 없다" % target)
        return button, nav

    def check(self, name, observed):
        self.assertEqual(support.normalize(observed), expected(name, observed))

    # ---- 요청의 여덟 줄 ------------------------------------------------------

    # 메뉴
    def test_k01_menu(self):
        pages = {}
        for url in MENU_PAGES:
            _, nav = self.menu_nav(self.root(url))
            pages[url] = links(nav)
        status = {}
        for _, href in pages["/"]:
            status[href] = self.client.get(href).status_code
        self.check("k01_menu", {"pages": pages, "status": status})

    # 메뉴(좁은 화면)
    def test_k02_mobile_menu(self):
        root = self.root("/")
        button, nav = self.menu_nav(root)
        scripts = [s.attrs["src"] for s in root.find_all(lambda n: n.tag == "script" and n.attrs.get("src"))]
        missing = [
            s for s in scripts
            if s.startswith(settings.STATIC_URL) and not finders.find(s[len(settings.STATIC_URL):])
        ]
        self.check("k02_mobile_menu", {
            "button_text": lines(button),
            "menu_links": links(nav),
            "has_script": bool(scripts),
            "missing_scripts": missing,
        })

    # 블로그
    def test_k03_blog_list(self):
        self.check("k03_blog_list", self.page("/blog/"))

    # 블로그 태그
    def test_k04_blog_tag(self):
        self.check("k04_blog_tag", self.page("/blog/tags/yeast/"))

    # 빵
    def test_k05_bread_list(self):
        self.check("k05_bread_list", self.page("/breads/"))

    # 매장
    def test_k06_location_hours(self):
        observed = {}
        slugs = [p.url_path.rstrip("/").split("/")[-1]
                 for p in model("locations", "LocationPage").objects.order_by("title")]
        for key, when in FIXED_TIMES.items():
            FixedDatetime.fixed = when
            with mock.patch("bakerydemo.locations.models.datetime", FixedDatetime):
                observed[key] = {slug: self.page("/locations/%s/" % slug)["lines"] for slug in slugs}
        self.check("k06_location_hours", observed)

    # 검색
    def test_k07_search(self):
        self.check("k07_search", self.page("/search/?q=bread"))

    # 문의
    def test_k08_contact_thanks(self):
        r = self.client.post("/contact-us/", CONTACT_POST)
        self.assertEqual(r.status_code, 200)
        self.check("k08_contact_thanks", {"lines": lines(main_of(parse(r.content.decode("utf-8"))))})

    # 외부 연동 API
    def test_k09_api_pages(self):
        self.check("k09_api_pages", json.loads(self.get("/api/v2/pages/").content))

    # 데이터
    def test_k10_data(self):
        counts = {
            "pages": model("wagtailcore", "Page").objects.count(),
            "images": model("wagtailimages", "Image").objects.count(),
            "collections": model("wagtailcore", "Collection").objects.count(),
            "blog_pages": model("blog", "BlogPage").objects.count(),
            "bread_pages": model("breads", "BreadPage").objects.count(),
            "location_pages": model("locations", "LocationPage").objects.count(),
            "opening_hours": model("locations", "LocationOperatingHours").objects.count(),
            "countries": model("breads", "Country").objects.count(),
            "bread_types": model("breads", "BreadType").objects.count(),
            "ingredients": model("breads", "BreadIngredient").objects.count(),
            "people": model("base", "People").objects.count(),
            "footer_texts": model("base", "FooterText").objects.count(),
            "form_fields": model("base", "FormField").objects.count(),
            "form_submissions": model("wagtailforms", "FormSubmission").objects.count(),
            "tags": model("taggit", "Tag").objects.count(),
            "search_queries": search_query_model().objects.count(),
            "live_pages": [
                p.url_path for p in model("wagtailcore", "Page").objects.filter(live=True).order_by("path")
            ],
        }
        self.check("k10_data", counts)

    # ---- 2부에서 더한 줄 -----------------------------------------------------

    # 홈
    def test_k11_home(self):
        self.check("k11_home", self.page("/"))

    # 길잡이
    def test_k12_breadcrumbs(self):
        observed = {}
        for url in ["/blog/", "/blog/wild-yeast/", "/breads/bagel/", "/locations/reykjavik/", "/about/"]:
            root = self.root(url)
            crumb = root.find(lambda n: n.tag == "nav" and (n.attrs.get("aria-label") or "").lower() == "breadcrumb")
            observed[url] = {"lines": lines(crumb) if crumb else [], "links": links(crumb) if crumb else []}
        self.check("k12_breadcrumbs", observed)

    # 없는 태그
    def test_k13_unknown_tag(self):
        follow = self.client.get("/blog/tags/nope/", follow=True)
        all_lines = lines(parse(follow.content.decode("utf-8")))
        self.check("k13_unknown_tag", {
            "redirects": [[url, status] for url, status in follow.redirect_chain],
            "final_status": follow.status_code,
            "message": [l for l in all_lines if "tagged with" in l],
        })

    # 블로그 글
    def test_k14_blog_page(self):
        urls = ["/blog/" + p.slug + "/" for p in model("blog", "BlogPage").objects.order_by("path")]
        self.check("k14_blog_page", {url: self.page(url) for url in urls})

    # 빵 상세
    def test_k15_bread_page(self):
        urls = ["/breads/" + p.slug + "/" for p in model("breads", "BreadPage").objects.order_by("path")]
        self.check("k15_bread_page", {url: self.page(url) for url in urls})

    # 매장 목록
    def test_k16_location_list(self):
        self.check("k16_location_list", self.page("/locations/"))

    # 검색(빈 검색 · 없는 말)
    def test_k17_search_empty(self):
        self.check("k17_search_empty", {
            "empty": self.page("/search/?q=")["lines"],
            "none": self.page("/search/")["lines"],
            "no_match": self.page("/search/?q=zzzzqq")["lines"],
        })

    # 검색어 기록
    def test_k18_search_hits(self):
        Query = search_query_model()

        def hits(text):
            q = Query.objects.filter(query_string=text).first()
            return q.hits if q else 0

        before = hits("bread")
        self.get("/search/?q=bread")
        after_one = hits("bread")
        self.get("/search/?q=bread")
        after_two = hits("bread")
        self.check("k18_search_hits", {
            "bread": [before, after_one, after_two],
            "sample_data": {t: hits(t) for t in ["chocolate", "london", "circus"]},
        })

    # 문의(저장 · 잘못된 입력)
    def test_k19_contact_saved(self):
        Submission = model("wagtailforms", "FormSubmission")
        n0 = Submission.objects.count()
        self.client.post("/contact-us/", CONTACT_POST)
        n1 = Submission.objects.count()
        data = Submission.objects.order_by("-id").first().form_data
        if isinstance(data, str):
            data = json.loads(data)
        bad = self.client.post("/contact-us/", {"subject": "", "your_name": "", "your_email": "", "body": ""})
        n2 = Submission.objects.count()
        self.check("k19_contact_saved", {
            "counts": [n0, n1, n2],
            "saved": data,
            "invalid_status": bad.status_code,
            "invalid_lines": lines(main_of(parse(bad.content.decode("utf-8")))),
        })

    # 갤러리
    def test_k20_gallery(self):
        self.check("k20_gallery", self.page("/gallery/"))

    # 소개
    def test_k21_about(self):
        self.check("k21_about", self.page("/about/"))

    # 바닥글
    def test_k22_footer(self):
        observed = {}
        for url in ["/", "/blog/", "/contact-us/"]:
            footer = first(self.root(url), "footer")
            observed[url] = {"lines": lines(footer), "links": links(footer)}
        self.check("k22_footer", observed)

    # API 상세
    def test_k23_api_detail(self):
        observed = {}
        for pk in [60, 62, 34, 65, 69]:
            observed[str(pk)] = json.loads(self.get("/api/v2/pages/%d/" % pk).content)
        self.check("k23_api_detail", observed)

    # 사이트맵
    def test_k24_sitemap(self):
        root = parse(self.get("/sitemap.xml").content.decode("utf-8"))
        urls = []
        for u in root.find_all(lambda n: n.tag == "url"):
            loc = first(u, "loc")
            lastmod = first(u, "lastmod")
            urls.append([" ".join(lines(loc)) if loc else None, " ".join(lines(lastmod)) if lastmod else None])
        self.check("k24_sitemap", urls)

    # 없는 주소
    def test_k25_not_found(self):
        self.check("k25_not_found", self.page("/no-such-page/", status=404))
