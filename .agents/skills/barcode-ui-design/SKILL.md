---
name: barcode-ui-design
description: Design, implement, or review this project's native Tkinter barcode screens using the approved blue-gray references.
---

# Barcode UI design

Inspect both approved references in docs/ui-reference and read [the shared design system](../../../docs/DESIGN.md). The Dashboard governs the visual direction. Reuse the shared components and theme in src/ui.

- Use the centralized blue-gray tokens, Segoe UI roles, 4px spacing rhythm, 24px page insets, 20px common card padding, and 18px outline icons. Keep the sidebar stable with a pale current-page highlight.
- Apply hover, pressed, disabled and focus treatments to actions. Use 120ms hover delay, about 85ms keyboard press feedback and about 200ms toast entry. Schedule feedback with Tk after(). Keep navigation immediate.
- Keep fields labeled and tables readable with right-aligned prices, row hover and selection. Pair status color with text, keep keyboard focus visible and start destructive confirmations with focus on Cancel. Verify Vietnamese names and the smallest supported window.
- Keep OpenCV off the event loop and update widgets on the Tk thread. Preserve barcode detection, decoding, lookup, CRUD operations, stored products and the SQLite schema. Use real database counts and exercise writes with a temporary database.
