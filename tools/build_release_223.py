#!/usr/bin/env python3
"""Build additive 2.2.3 release previews; preserve pinned Core help except reviewed English rows and obsolete links."""
from pathlib import Path
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import hashlib
import json
import re
import shutil
import subprocess
import zipfile
import sys
import markdown

ROOT = Path(__file__).resolve().parents[1]
BASELINE = "81f7032e98083fe5dd4ea6a95911f3112e1499f9"
SOURCE = ROOT / "docs/releases/2.2.3"
PAGES = {"README": "index", "installation": "installation", "publishing": "publishing",
         "administration": "administration", "plugins": "plugins", "configuration": "configuration"}
CSS = "body{font:17px/1.65 system-ui,sans-serif;max-width:850px;margin:auto;padding:24px}a{color:#1763a5}nav{border-bottom:1px solid #ccc;padding:12px 0}code{overflow-wrap:anywhere}footer{border-top:1px solid #ccc;margin-top:2rem}"
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args], text=True).strip()
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids.update(x for x in (a.get("id"), a.get("name")) if x)
        if tag in ("a", "link") and a.get("href"):
            self.links.append(a["href"])
def render(dest):
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "style.css").write_text(CSS, encoding="utf-8")
    for src, target in PAGES.items():
        body = markdown.markdown((SOURCE / (src + ".md")).read_text(encoding="utf-8"), extensions=["tables", "fenced_code", "toc"])
        page = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Geeklog 2.2.3 — ' + escape(target) + '</title><link rel="stylesheet" href="style.css"><body><nav><a href="index.html">2.2.3 preview home</a></nav><main>' + body + '</main><footer>Beta 2 candidate — not approved for release</footer></body></html>'
        (dest / (target + ".html")).write_text(page, encoding="utf-8")
    for p in dest.glob("*.html"):
        parser = Links()
        parser.feed(p.read_text(encoding="utf-8"))
        for link in parser.links:
            u = urlsplit(link)
            if u.scheme in ("https", "http"): continue
            assert not u.scheme and not u.netloc
            t = (dest / unquote(u.path)).resolve() if u.path else p
            assert t.is_relative_to(dest.resolve()) and t.is_file(), (p, link)
            if u.fragment:
                q = Links()
                q.feed(t.read_text(encoding="utf-8"))
                assert u.fragment in q.ids, (p, link)

def revise_english_help(embedded):
    """Only reviewed English help rows may change; preserve all existing anchors."""
    root = embedded / "public_html/docs/english"
    config = root / "config.html"
    sitemap = root / "xmlsitemap.html"
    changed = {}
    staticpages = root / "staticpages.html"
    for path in (config, sitemap, staticpages):
        raw = path.read_bytes()
        original = raw.decode("utf-8")
        newline = "\r\n" if "\r\n" in original else "\n"
        text = original
        if path == config:
            old_logo = 'Logo image filename and absolute path.'
            assert text.count(old_logo) == 1
            text = text.replace(old_logo, 'Logo image filename and path relative to the public HTML directory.')
            text = text.replace('X plans to retire OAuth 1.0a on January 31, 2027.', 'Verify current X developer requirements before relying on this legacy integration.')
            for key, old, new in (
                ("advanced_editor", "false", "true"),
                ("trackback_enabled", "true", "false"),
                ("pingback_enabled", "true", "false"),
                ("ping_enabled", "true", "false"),
            ):
                pattern = r'(<a name="desc_' + key + r'">[^<]+</a></td>\s*<td valign="top">)' + old + r'(</td>)'
                text, count = re.subn(pattern, lambda m: m[1] + new + m[2], text)
                assert count == 1, key
            for key in ("trackback_enabled", "pingback_enabled", "ping_enabled"):
                pattern = r'(<a name="desc_' + key + r'">.*?</tr>)'
                def fix(m):
                    return m[0].replace("disable (true)", "disable (false)").replace("</td></tr>", " Fresh-install default; review existing site settings after upgrade.</td></tr>")
                text, count = re.subn(pattern, fix, text, flags=re.S)
                assert count == 1, key
            marker = '<tr><td valign="top"><a name="desc_emailuserloginrequired">'
            row = '<tr><td valign="top"><a id="desc_profile_visibility" name="desc_profile_visibility">profile_visibility</a></td>' + newline + '    <td valign="top">0 (Public)</td>' + newline + '    <td valign="top">0: Public, 1: Registered Users, 2: Owner and Administrators with user.edit. Existing login requirements take precedence. Upgrades add this setting only when absent. This protects the profile rendering path, not all user data.</td></tr>' + newline
            assert text.count(marker) == 1
            text = text.replace(marker, row + marker)
        elif path == sitemap:
            marker = '<tr>\n  <td><a name="desc_indexnow">'
            marker = marker.replace("\n", newline)
            row = '<tr><td><a id="desc_ping_google" name="desc_ping_google">ping_google (removed)</a></td><td>Not applicable</td><td>Removed in XML Sitemap 2.0.4. Google sitemap ping is no longer supported. Existing sitemap URLs remain separate from IndexNow URL submission.</td></tr>' + newline
            assert text.count(marker) == 1
            text = text.replace(marker, row + marker)
        else:
            marker = '</tr>' + newline + '<td><a name="desc_enable_eval_php_save">'
            assert text.count(marker) == 1, 'Expected malformed Static Pages help row'
            text = text.replace(marker, '</tr>' + newline + '<tr>' + newline + '<td><a name="desc_enable_eval_php_save">')
        before, after = Links(), Links()
        before.feed(original)
        after.feed(text)
        required = {"desc_profile_visibility"} if path == config else ({"desc_ping_google"} if path == sitemap else set())
        assert after.ids == before.ids | required
        path.write_bytes(text.encode("utf-8"))
        changed[path.relative_to(embedded).as_posix()] = {"before": hashlib.sha256(raw).hexdigest(), "after": digest(path), "added_anchors": sorted(required)}
    return changed

def integrate_canonical(web, embedded):
    """Build the established canonical routes alongside the release supplement."""
    import build_dual_preview as dual
    import build_modern_pilot as modern
    import build_site_search as search
    from html.parser import HTMLParser
    # The supplemental pages retain identical bytes in both outputs.
    supplement = web / "release-2.2.3"
    render(supplement)
    (web / "style.css").write_text(dual.CSS, encoding="utf-8")
    for file, (title, md) in dual.PAGES.items():
        body = markdown.markdown(md.read_text(encoding="utf-8"), extensions=["tables", "fenced_code", "toc"]) if md else '<h1>Geeklog documentation</h1><p>2.2.3 Beta 2 preview. Historical guides retain their individual version scope.</p><p><a href="release-2.2.3/index.html">Release changes</a></p>'
        if md:
            body = re.sub(r'href="modern/([^"]+)/index[.]html"', lambda m: 'href="../' + ('user-guide' if m.group(1) == 'user-guide/overview' else 'administration/troubleshooting' if m.group(1) == 'administration/troubleshooting-faq' else m.group(1)) + '/"', body)
            for old in ("installation", "configuration", "administration"):
                body = body.replace('href="' + old + '.html"', 'href="../' + old + '/"')
        prefix = "../" if md else ""
        nav = '<a href="' + prefix + 'index.html">Documentation home</a> · <a href="' + prefix + 'release-2.2.3/index.html">2.2.3 changes</a>'
        dest = web / dual.ONLINE_PATHS[file]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + escape(title) + '</title><link rel="stylesheet" href="' + prefix + 'style.css"><body><nav>' + nav + '</nav><main>' + body + '</main><footer>Versioned preview — see each guide for scope</footer></body></html>', encoding="utf-8")
    assert modern.write_site(web, online=True) == 22
    english = embedded / "public_html/docs/english"
    modern_root = english / "modern"
    assert modern.write_site(modern_root) == 23
    assert modern.check_links(modern_root) == 24
    # Mirror complete canonical web edition inside a new directory, not over legacy help.
    # Directory links require an HTTP server; use explicit index.html offline.
    entries = []
    for relative, title in search.SOURCES.items():
        page = web / relative / "index.html"
        parser = search.ExtractText()
        parser.feed(page.read_text(encoding="utf-8"))
        entries.append({"url": relative + "index.html", "title": title, "text": re.sub(r"\s+", " ", " ".join(parser.content)).strip()})
    for src, target in PAGES.items():
        rel = "release-2.2.3/" + target + ".html"
        parser = search.ExtractText()
        parser.feed((web / rel).read_text(encoding="utf-8"))
        entries.append({"url": rel, "title": "2.2.3 — " + target, "text": re.sub(r"\s+", " ", " ".join(parser.content)).strip()})
    assert len(entries) == 31 and len({e["url"] for e in entries}) == 31
    (web / "search-index.json").write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")
    (web / "search.js").write_text(search.SEARCH_JS, encoding="utf-8")
    home = web / "index.html"
    html = home.read_text(encoding="utf-8")
    catalogue = '<section id="docs-catalogue"><h2>All guides</h2><ul>' + ''.join('<li><a href="' + e["url"] + '">' + escape(e["title"]) + '</a></li>' for e in entries) + '</ul></section>'
    markup = '<label for="docs-search">Search documentation</label><input id="docs-search" type="search"><div id="docs-results" hidden aria-live="polite"></div><script defer src="search.js"></script>' + catalogue
    assert html.count("</main>") == 1
    home.write_text(html.replace("</main>", markup + "</main>"), encoding="utf-8")
    # Check every generated page/link, including fragments, not historic external URLs.
    for page in web.rglob("*.html"):
        assert '<meta name="viewport"' in page.read_text(encoding="utf-8"), page
        parsed = Links()
        parsed.feed(page.read_text(encoding="utf-8"))
        for ref in parsed.links:
            u = urlsplit(ref)
            if u.scheme or u.netloc: continue
            dest = (page.parent / unquote(u.path)).resolve() if u.path else page.resolve()
            if dest.is_dir(): dest /= "index.html"
            assert dest.is_relative_to(web.resolve()) and dest.is_file(), (page, ref)
            if u.fragment:
                target = Links()
                target.feed(dest.read_text(encoding="utf-8"))
                assert unquote(u.fragment) in target.ids, (page, ref)
    offline = english / "reference-2.2.3"
    shutil.copytree(web, offline)
    # Make directory-style URLs usable when opening the offline edition directly.
    for page in offline.rglob("*.html"):
        def explicit(match):
            href = match[1]
            u = urlsplit(href)
            if u.scheme or u.netloc or not u.path: return match[0]
            target = (page.parent / unquote(u.path)).resolve()
            if target.is_dir():
                path = u.path.rstrip("/") + "/index.html"
                return 'href="' + path + ('?' + u.query if u.query else '') + ('#' + u.fragment if u.fragment else '') + '"'
            return match[0]
        page.write_text(re.sub(r'href="([^"]+)"', explicit, page.read_text(encoding="utf-8")), encoding="utf-8")
    # Preserve every historical contextual identifier in the rendered reference.
    old, new = Links(), Links()
    old.feed((english / "config.html").read_text(encoding="utf-8"))
    new.feed((web / "configuration/index.html").read_text(encoding="utf-8"))
    required = {x for x in old.ids if x.startswith("desc_")}
    assert len(required) == 388 and required <= new.ids
    assert "desc_profile_visibility" in new.ids
    assert all((offline / e["url"]).is_file() for e in entries)
    print("PASS: 31 indexed guides, 388 contextual identifiers in canonical reference; historical scope retained")
    return supplement

def audit_release_defaults(out, embedded):
    """Check the reviewed changes independently of the historical 2.2.2 audit."""
    class TableCells(HTMLParser):
        def __init__(self):
            super().__init__()
            self.cells = []
            self.active = False
        def handle_starttag(self, tag, attrs):
            if tag == "td":
                self.cells.append([])
                self.active = True
        def handle_endtag(self, tag):
            if tag == "td":
                self.active = False
        def handle_data(self, data):
            if self.active:
                self.cells[-1].append(data)
    source = (ROOT / "docs/configuration/README.md").read_text(encoding="utf-8")
    html = (embedded / "public_html/docs/english/config.html").read_text(encoding="utf-8")
    expected = {
        "advanced_editor": ("true", "true"),
        "advanced_editor_name": ("tinymce", "TinyMCE"),
        "trackback_enabled": ("false", "false"),
        "pingback_enabled": ("false", "false"),
        "ping_enabled": ("false", "false"),
        "filemanager_images_ext": ("'jpg', 'jpeg', 'gif', 'png', 'webp', 'svg'", "'jpg', 'jpeg', 'gif', 'png', 'webp', 'svg'"),
        "profile_visibility": ("0", "0 (Public)"),
    }
    records = []
    for key, (md_default, html_default) in expected.items():
        anchor = "desc_" + key
        pattern = r'<a id="' + anchor + r'" name="' + anchor + r'"></a>\s*### [^\n]+\s*\*\*Verified fresh-install default \(Geeklog 2\.2\.3 Beta 2\):\*\* `([^`]+)`'
        match = re.search(pattern, source)
        assert match and match[1] == md_default, key
        rows = [row for row in re.findall(r'<tr\b[^>]*>.*?</tr>', html, re.I | re.S) if re.search(r'(?:name|id)="' + anchor + r'"', row)]
        assert len(rows) == 1, key
        cells = TableCells()
        cells.feed(rows[0])
        actual = re.sub(r"\s+", " ", " ".join(cells.cells[1])).strip()
        assert actual == html_default, (key, actual, html_default)
        records.append({"setting": key, "markdown": md_default, "embedded": actual})
    from html import unescape
    # Compare all remaining documented historical defaults, not runtime values.
    # The reviewed seven rows above use explicit version-specific normalization.
    all_rows = {}
    for row in re.findall(r'<tr\b[^>]*>.*?</tr>', html, re.I | re.S):
        m = re.search(r'(?:name|id)="desc_([^"]+)"', row)
        if not m:
            continue
        cells = TableCells()
        cells.feed(row)
        if len(cells.cells) >= 3:
            assert m[1] not in all_rows, m[1]
            all_rows[m[1]] = re.sub(r"\s+", " ", " ".join(cells.cells[1])).strip()
    assert len(all_rows) == 388
    historical = []
    for key, value in all_rows.items():
        if key in expected:
            continue
        pattern = r'<a id="desc_' + re.escape(key) + r'" name="desc_' + re.escape(key) + r'"></a>\s*### [^\n]+\s*\*\*Documented default \(Geeklog 2\.2\.2\):\*\* `([^`]+)`'
        m = re.search(pattern, source)
        assert m, key
        actual = unescape(m[1])
        assert actual == (value or "(empty)"), (key, actual, value)
        historical.append({"setting": key, "documented_default": actual})
    assert len(historical) == 381
    (out / "configuration-delta-audit.json").write_text(json.dumps({"scope": "388 documented defaults: seven candidate changes and 381 historical transcriptions; not runtime parity", "items": records, "historical": historical}, indent=2) + "\n", encoding="utf-8")
    print("PASS: 388 documented defaults agree with release reference (7 changed, 381 historical)")

def remove_retired_wiki_links(web, embedded, original, revised):
    """Replace known legacy destinations and disable unmapped links, preserving anchors."""
    import posixpath
    from html import unescape
    routes = {
        "": "",
        "plugin_development": "development/plugin-development/",
        "plugin_developers_handbook": "reference/plugin-api/",
        "submitting_patches": "development/contributing/",
        "getting_started": "development/contributing/",
        "themes_and_xhtml": "development/templates/",
        "theme_developers_guide": "development/theme-development/",
        "caching_template_library": "development/caching-template-library/",
        "static_pages_plugin": "plugins/static-pages/",
        "using_the_webservices": "reference/webservices/",
        "xmlsitemap_plugin": "plugins/bundled-plugins/",
    }
    reference = embedded / "public_html/docs/english/reference-2.2.3"
    pattern = re.compile(r'\s+href\s*=\s*(["\'])(.*?)\1', re.I | re.S)
    report = []
    for root in (web, embedded):
        for path in sorted(root.rglob("*.html")):
            raw = path.read_bytes()
            # Older translations can use legacy encodings. Work on ASCII href
            # attributes only, using a reversible byte-to-character mapping.
            source = raw.decode("latin-1")
            before = Links()
            before.feed(source)
            changes = []
            def replace(match):
                url = unescape(match[2])
                u = urlsplit("https:" + url if url.startswith("//") else url)
                host = (u.hostname or "").lower()
                if host != "wiki.geeklog.net" and not (host in ("geeklog.net", "www.geeklog.net") and u.path.lower().startswith("/wiki")):
                    return match[0]
                topic = unquote(u.path).strip("/")
                topic = re.sub(r"^(?:wiki/)?index\.php/?", "", topic, flags=re.I)
                topic = topic.strip("/").lower()
                # Old anchors are not presumed equivalent to modern headings.
                route = routes.get(topic) if not u.fragment else None
                if route is not None:
                    base = web if root == web else reference
                    dest = base / route / "index.html"
                    assert dest.is_file(), dest
                    target = posixpath.relpath(dest, path.parent)
                    changes.append({"old": url, "new": target})
                    return ' href="' + target + '"'
                # Keep the original label and all id/name attributes.
                changes.append({"old": url, "new": None})
                return ""
            result = pattern.sub(replace, source)
            if root == embedded and path.parent == embedded / "public_html/docs/english":
                # Retired references must not remain as instructions to consult a missing site.
                result = re.sub(r'See our\s*<a>Wiki OAuth page</a>\s*for more information\.', 'Verify the current provider documentation and the authentication implementation for your installed Geeklog release.', result, flags=re.I)
                result = re.sub(r'For more information on how multi-language content works with Geeklog please visit our\s*<a>Wiki</a>\.', 'Review the language and locale settings in this configuration reference.', result, flags=re.I)
                result = re.sub(r'<p>Also see\s*<a>Multi-Language Support</a>\s*in the Geeklog Wiki\.</p>', '', result, flags=re.I)
                result = re.sub(r'For more information on how this works you can also read\s*<a>Geeklog.s Multi-Lanaguage Wiki support page</a>\.', 'Review the language settings and test the page selection with the enabled site languages.', result, flags=re.I)
                result = re.sub(r'For more information on how to do this and some examples please read the Geeklog Wiki about\s*<a>Staticpage Templates</a>\.', 'Review the Static Pages and template guides in the current documentation.', result, flags=re.I)
                result = re.sub(r'For more information on all the features of the Caching Template Library please see this\s*<a>Geeklog Wiki page</a>\.', 'See the Caching Template Library guide in the current documentation.', result, flags=re.I)
                result = re.sub(r'To find out more please visit the Geeklog Wiki about\s*<a>Theme Specific Plugin Templates</a>\.', 'See the current Theme Development guide for plugin template overrides.', result, flags=re.I)
                result = re.sub(r'\s+and in the\s*<a>Geeklog Wiki</a>', '', result, flags=re.I)
                result = result.replace('Please see the article ', 'See the ').replace('guide guide', 'guide')
                for old, new in (
                    ('Geeklog Documentation Wiki', 'Geeklog documentation'),
                    ('Documentation Wiki', 'documentation'),
                    ('ever-expanding', 'maintained'),
                    ('entry on the Geeklog Wiki', 'guide'),
                    ('our wiki article', 'the guide'),
                    ('in the Geeklog Wiki.', 'in the current documentation.'),
                    ('To find out more about this please visit the Geeklog Wiki', 'For more information see the'),
                ):
                    result = result.replace(old, new)
            if not changes:
                continue
            after = Links()
            after.feed(result)
            assert before.ids == after.ids, path
            path.write_bytes(result.encode("latin-1"))
            rel = path.relative_to(root).as_posix()
            report.append({"edition": "online" if root == web else "embedded", "path": rel, "links": changes})
            if root == embedded and rel in original:
                entry = revised.setdefault(rel, {"before": original[rel], "added_anchors": []})
                entry["after"] = digest(path)
                entry["retired_wiki_links"] = len(changes)
    # Validate replacement destinations after rewriting, including offline mirrors.
    for item in report:
        root = web if item["edition"] == "online" else embedded
        page = root / item["path"]
        for change in item["links"]:
            if change["new"] is not None:
                dest = (page.parent / change["new"]).resolve()
                assert dest.is_relative_to(root.resolve()) and dest.is_file(), (page, change)
    # Prevent retired links from re-entering maintained Markdown sources.
    for source in (ROOT / "docs").rglob("*.md"):
        content = source.read_text(encoding="utf-8")
        assert not re.search(r'(?i)(?:https?:)?//(?:wiki\.geeklog\.net|(?:www\.)?geeklog\.net/wiki(?:/|\b))', content), source
    # Test actual rendered HTML links, not historical citations in prose.
    for root in (web, embedded):
        for path in root.rglob("*.html"):
            parser = Links()
            parser.feed(path.read_bytes().decode("latin-1"))
            for link in parser.links:
                u = urlsplit("https:" + link if link.startswith("//") else link)
                host = (u.hostname or "").lower()
                assert host != "wiki.geeklog.net", (path, link)
                assert not (host in ("geeklog.net", "www.geeklog.net") and u.path.lower().startswith("/wiki")), (path, link)
    return report

def repair_legacy_release_links(embedded, original, revised):
    """Repair only confirmed stale links in the two historical change logs."""
    relinks = {
        "#changes1.7.2": "#changes172",
        "config.html#login": "config.html#users_login",
        "config.html#submission": "config.html#users_submission",
        "config.html#image": "config.html#images",
        "config.html#menu_elements": "config.html#desc_menu_elements",
        "config.html#links": "links.html",
    }
    href = re.compile(r"""(\bhref\s*=\s*)(["'])(.*?)\2""", re.I)
    for language in ("english", "japanese"):
        rel = f"public_html/docs/{language}/changes.html"
        path = embedded / rel
        source = path.read_bytes().decode("latin-1")
        repairs = 0

        def replace(match):
            nonlocal repairs
            target = relinks.get(match[3])
            if target is None:
                return match[0]
            relfile, _, fragment = target.partition("#")
            dest = path.parent / relfile if relfile else path
            assert dest.is_file(), target
            if fragment:
                parser = Links()
                parser.feed(dest.read_bytes().decode("latin-1"))
                assert fragment in parser.ids, target
            repairs += 1
            return match[1] + match[2] + target + match[2]

        updated = href.sub(replace, source)
        if repairs:
            before, after = Links(), Links()
            before.feed(source)
            after.feed(updated)
            assert before.ids == after.ids, path
            path.write_bytes(updated.encode("latin-1"))
            entry = revised.setdefault(rel, {"before": original[rel], "added_anchors": []})
            entry.update(after=digest(path), legacy_fragment_links=repairs)
        print(f"Checked legacy release links ({language}): {repairs} repaired")


def main():
    core = Path(sys.argv[1]).resolve()
    assert git(core, "rev-parse", "HEAD") == BASELINE
    assert not git(core, "status", "--porcelain"), "Core checkout must be clean"
    out = ROOT / "dist/release-2.2.3"
    assert not out.exists(), "Remove previous preview directory explicitly"
    out.mkdir(parents=True)
    web = out / "online"
    web.mkdir()
    embedded = out / "embedded"
    paths = ["public_html/docs", "public_html/admin/plugins/recaptcha/docs"]
    original = {}
    for rel in paths:
        src = core / rel
        assert src.is_dir()
        shutil.copytree(src, embedded / rel)
        for p in src.rglob("*"):
            if p.is_file():
                original[p.relative_to(core).as_posix()] = digest(p)
    render(embedded / "public_html/docs/english/release-2.2.3")
    revised = revise_english_help(embedded)
    supplement = integrate_canonical(web, embedded)
    audit_release_defaults(out, embedded)
    wiki_report = remove_retired_wiki_links(web, embedded, original, revised)
    repair_legacy_release_links(embedded, original, revised)
    (out / "retired-wiki-link-audit.json").write_text(json.dumps(wiki_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: zero retired Wiki links in generated HTML")
    for rel, sha in original.items():
        if rel in revised:
            assert revised[rel]['before'] == sha and revised[rel]['after'] == digest(embedded / rel), rel
        else:
            assert digest(embedded / rel) == sha, rel
    # Link-only rewrites can differ between editions because relative paths differ.
    assert {p.name for p in supplement.iterdir() if p.is_file()} == {p.name for p in (embedded / "public_html/docs/english/release-2.2.3").iterdir() if p.is_file()}
    manifest = {"core_sha": BASELINE, "documentation_sha": git(ROOT, "rev-parse", "HEAD"), "status": "beta2-preview-not-release-approved", "preserved_core_help": {rel: sha for rel, sha in original.items() if rel not in revised}, "reviewed_english_help": {rel: item for rel, item in revised.items() if "/english/" in rel}, "reviewed_non_english_link_only": {rel: item for rel, item in revised.items() if "/english/" not in rel}, "retired_wiki_link_audit": wiki_report, "files": {p.relative_to(embedded).as_posix(): digest(p) for p in sorted(embedded.rglob("*")) if p.is_file()}}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    for name, directory in [("online", web), ("embedded", embedded)]:
        archive = out / ("geeklog-2.2.3-" + name + "-preview.zip")
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for p in sorted(directory.rglob("*")):
                if p.is_file(): z.write(p, p.relative_to(directory))
        with zipfile.ZipFile(archive) as z:
            assert z.testzip() is None
            assert set(z.namelist()) == {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
            for rel in z.namelist():
                assert hashlib.sha256(z.read(rel)).hexdigest() == digest(directory / rel)
    (out / "SHA256SUMS").write_text("".join(digest(p) + "  " + p.name + "\n" for p in sorted(out.glob("*.zip"))), encoding="utf-8")
    print("PASS: generated links, supplement inventories, reviewed anchors, all other legacy bytes preserved, ZIP contents; runtime not tested")

if __name__ == "__main__":
    main()
