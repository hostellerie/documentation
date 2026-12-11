# Bundled plugin contextual help audit — 2.2.3 Beta 2

Core reference: `81f7032e98083fe5dd4ea6a95911f3112e1499f9`.

Static comparison of literal `$c->add` keys in plugin install_defaults.php (excluding sg_, fs_, tab_ structural keys) with English desc_ anchors in the respective help HTML. Composite suffix matches are counted as coverage, not proof of every subfield. Counts do not establish runtime or semantic parity.

| Plugin | Keys | Anchors | Unmatched |
|---|---:|---:|---|
| Calendar | 22 | 31 | None |
| Links | 19 | 28 | None |
| Polls | 25 | 40 | None |
| Spam-X | 12 | 12 | None |
| Static Pages | 33 | 41 | langurl_staticpages |
| XML Sitemap | 13 | 17 | None |
| reCAPTCHA | 23 | 23 | None |
| Total | 147 | 192 | 1 |

Static Pages exception: `langurl_staticpages` is an internal hidden setting; it does not require ordinary administrator contextual help. No additional visible setting gap was detected by this heuristic. Historical XML Sitemap ping_google is intentionally retained as a deprecated anchor in the generated English overlay, not an active setting. Japanese files remain unchanged.

Next: verify exact composite field coverage, documented defaults and runtime help URLs on RC1. No runtime test performed.
