# Plugins and development — 2.2.3 preview

## Bundled plugins

The six Core plugins retain these Beta 2 versions: Calendar 1.1.9, Links 2.1.8, Polls 2.2.1, Spam-X 1.3.6, Static Pages 1.7.3 and XML Sitemap 2.0.4. reCAPTCHA is also bundled; verify its exact version and documentation separately. Versions and changes must be reconciled again for RC1.

Test each enabled plugin on staging before upgrading a production site. Verify install/upgrade, permissions, configuration help, language selection and representative public and administrative actions.

## Extension compatibility

The candidate fixes preservation of Core language variables during legacy plugin upgrades. Plugin authors should nevertheless keep language data independent of Core globals and test upgrades using the actual supported releases.

Review integrations that depend on CKEditor or Rich Filemanager; do not assume the old interfaces still exist. Test TinyMCE integration, classic editing and media selection as applicable. Confirm theme rendering and logo handling with the target version. Existing CTL and API guides remain version-scoped to 2.2.2 until reviewed.

Do not infer compatibility of independently distributed plugins from the Core release. Consult their own release notes and test the exact archive.

## RC1 review

Reconcile plugin versions, configuration keys/defaults, contextual anchors, autotags, permissions, API signatures and schema against the exact RC1 source. Preserve historical help until replacement is validated.

## XML Sitemap and reCAPTCHA migration

XML Sitemap 2.0.4 removes the obsolete ping_google configuration and old xmlsitemap.pings timestamps. Do not confuse this with IndexNow. Review the remaining URL submission settings for the target release.

reCAPTCHA 1.2.4 preserves existing configuration during legacy migration and supplies fallback defaults for missing fields. Verify site and secret keys privately, as well as the intended protection settings, after upgrading. Never expose keys in documentation examples.
