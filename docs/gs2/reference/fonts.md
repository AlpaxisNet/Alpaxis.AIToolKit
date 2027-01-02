# Fonts of a server

A server can bring its own fonts. Everything that draws text by a font name can use them: `showtext()`, GUI controls, GuiML texts and HTML windows.

## Format

Fonts are TrueType files with the ending `.ttf`. Other endings, such as `.otf` or `.woff`, are not looked for.

## Upload a font

1. Name the file in lower case, without spaces: `pixelfont.ttf`. Take a name that no usual font has, because a font of that name on the player's system is used before yours.
2. Upload it to a folder of the server, for example `fonts/`.
3. Give the folder a line in the folder configuration, so that the server finds the file by its name:

```
file    fonts/*.ttf
```

The client downloads the font the first time a script uses it. The text appears in it as soon as it is there.

## Use it

The name of the font is the name of the file without `.ttf`:

```gs2
//#CLIENTSIDE
function onCreated() {
  showtext(200, 30, 30, "pixelfont", "", "Hello");
  changeimgvis(200, 4);
}
```

In a GUI profile it is `fonttype`:

```gs2
new GuiControlProfile("PixelProfile") {
  fonttype = "pixelfont";
  fontsize = 18;
}
```

A font size goes from 1 to 192. In an HTML window `@font-face { font-family: "Pixel"; src: url(pixelfont.ttf); }` gives the file a name for `font-family`, see [GuiHtmlCtrl](gui-html-ctrl.md).

## Bold and italic

A style has a file of its own next to the first one. Without it the plain file is used.

| Style | File |
| --- | --- |
| plain | `pixelfont.ttf` |
| bold, `b` | `pixelfontbd.ttf` |
| italic, `i` | `pixelfonti.ttf`, or `pixelfontit.ttf` |
| bold and italic, `bi` | `pixelfontbi.ttf` |

Upload only fonts whose license lets you pass them on: every player who sees the text downloads the file.
