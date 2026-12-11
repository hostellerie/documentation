#!/usr/bin/env python3
"""Build additive 2.2.3 release previews; preserve pinned Core help except reviewed English rows."""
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
    for path in (config, sitemap):
        raw = path.read_bytes()
        original = raw.decode("utf-8")
        newline = "\r\n" if "\r\n" in original else "\n"
        text = original
        if path == config:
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
        else:
            marker = '<tr>\n  <td><a name="desc_indexnow">'
            marker = marker.replace("\n", newline)
            row = '<tr><td><a id="desc_ping_google" name="desc_ping_google">ping_google (removed)</a></td><td>Not applicable</td><td>Removed in XML Sitemap 2.0.4. Google sitemap ping is no longer supported. Existing sitemap URLs remain separate from IndexNow URL submission.</td></tr>' + newline
            assert text.count(marker) == 1
            text = text.replace(marker, row + marker)
        before, after = Links(), Links()
        before.feed(original)
        after.feed(text)
        required = {"desc_profile_visibility"} if path == config else {"desc_ping_google"}
        assert after.ids == before.ids | required
        path.write_bytes(text.encode("utf-8"))
        changed[path.relative_to(embedded).as_posix()] = {"before": hashlib.sha256(raw).hexdigest(), "after": digest(path), "added_anchors": sorted(required)}
    return changed

def main():
    core = Path(sys.argv[1]).resolve()
    assert git(core, "rev-parse", "HEAD") == BASELINE
    assert not git(core, "status", "--porcelain"), "Core checkout must be clean"
    out = ROOT / "dist/release-2.2.3"
    assert not out.exists(), "Remove previous preview directory explicitly"
    out.mkdir(parents=True)
    web = out / "online"
    render(web)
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
    for rel, sha in original.items():
        if rel in revised:
            assert revised[rel]['before'] == sha and revised[rel]['after'] == digest(embedded / rel), rel
        else:
            assert digest(embedded / rel) == sha, rel
    assert {p.relative_to(web).as_posix(): digest(p) for p in web.rglob("*") if p.is_file()} == {p.name: digest(p) for p in (embedded / "public_html/docs/english/release-2.2.3").iterdir() if p.is_file()}
    manifest = {"core_sha": BASELINE, "documentation_sha": git(ROOT, "rev-parse", "HEAD"), "status": "beta2-preview-not-release-approved", "preserved_core_help": {rel: sha for rel, sha in original.items() if rel not in revised}, "reviewed_english_help": revised, "files": {p.relative_to(embedded).as_posix(): digest(p) for p in sorted(embedded.rglob("*")) if p.is_file()}}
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
    print("PASS: generated links, identical supplements, reviewed English anchors, all other legacy bytes preserved, ZIP contents; runtime not tested")

if __name__ == "__main__":
    main()
