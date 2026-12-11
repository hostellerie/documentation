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

## Individual bundled plugin review (Beta 2 candidate)

The following findings are scoped to the comparison of v2.2.2 and 81f7032, not a promise of exhaustive compatibility.

### Calendar 1.1.9
The tracked plugin directory delta is language-only. No new Calendar functionality is established by this review. Verify event creation, editing, display and translated forms during staging.

### Links 2.1.8
The administration editor restores submitted title, URL and description after validation failure, following access checks and escaping restored values. Test invalid submissions and subsequent successful saves, including existing links. Search result handling also changed; review the exact query contract separately.

### Polls 2.2.1
The administration editor validates submitted input shapes and preserves form data after errors, distinguishing existing poll identifiers from legacy generated identifiers. Public comments accept cmt_page with cpage as fallback; undefined message identifiers are ignored. Test new and existing polls, invalid input, permissions, voting and comment pagination.

### Spam-X 1.3.6
Legacy MySQL migrations inspect the primary key and target the composite name/value key. Preflight blocks values longer than 191 characters and duplicates before narrowing the column. SQL errors and failure to record the plugin version are handled as failures. If migration stops, preserve the original database and inspect logs and data on a staging copy; do not silently truncate or delete entries. PostgreSQL behavior must be tested separately.

### Static Pages 1.7.3
Previous/next targets must be published, non-template pages readable by the current user. Navigation URL/title variables and rel=prev/next links respect this check. Structured data uses the page title when present and UTC ISO 8601 timestamps. The administration form distinguishes submitted content from stored content and initializes hit/date display settings from plugin defaults. Test inaccessible navigation targets, drafts, templates, escaping, form recovery and structured data.

### XML Sitemap 2.0.4
The obsolete Google sitemap ping mechanism is removed. IndexNow notifies newly public URLs and formerly public URLs removed or renamed; private items and drafts should not be disclosed. An unreadable or missing sitemap is not evidence that a URL was public. Test publication, rename, withdrawal, deletion and private content in staging; use controlled test endpoints or disable live submissions.

### reCAPTCHA 1.2.4
Legacy migrations merge existing settings before rebuilding configuration. Verify keys privately and test enabled protections after upgrading. Language additions do not imply that all translations have been reviewed.

### Acceptance
These are source-reviewed changes, not newly executed runtime tests. Individual changelogs, exact configuration help coverage and final RC1 versions require further review.
