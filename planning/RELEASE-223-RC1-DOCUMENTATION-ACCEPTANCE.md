# Geeklog 2.2.3 documentation — RC1 acceptance checklist

Status: proposed acceptance procedure, not executed. Beta 2 source baseline 81f7032. Replace the baseline with the exact approved RC1 candidate before final acceptance. Record Core/documentation commits, archive SHA-256, runtime, database, theme, language, result and evidence for each scenario. Never use production credentials or data in public evidence.

## A — Build and delivery
- [ ] Generate both P0 online and P1 embedded archives from the same reviewed Markdown revision.
- [ ] Verify checksums, ZIP contents, manifest, expected paths, source provenance and no unrelated executable files.
- [ ] Check all generated internal links, fragments, catalogue and search; verify historical contextual anchors and plugin help.
- [ ] Compare Japanese and other untouched legacy files against the pinned Core bytes. No translation prerequisite for RC1.
- [ ] Review version scope, outdated instructions, configuration defaults, requirements and dependency versions; reconcile against exact RC1 code.
- [ ] Run historical 2.2.2 checks against their historical documentation revision, not against rewritten 2.2.3 defaults. Document any version-aware test changes.

## B — Isolated Chromebook test matrix
| Scenario | Acceptance |
| --- | --- |
| Fresh RC1 install | Correct version, schema, help and navigation |
| 2.2.2 to RC1 | Data, permissions, settings, media and help retained |
| Beta 1/Beta 2 to RC1 | Applicable native installer route and upgrade behavior |
| MySQL / PostgreSQL | Record actual engines and versions exercised; no unsupported certification |
| TinyMCE / classic editor | Preview, save and media selection with appropriate rights |
| Default / Eclipse theme | Context links and asset loading without theme-specific regressions |
| English / Japanese / another enabled language | Actual help targets and fallback behavior; document gaps without requiring translation |

## C — Functional documentation acceptance
- [ ] Visit the local P1 home and modern/reference directories over HTTP; test local file navigation separately. Search may require HTTP.
- [ ] Open Core configuration help for profile_visibility, advanced_editor, media, notification and representative composite settings.
- [ ] Open each bundled plugin configuration help: Calendar, Links, Polls, Spam-X, Static Pages, XML Sitemap, reCAPTCHA. Test active and historic anchors as applicable.
- [ ] Validate administrator and visitor permissions, profile visibility, comment moderation and language-dependent paths.
- [ ] Verify article editing, media WebP, logo fallback, resource loading and RSS paths.
- [ ] Restore a database backup containing more than 10,000 rows and compare representative values including timestamps.
- [ ] Verify plugin-specific scenarios in the release plugin guide, with safe staging-only mail and IndexNow settings.
- [ ] Check experimental updater status and documentation claims; do not install unapproved updates or enable unattended cron.
- [ ] Check online P0 catalogue and search in a real browser; record console errors and broken paths.

## D — Release gate
- [ ] Resolve or explicitly document all remaining blocking gaps with maintainers.
- [ ] Review and approve P1 before RC1 packaging; compare final package documentation against approved archive.
- [ ] Submit P0 for review and merge; deploy Pages only through the approved maintainer workflow.
- [ ] Record final evidence and decisions in private project tracking, without secrets or personal data.

No test is marked passed until actual evidence exists. Existing Beta 2 Core acceptance does not substitute for documentation acceptance on RC1.

## Preliminary Chromebook artifact inspection (Beta 2)

Use a fresh working directory. Download and extract the outer embedded-preview artifact from the successful workflow corresponding to the documentation revision under review. It must contain the inner ZIP, manifest.json and SHA256SUMS. Obtain the verifier from that same revision. The verifier currently pins Beta 2 Core 81f7032; adapt the pin only after the exact RC1 candidate is selected.

```sh
python3 tools/verify_223_artifact.py ~/Downloads/geeklog-2.2.3-embedded-preview --extract ~/geeklog-docs-validation/preview-223
python3 -m http.server 8093 --bind 127.0.0.1 --directory ~/geeklog-docs-validation/preview-223/public_html
```

Open http://127.0.0.1:8093/docs/english/reference-2.2.3/index.html and test catalogue/search, profile_visibility help and deprecated ping_google anchor. Stop the server with Ctrl+C. Do not use the historical staging-222 overlay tool for 2.2.3. This preliminary procedure does not install Geeklog, exercise authenticated contextual help, or establish RC1 acceptance. Do not extract into an existing site directory.
