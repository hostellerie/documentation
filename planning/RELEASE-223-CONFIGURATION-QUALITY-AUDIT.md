# Core configuration differential quality audit

Baseline v2.2.2; candidate 81f7032e98083fe5dd4ea6a95911f3112e1499f9.

Compared all literal $c->add declarations in public_html/admin/install/config-install.php, grouped by key (including structural keys). 444 distinct keys to 445. Exactly six changed declarations: trackback_enabled, pingback_enabled, ping_enabled, advanced_editor, advanced_editor_name, filemanager_images_ext; one addition profile_visibility. No other literal declaration delta detected. This is not a parser for dynamic configuration or a runtime inventory.

Compared 387 historical English HTML option rows in each revision. Seven rows differ in normalized default/description text: path_site_logo, twitter_login, twitter_consumer_key, twitter_consumer_secret, advanced_editor, advanced_editor_name, filemanager_images_ext. The candidate's HTML retains stale defaults for four booleans and omits the new profile anchor; the preview overlay corrects these. The candidate logo description contradicts itself (absolute versus public-relative path); the overlay removes the contradiction. Provider retirement date is not independently verified and must not be asserted in release guidance.

The Markdown reference contains the seven installer changes plus targeted descriptions. All unchanged historical defaults remain version-scoped. Full comparison of actual runtime defaults, composite subfields, and plugin settings is still pending. No claim of complete semantic parity.

Historical 2.2.2 checks must run on their original documentation revision; current 2.2.3 source intentionally contains revised defaults and one additional anchor.
