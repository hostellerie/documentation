# Administration and updates — 2.2.3 preview

## Backup and recovery

The candidate fixes TIMESTAMP quoting and a database backup truncation at 10,000 rows. Do not rely on archive existence alone: restore a backup into a separate database and compare representative counts and content, especially large tables. Keep files and database snapshots together.

## Experimental Core Update Manager

The candidate contains experimental update tooling, with Stable and Preview channels. Keep it disabled for production use pending maintainer approval. The administration opt-in is read-only in the candidate; do not infer a production automatic update facility.

Laboratory transitions to simulated future builds are not published releases. Format 1 supports adding and replacing files, not deleting them. Upgrades that require removal of retired files must use the native installer. Verify the trusted source, signed metadata, compatibility and preflight results before any future authorized update. Keep a manual recovery path. Unattended cron updates are not a supported workflow in this candidate.

## Dependencies

Candidate versions include TinyMCE 8.11.1, DOMPurify 3.5.0, PHPMailer 7.5.0, jQuery UI 1.14.2 and CookieConsent 3.1.1. CKEditor and obsolete Rich Filemanager entry points are retired. Review final versions, notices and source availability against the release archive. Dependency scans do not guarantee absence of vulnerabilities.

Review custom RSS paths following migration and test outbound mail with your own authorized configuration. Never publish credentials in support logs.