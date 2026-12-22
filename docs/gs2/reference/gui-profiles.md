# GUI Profiles Reference

GUI profiles define how GUI controls look. By default, controls use a default profile for their type (e.g., `GuiButtonCtrl` uses `GuiButtonProfile`).

## Creating Profiles

```gs2
new GuiControlProfile("MyProfile") {
    fillColor = {255, 0, 0};
    fontColor = {255, 255, 255};
    bitmap = "myEvilImage.png";
    opaque = false;
    transparency = 0.5;
}
```

## Copying Existing Profiles

```gs2
// Copy from existing profile
new GuiButtonProfile("MyButtonProfile") {
    fontsize = 20;
}
```

Typed constructors such as `new GuiButtonProfile`, `new GuiScrollProfile`, `new GuiTextProfile` and `new GuiTextEditProfile` start from that control type's profile. A skinned profile can also be built from `GuiControlProfile` with a `bitmap`.

The name may be written with or without quotes: `new GuiControlProfile(MyProfile)` and `new GuiControlProfile("MyProfile")` both appear in working code.

## Applying Profiles

```gs2
new GuiControl("ControlName") {
    profile = "MyProfile";
}
```

## Profile Attributes

### Layout & Sizing

| Attribute | Type | Description |
|-----------|------|-------------|
| `align` | string | Text justification: "left", "center", "right" |
| `autosizeheight` | boolean | Auto-adjust height to content |
| `autosizewidth` | boolean | Auto-adjust width to content |
| `justify` | string | Same as align |
| `linespacing` | int | Pixels between lines in multiline controls |
| `textoffset` | string | Text offset from top-left, as `"x y"` or `"x,y"`. A negative `y` moves the text up |
| `backgroundinset` | string | Four comma separated values, for example `"-1,-1,-1,-1"` (seen on a scroll profile) |

### Colors

All color values use format: `{red, green, blue, alpha}` (0-255)

| Attribute | Description |
|-----------|-------------|
| `borderColor` | Default border color |
| `borderColorHL` | Border color when active |
| `borderColorNA` | Border color when disabled |
| `fillColor` | Default background color |
| `fillColorHL` | Background color when active |
| `fillColorNA` | Background color when disabled |
| `fontColor` | Default font color |
| `fontColorHL` | Font color when highlighted |
| `fontColorNA` | Font color when disabled |
| `fontColorSEL` | Font color of selected text |
| `fontColorLink` | Font color of links |
| `fontColorLinkHL` | Font color of links when active |
| `fontColorComment` | Font color of comments in a text with `syntaxhighlighting`; without it they have `fontColor` |
| `shadowColor` | Color of text shadow |
| `cursorColor` | Color of cursor (caret) in text box |

#### Colors of a highlighted script

A [`GuiMLTextCtrl`](gui-controls.md#guimltextctrl) or `GuiMLTextEditCtrl` with `syntaxhighlighting = true` takes its colors from the profile:

| Part of the script | Attribute |
|--------------------|-----------|
| keywords | `fontColorHL` |
| built-in names | `fontColorSEL` |
| strings | `fontColorLink` |
| numbers | `fontColorLinkHL` |
| comments | `fontColorComment` |
| everything else | `fontColor` |

#### String color format

Colors can also be strings, with the channels separated by spaces or commas: `"255 255 255"` or `"44,46,44"`. Several attributes can take the same value in one chained assignment:

```gs2
fillcolor = fillcolorhl = fillcolorna = "44 46 44";
```

### Borders

| Attribute | Type | Description |
|-----------|------|-------------|
| `border` | int (0-5) | Border style |
| `borderThickness` | int | Border size in pixels |

**Border Values:**

| Value | Style |
|-------|-------|
| 0 | No border |
| 1 | Single-color border using borderColor |
| 2 | Rectangle using white and borderColorNA |
| 3 | Lowered rectangle using white, fillColor, borderColorNA |
| 4 | Raised rectangle using white, black, borderColor |
| 5 | Bitmap border |

### Font

| Attribute | Type | Description |
|-----------|------|-------------|
| `fontType` | string | Font name, e.g., "Tempus Sans ITC" |
| `fontSize` | int | Font size |
| `fontStyle` | string | Style combination: "b" (bold), "i" (italic), "u" (underline), "s" (strikeout), "c" (centered), "r" (right aligned) |

Example: `"bi"` for bold italic

### Appearance

| Attribute | Type | Description |
|-----------|------|-------------|
| `bitmap` | string | Image template filename. `NULL` removes the skin, leaving the fill colors |
| `opaque` | boolean | If true, transparency is ignored |
| `transparency` | float | Alpha transparency (0 to 1) |
| `textShadow` | boolean | Enable text shadow |
| `shadowOffset` | array | Shadow position as `{offsetx, offsety}` |
| `textGradient` | boolean | The text color fades from `fontColor` to `gradientColor` |
| `gradientColor` | color | Color the text fades to |
| `fillOnlyNonChildArea` | boolean | With `opaque`, fills only the part that no child control covers |
| `overrideStyleFont` | boolean | Uses the font of the profile instead of the one of the GUI style |
| `boxExtent` | string | Size of the box of a `GuiCheckBoxCtrl`, as `"width height"` |

Skins are used by many profile types, including windows, borders, tabs, menus, scroll bars, popups, text edits, checkboxes, buttons and text. Each type expects its own layout inside the image, so start from a template made for that type.

A profile skinned with `bitmap` usually also sets `transparency = 1` and `opaque = 1`.

### Behavior

| Attribute | Type | Description |
|-----------|------|-------------|
| `canKeyFocus` | boolean | Can this control get keyboard focus |
| `modal` | boolean | Can be focused and steals input |
| `mouseOverSelected` | boolean | Mouse hover acts as selection |
| `numbersOnly` | boolean | Only accept numbers |
| `returnTab` | boolean | Enter in a text field also moves to the next field |
| `tab` | boolean | The Tab key stops at the control |
| `focusOnShow` | boolean | The control may take the keyboard when it appears (default true) |

### Functions

| Function | Description |
|----------|-------------|
| `gettextwidth(text)` | Width of a text in the font of the profile, in pixels |
| `gettextheight()` | Height of a line in that font |
| `preloadfont()` | Loads the font now, not when it is first drawn |

### Sound

| Attribute | Type | Description |
|-----------|------|-------------|
| `soundButtonDown` | string | Sound when clicked |
| `soundButtonOver` | string | Sound when hovered |

## Button Text Alignment

Text on a skinned button can render below the center. A working button profile corrects it with a negative vertical offset and centered styles:

```gs2
new GuiControlProfile("MyButtonProfile") {
    bitmap = "my_button.png";
    transparency = 1;
    opaque = 1;
    textoffset = "0 -10";
    align = "center";
    fonttype = "Arial";
    fontsize = 14;
    fontstyle = "cb"; // centered + bold
    fontcolor = "255 255 255";
}
```

The same `textoffset = "0 -10"` is used there on text, checkbox and message profiles. The right value may depend on the font and size, so check it in game.

Style letters can be combined in `fontstyle`, as in `"cb"`.

## Changing Existing Profiles

These run client-side and change profiles that other GUIs already use, including engine ones. Only do it when the change is meant to be global.

```gs2
// Change a built-in profile: here, buttons stop taking keyboard focus
with (GuiButtonProfile) cankeyfocus = tab = false;

// Give an engine control another profile (the chat input)
ChatBar.profile = MyTextEditProfile;

// Walk the controls of an engine GUI (the task bar)
for (temp.control : Serverlist_TaskBar.controls) {
    temp.control.profile.cankeyfocus = temp.control.profile.tab = false;
}
```

`copyfrom(this)` can replace a default profile with a custom one, for example `GuiButtonProfile.copyfrom(this);` inside the new profile's block. It was only seen commented out, so it is untested here. The [definitions database](definitions.json) says `copyfrom` copies all variables and array values from another object, except protected ones.

## Central Profile Script

Projects often create every profile in one client-side weapon, inside a public function so it can be run again:

```gs2
//#CLIENTSIDE

function onCreated() {
    updateProfiles();
}

public function updateProfiles() {
    new GuiControlProfile("MyWindowProfile") {
        bitmap = "my_window.png";
    }
}
```

## Control-Specific Profiles

Each control type has a default profile:

| Control | Default Profile |
|---------|----------------|
| GuiControl | GuiDefaultProfile |
| GuiWindowCtrl | GuiWindowProfile |
| GuiButtonCtrl | GuiButtonProfile |
| GuiTextCtrl | GuiTextProfile |
| GuiTextEditCtrl | GuiTextEditProfile |
| GuiCheckBoxCtrl | GuiCheckBoxProfile |
| GuiRadioCtrl | GuiRadioProfile |
| GuiScrollCtrl | GuiScrollProfile |
| GuiTreeViewCtrl | GuiTreeViewProfile |

## Built-in Blue Profiles

Alpaxis provides a set of blue-themed profiles:

- `GuiBlueWindowProfile`
- `GuiBlueButtonProfile`
- `GuiBlueTextProfile`
- `GuiBlueTextEditProfile`
- `GuiBlueCheckBoxProfile`
- `GuiBlueRadioProfile`
- `GuiBlueScrollProfile`
- `GuiBlueMLTextProfile`
- `GuiBlueMLTextEditProfile`
- `GuiBlueTreeViewProfile`
- `GuiBluePopUpMenuProfile`
- `GuiBlueContextMenuProfile`
- `GuiBlueTextListProfile`
- `GuiBlueTabProfile`
- `GuiBlueTextEditSliderProfile`
- `GuiBlueFrameSetProfile`
- `GuiBlueSliderProfile`
- `GuiBlueProgressProfile`

They are made by scripts, not by the client itself. Making a profile *from* one that does not exist yet, as in `new GuiBlueMLTextEditProfile("MyProfile")`, is a script error; then start from `GuiControlProfile`.

For a custom radio skin, in game neither `new GuiRadioButtonProfile(...)` nor `new GuiRadioProfile(...)` was applied: the control kept the default skin and font color. Basing the profile on `GuiCheckBoxProfile`, under a new name, is the current workaround and is **unconfirmed**. Do not reuse the name of a profile first created with another class, because the client may keep the old object.

## useOwnProfile

When modifying a control's profile directly, use `useOwnProfile = true` to prevent affecting other controls using the same profile:

```gs2
new GuiButtonCtrl("MyButton") {
    profile = "GuiBlueButtonProfile";
    useOwnProfile = true;
    profile.fontColor = {255, 0, 0}; // Only affects this button
    profile.transparency = 1;
}
```

Without `useOwnProfile`:

```gs2
// This affects ALL controls using "MyProfile"
profile = "MyProfile";
profile.transparency = 1;
```

With `useOwnProfile`:

```gs2
// Only affects this control
profile = "MyProfile";
useOwnProfile = true;
profile.transparency = 1;
```

## Styling Control States and Surfaces

Use an individual profile when a single control needs its own typography, background, border, or interaction colors. Button profiles can define normal, highlighted, and disabled appearances separately. Clearing the bitmap and setting `border = 0` creates a flat button surface that can be composed with child labels and badges.

```gs2
new GuiButtonCtrl("RecordRow") {
    profile = "GuiButtonProfile";
    useownprofile = true;
    profile.bitmap = "";
    profile.opaque = true;
    profile.border = 0;
    profile.fillcolor = {34, 36, 40, 255};
    profile.fillcolorhl = {55, 61, 72, 255};
    profile.fillcolorna = {27, 29, 32, 255};
}
```

`GuiControl` can also be used as a surface or decoration by assigning it an individual profile with a fill color. This supports backgrounds, section headers, thin dividers, underlines, and accent strips without requiring a text or button control.

```gs2
new GuiControl("TabUnderline") {
    useownprofile = true;
    profile.opaque = true;
    profile.fillcolor = {224, 190, 117, 255};
    height = 3;
}
```

### Separate a button's appearance from its click area

If a button profile does not draw a custom fill or border reliably, put a non-interactive `GuiControl` surface behind a transparent `GuiButtonCtrl`. Create the surface first, give both controls the same bounds, and keep the button on top. The surface owns the fill and border; the button keeps the text and click behavior.

```gs2
new GuiControl("ActionButtonSurface") {
    useownprofile = true;
    profile.bitmap = "";
    profile.opaque = true;
    profile.border = 1;
    profile.bordercolor = {190, 150, 73, 255};
    profile.fillcolor = {55, 47, 34, 255};
    x = 100;
    y = 40;
    width = 120;
    height = 29;
    active = false;
}

new GuiButtonCtrl("ActionButton") {
    useownprofile = true;
    profile.bitmap = "";
    profile.opaque = false;
    profile.border = 0;
    profile.fontcolor = {255, 232, 184, 255};
    x = 100;
    y = 40;
    width = 120;
    height = 29;
    text = "Refresh";
}
```

Color values use `{red, green, blue, alpha}` channels from `0` to `255`. `alpha` on a GUI control changes that control's overall opacity; profile color alpha and the profile's `opaque` and `transparency` settings affect how its surfaces are drawn. For a window-wide transparency option, apply opacity to the containing control and keep the user's preference in client-side state when appropriate.

Profile values are presentation only: the script changes them as the state changes. For example, a selected tab can use a brighter font color and move an underline, and a selected row can use a different fill from its normal and hover fills. This keeps data and click handling independent of the visual treatment.

## Complete Example

```gs2
// Define custom profile
new GuiControlProfile("CustomWindowProfile") {
    // Background
    fillColor = {40, 40, 60, 255};
    fillColorHL = {50, 50, 70, 255};

    // Border
    border = 4;
    borderColor = {100, 100, 150};
    borderThickness = 2;

    // Font
    fontType = "Arial";
    fontSize = 14;
    fontColor = {255, 255, 255};
    fontStyle = "b";

    // Shadow
    textShadow = true;
    shadowColor = {0, 0, 0, 128};
    shadowOffset = {1, 1};

    // Transparency
    opaque = false;
    transparency = 0.9;
}

// Use the profile
new GuiWindowCtrl("MainWindow") {
    profile = "CustomWindowProfile";
    x = 100;
    y = 100;
    width = 300;
    height = 200;
    text = "Custom Window";
}
```
