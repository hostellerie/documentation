# Publishing and media — 2.2.3 preview

TinyMCE replaces CKEditor in this candidate. Existing editor configuration is migrated by the native installer; verify the selected editor after upgrading. The classic editing mode remains available.

## Editing an article

Create an article using the normal administration interface, select the intended topic and access permissions, enter the title and content, preview, and save. Check the public article as a visitor. Repeat with the classic editor if your site uses it.

## Media library

The native media library replaces obsolete Rich Filemanager entry points. WebP support and centralized logo handling are part of the candidate. Test uploading, selecting and displaying a representative image in staging, and confirm that existing media still resolves after upgrading.

Do not assume every file type is accepted or every role can upload. Exact limits, allowed formats, permissions, storage paths and UI labels need source and browser verification for RC1. Do not expose private files through the public media library.

## Comments

Check preview, submission, moderation and editing with representative permissions and languages. A French moderation translation mitigation is included; it does not establish full legacy ISO encoding compatibility.