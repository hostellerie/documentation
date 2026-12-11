# Configuration changes — Geeklog 2.2.3 Beta 2

Defaults below apply to fresh installations, not necessarily existing sites.

| Setting | 2.2.2 | 2.2.3 Beta 2 |
| --- | --- | --- |
| profile_visibility | absent | 0 (Public) |
| advanced_editor | false | true |
| advanced_editor_name | ckeditor | tinymce |
| trackback_enabled | true | false |
| pingback_enabled | true | false |
| ping_enabled | true | false |
| filemanager_images_ext | jpg, jpeg, gif, png, svg | jpg, jpeg, gif, png, webp, svg |
| XML Sitemap ping_google | true | removed |

<a id="desc_profile_visibility" name="desc_profile_visibility"></a>
## User profile visibility
Under Users and Submissions → Login Settings, choose Public (0), Registered Users (1), or Owner and Administrators (2). Existing login restrictions take precedence. Administrators need user.edit; the setting is added only if absent on upgrade. This protects profile rendering, not all user data.

## Editing and media
The native installer maps CKEditor/FCKeditor selections to TinyMCE. Existing preferences should be verified after upgrade. Review the media library's enabled state, permissions, upload limits and allowed extensions. See [Publishing and media](publishing.html).

## Legacy notifications
Trackback, pingback and ping are disabled on new installations. Existing site configuration must be reviewed separately.

<a id="desc_ping_google" name="desc_ping_google"></a>
## XML Sitemap
The obsolete Google sitemap ping option was removed in XML Sitemap 2.0.4. IndexNow is a separate submission mechanism. See [Plugins](plugins.html).

## Verification
Check actual settings after new installation and upgrade. The embedded preview corrects English contextual help for these changes while preserving Japanese translations and existing anchors. Some obsolete links are repaired in the embedded files. Full configuration parity and runtime help navigation remain release gates.
