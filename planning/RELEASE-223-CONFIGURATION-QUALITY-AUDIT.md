# Core configuration differential quality audit

Baseline v2.2.2; candidate 81f7032e98083fe5dd4ea6a95911f3112e1499f9.

Compared all literal $c->add declarations in public_html/admin/install/config-install.php, grouped by key (including structural keys). 444 distinct keys to 445. Exactly six changed declarations: trackback_enabled, pingback_enabled, ping_enabled, advanced_editor, advanced_editor_name, filemanager_images_ext; one addition profile_visibility. No other literal declaration delta detected. This is not a parser for dynamic configuration or a runtime inventory.

Compared 387 historical English HTML option rows in each revision. Seven rows differ in normalized default/description text: path_site_logo, twitter_login, twitter_consumer_key, twitter_consumer_secret, advanced_editor, advanced_editor_name, filemanager_images_ext. The candidate's HTML retains stale defaults for four booleans and omits the new profile anchor; the preview overlay corrects these. The candidate logo description contradicts itself (absolute versus public-relative path); the overlay removes the contradiction. Provider retirement date is not independently verified and must not be asserted in release guidance.

The Markdown reference contains the seven installer changes plus targeted descriptions. All unchanged historical defaults remain version-scoped. Full comparison of actual runtime defaults, composite subfields, and plugin settings is still pending. No claim of complete semantic parity.

Historical 2.2.2 checks must run on their original documentation revision; current 2.2.3 source intentionally contains revised defaults and one additional anchor.

## Composite settings review

Compared all 14 literal composite declarations with the 60 corresponding Markdown help entries: mail_settings (8), user_login_method (4), default_permissions_story/topic/block (12), autotag_permissions_* (32), likes_block_permissions (4). All 60 anchors exist. Mail values match after representing false as 0 and empty string as empty; authentication booleans match. Permission labels match the numeric defaults using 3 = Read-Write, 2 = Read-Only for content permissions, and 2 = Use, 0 = No Access for autotags. The two historical capitalization variants of No access do not change meaning. This is a static source/documentation comparison, not a runtime authorization test. Placeholder SMTP credentials are not deployment recommendations.

The full 388-row documented-default CI check passed at 5b278e6 (run 48684324917). The independent artifact verifier and extraction step passed at c6dd476 (run 48710053698).
