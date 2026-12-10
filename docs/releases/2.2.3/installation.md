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

## Installer and database versions

The candidate installer declares legacy minimum checks of PHP 5.6.4, MySQL 4.1.3 and PostgreSQL 9.1.7. These are not safe deployment recommendations or a validated runtime matrix. The code version is 2.2.3b2 while the target schema is 2.2.3. The MySQL and PostgreSQL migrations add an index on the likes table's created column if a suitable index does not already exist.

The upgrade maps legacy CKEditor/FCKeditor selections to TinyMCE. It does not establish that every existing editor preference is reset. Review custom RSS output paths after migration.
