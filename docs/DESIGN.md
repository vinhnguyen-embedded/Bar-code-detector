# Barcode Detection System design

The [Dashboard](ui-reference/dashboard.png) defines the visual direction. The [all-screens reference](ui-reference/all-screens.png) guides the individual workflows. The sidebar stays in view with a pale blue highlight on the current page. The Dashboard pairs the HCMUT logo with a small Tk Canvas illustration of a scanner and parcel. The running app calculates the product count and the number of nonempty category names, ignoring case and surrounding whitespace.

## Color

The shared palette lives in `src/ui/theme.py`.

| Role | Color |
| --- | --- |
| Workspace / surface / white | `#EFF3F8` / `#F8FAFD` / `#FFFFFF` |
| Sidebar / sidebar hover / active | `#516E87` / `#44627C` / `#CCE1EF` |
| Primary / hover / pressed | `#386F8D` / `#30647F` / `#28546D` |
| Accent / border / focus | `#B9DAE9` / `#DCE4ED` / `#286A94` |
| Primary / secondary text | `#2C3C55` / `#566A81` |
| Success / danger | `#306D55` / `#A13D49` |

Use text and status color together. The primary and sidebar fills are darkened from the brief for white-text contrast. Use the dedicated focus token on light surfaces and a white outline on sidebar controls. Use green for success and red for errors and destructive actions.

## Typography and layout

Use Segoe UI with Segoe UI Semibold for headings and action labels, and the Tk system family as a fallback. Theme roles are 24px title, 20px hero, 16px section, 22px statistic, 14px body/navigation/buttons, 13px field/table, and 12px caption at 96 DPI. Tk fonts use point sizes and system DPI on Windows. Check names with Vietnamese diacritics when taking screenshots.

Use 4, 8, 12, 16, 20, 24 and 32px spacing increments as the baseline. The sidebar is 224px wide, page insets are nominally 24px, and common cards use 20px padding. Cards have a 15px corner radius and a narrow cool shadow. Buttons have a 9px radius, a 40px minimum height and an 18px outline icon when applicable. Fields use pale borders and a darker focus border. Tables have a pale header, 40px minimum rows, right-aligned prices and a blue selection. Home and form content can scroll vertically when space is limited. Scan previews preserve the source aspect ratio. Decorative illustration yields to the hero content at narrow widths.

## Interaction and behavior

- Buttons and navigation use a 120ms hover delay, immediate pointer press feedback and 85ms keyboard press feedback. Navigation changes pages immediately. Toasts enter over approximately 200ms and dismiss automatically.
- Enable operations only when their prerequisites are present. Error copy stays beside the relevant form or scan result. For destructive actions, show the selected product and focus Cancel in the confirmation dialog.
- Run barcode processing in the existing OpenCV pipeline on a worker. Poll from Tk with `after()` and apply results to the active page on the main thread.
- Preserve add-by-image, update lookup, product listing and confirmation before deletion. Keep original barcode strings for database operations, including leading zeroes. Prices accept the same integer semantics, within the SQLite signed 64-bit range. Expiry remains text to preserve existing records.
- Read real data for counts and filtering. Keep the existing schema and database APIs. Use a temporary database for test writes.
