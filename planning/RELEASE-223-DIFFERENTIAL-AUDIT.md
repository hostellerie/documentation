# Geeklog 2.2.3 — differential documentation audit

11 December 2026. Baseline v2.2.2 → Core 81f7032e98083fe5dd4ea6a95911f3112e1499f9. Both recursive trees returned untruncated. [Complete blob delta](RELEASE-223-FILE-DELTA.tsv): 6548 → 4531 tracked blob paths; 279 added, 284 modified, 2296 deleted (2859 total). Path comparison, not rename detection, package size or exhaustive semantic review.

## Source-confirmed findings

| Topic | Source path at candidate | Required documentation |
|---|---|---|
| Profile visibility #1255 | docs/profile-visibility.md; public_html/admin/install/config-install.php; classes/Upgrade.php | New profile_visibility default 0; 1 registered; 2 owner/admin with user.edit. Existing login gates apply; upgrade adds only if absent. Not a global privacy policy. Add missing desc_profile_visibility in English contextual help. Preserve Japanese pending #1338. |
| Editor | config-install.php; classes/Upgrade.php | Fresh advanced_editor true vs false; name tinymce vs ckeditor. Upgrade maps CKEditor/FCKeditor names and default, not evidence that all existing editor preferences are reset. |
| Trackback/pingback/ping | config-install.php | Fresh defaults false vs true; do not infer all upgraded sites reset. |
| Media | system/classes/Media/MediaLibrary.php; config-install.php | WebP added to image extension default; Root/Filemanager Admin/filemanager.admin vs story.edit/story.submit restricted to image library; browse-only, demo and disabled settings; upload limit MB, overwrite and excluded directories. Public root containment. Document actual permission checks rather than relying on group labels alone. |
| Logo | system/classes/SiteLogo.php | Configured existing relative public path, /images/logo.png, theme override, current/default theme fallback; png/svg/webp/jpeg/gif. No arbitrary absolute URL. |
| XML Sitemap | plugins/xmlsitemap/install_defaults.php; install_updates.php; public_html/docs/{english,japanese}/xmlsitemap.html | Remove ping_google and old xmlsitemap.pings; preserve historical link as deprecated tombstone if required; distinguish IndexNow. |
| reCAPTCHA | plugins/recaptcha/config.php; install_updates.php | 1.2.4; merge existing settings before legacy migration; fallback defaults when missing; no credentials in examples. |
| Likes | sql/updates/{mysql,pgsql}_2.2.2_to_2.2.3.php | created index if suitable existing index absent; MySQL BTREE, PG valid nonpartial B-tree. |
| Installer | public_html/admin/install/classes/Common.php; Upgrade.php | code version 2.2.3b2 vs schema 2.2.3; maintenance separation; allow-listed cleanup, manual review of remaining unknown files, RSS path warning. |
| Requirements | Common.php; system/composer.lock | Installer constants PHP 5.6.4/MySQL 4.1.3/PostgreSQL 9.1.7 are legacy gates, NOT supported runtime recommendations. PHPMailer v7.5.0 lock PHP >=5.5.0; full dependency/runtime matrix pending. |
| Core updater | public_html/admin/coreupdates.php; system/updates; docs/development/core-update-* | Root and explicit core_update_status=true; GET only status (code/schema/PHP); no update check/install from UI. CLI lab and format 1 limits. |
| X OAuth | public_html/docs/english/config.html | Candidate documents OAuth 1.0a only; new OAuth2 PKCE apps unsupported; external retirement schedule independently verify before publishing. |

## Legacy help comparison
Distinct regex-detected name/id values: English config 450→450, Japanese 449→449, unchanged sets; both lack desc_profile_visibility. XML Sitemap English and Japanese 23→22, removed desc_ping_google only. Counts include non-help identifiers, not interchangeable with historic 387 help IDs / 449 anchors. Four changed legacy HTML files only. reCAPTCHA help unchanged. Preserve all other legacy bytes until reviewed. Full contextual link and semantic parity audit still pending.

## Remaining coverage by guide
- Installation: review install/migrate/upgrade, SQL, packaging full/differential, runtime/extension matrix.
- Administration: profile policy, cache clearing, mail/SMTP, backup fixes (#1298/#1300), permissions, RSS, experimental update status.
- Publishing: editor/media/logo, articles, comments/moderation, blocks, likes, search, user settings.
- Plugin guide: Calendar language-only path changes; Links functions/admin; Polls admin/templates; Spam-X functions/SQL; Static Pages services/functions/admin; XML Sitemap config/updates/class; reCAPTCHA migration/languages. Exact individual changelogs pending.
- Development: changed plugin.class, config.class, URL/validator/resource, cache, structured data, authentication, XML/RPC and theme classes; source-level API and example review pending. CTL guide remains scoped to 2.2.2 until checked.
- Reference: SQL fresh schema and migrations, likes index, code/schema separation. Language validation tool and translation changes (22 Core paths).
- Third-party dependencies: removed 532 editor paths, 1338 filemanager paths, 412 system/vendor paths and 14 public_html/vendor paths. Do not infer exact security coverage from counts.

## Follow-up — English contextual help
The release builder corrects four fresh-install defaults in English config.html, adds desc_profile_visibility, and restores desc_ping_google as a deprecated help anchor in English xmlsitemap.html. All existing anchors and other legacy bytes are retained, including Japanese. A separate versioned configuration delta guide is built from Markdown. Full canonical configuration reconciliation and runtime help navigation remain pending.

## Acceptance
This is a complete path/blob inventory plus targeted source-content audit, not exhaustive review of all 284 modified files. Update release supplement now; next integrate canonical navigation/search and reconcile configuration help against actual admin links; verify individual plugin changes and runtime matrix. No Core changes, no Pages publication, no new runtime tests. RC1 rebase and review required.