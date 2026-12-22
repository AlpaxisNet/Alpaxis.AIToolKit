# GUI Skin Image Formats

The file layouts of the images used by a profile's `bitmap`. They were measured from working templates. What each piece does in game was inferred from its shape, and items marked **unconfirmed** have not been verified.

## General rules

- The color of the top-left pixel is the separator. Cells are split by that exact color, so every separator pixel must stay identical.
- Draw new art only inside the cells. Cell sizes and the image size are the format.
- A piece that is repeated or stretched must be uniform or seamless along that direction. Put ornaments only in pieces drawn once.
- Coordinates below are zero-based, as `columns x rows`.

## Window, 64x200

Cells: 12 window buttons of 15x14 (columns 0, 16 and 32; rows 1, 16, 31 and 46: close, maximize, restore and minimize rows, with three state columns). Title bar: left 23x24, right 24x24 and repeated middle 15x24, active at row 61 and inactive at row 86. Sides 6x24 (columns 0 and 7, row 111). Bottom: corners 6x6 (columns 20 and 52) and middle 24x6 (column 27), row 111. Fill 64x64 at row 136. A 128x400 version of the same idea also exists.

## Button, 31x120

Four states stacked, state `n` starting at row `1 + 30n`. Each state is a 9-slice: columns 0 to 12, 14 to 16 (repeated) and 18 to 30; rows 12, 3 (repeated) and 12. State order is **unconfirmed**.

## Scroll, 107x184, or 107x119 without background

| Row | Cells | Content |
| --- | --- | --- |
| 1 | 6 of 17x17, every 18 columns | Up arrow (normal, pressed, disabled), then down arrow |
| 19, 26, 33 | 3 of 17x6 each | Vertical thumb top, middle (repeated) and bottom; columns are states |
| 40 | 3 of 17x6 | Vertical track (repeated) |
| 47 | 6 of 17x17 | Left arrow, then right arrow |
| 65 | 12 of 6x17, every 7 columns | Horizontal thumb left, middle and right, then track; three states each |
| 83 | 3 of 18x18, then 3 of 15x17 | Corner box and popup arrow (**inferred use**) |
| 102, 108, 114 | 9 of 5x5 at columns 0, 6 and 12 | Frame 9-slice |
| 120 | 64x64 | Background fill; only in the version with background |

## Check box 13x56 and radio 13x54

Four 13x13 cells at rows 1, 15, 29 and 43 (the last radio cell is 11 tall). The order used is unchecked, checked, unchecked disabled, checked disabled (**unconfirmed**).

## Tab, 35x105

Three states at rows 1, 18 and 35. Each has a top row of 12 and a repeated row of 3, in columns 0 to 6, 8 to 10 (repeated) and 12 to 18. There is no bottom, so the tab joins its page. Below, tab arrows of 17x17 (left at column 0, right at column 18) at rows 52, 70 and 88, one row per state.

## Slider, 23x30

Row 1, 7 tall: track left (columns 0 to 4), repeated middle (6 to 8) and right (10 to 15). Row 9: two thumbs of 11x21 at columns 0 and 12 (normal and highlighted, **inferred**).

## Bitmap border and panels

A profile with `border = 5` and a `bitmap` draws a 9-slice around a control such as `GuiControl` or `GuiBitmapCtrl`.

| Example | Columns | Rows |
| --- | --- | --- |
| Frame, 62x69 | 0 to 25, 27 to 34, 36 to 61 | 1 to 29, 31 to 38, 40 to 68 |
| Large panel, 482x323 | 0 to 35, 37 to 444, 446 to 481 | 1 to 50, 52 to 283, 285 to 322 |

Without separators these are 60x66 and 480x320. Use the engine profile of the control as the base, for example `GuiCheckBoxProfile`, `GuiSliderProfile` or `GuiScrollProfile`. For radio skins, see the note in [GUI profiles](gui-profiles.md).
