# Installation and upgrades — 2.2.3 preview

Use a staging copy, not a production site, to evaluate Beta 2. Obtain the release package from the official project once published and verify its checksum.

## Before upgrading

Back up the entire database and site files, including private configuration, media, custom themes and plugins. Rehearse restoration into an isolated installation. Record the runtime, database engine, plugin versions and site URLs. Check the target release's requirements before proceeding.

The candidate's PHP syntax checks cover PHP 5.6 and 8.1 through 8.5; these are not a runtime support matrix or a recommendation to deploy obsolete PHP. PostgreSQL testing is targeted, not exhaustive. The final minimum PHP, extensions and database versions remain subject to source and runtime review.

## Upgrade from 2.2.2 or Beta 1

Use the matching full distribution or an explicitly applicable differential package, then run the native installer at `admin/install/index.php`. Do not apply an arbitrary differential to a different source version. Beta 1 to Beta 2 requires the native installer; the experimental updater does not support file removal.

The installer migrates legacy editor settings and removes known retired editor files. Investigate any remaining obsolete files before removing them; do not blindly delete custom resources.

After the upgrade, verify database version, login, articles, media, active plugins, custom RSS paths and error logs. Remove the installer directory as directed by the release instructions. If a critical check fails, stop and restore the matching database and files together.

## New installation

Follow the bundled installer, keep private system files outside the public web root, and grant only the necessary filesystem and database permissions. Replace default credentials and verify visitor and administrator access. Exact wizard fields and runtime requirements will be reviewed for RC1.