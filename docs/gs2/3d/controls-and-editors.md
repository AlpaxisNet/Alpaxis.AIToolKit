# 3D controls and editors

GUI controls that belong to the 3D engine, and the classes for editing the world.

**Not run.** The name labels, the player view, the map overview, the 3D input control and the terraformer are connected but not seen on screen, and the `TerrainEditor` and `WorldEditor` classes are connected and compile but **no editor has been opened in a running client**. The editors and the map overview are **desktop builds only**.

For ordinary GUI controls see [GUI controls and layout patterns](../reference/gui-controls.md).

## GuiGraal3DCtrl

A child of `GuiControl` with no members of its own. It carries the 3D view and holds the game's keyboard focus, which `keydown2` needs. Keys, both mouse buttons, pointer movement and the wheel reach the world through it.

## GuiInputCtrl

A child of `GuiControl` with no members of its own. It raises `onInputEvent` (device, key or action).

## GuiShapeNameHud

A child of `GuiControl`, placed **inside the 3D view**. It draws names and chat over shapes.

| Member | Type | Meaning |
| --- | --- | --- |
| `alignBottom` | boolean | Align labels by their bottom edge. |
| `chatprofile` | text | Name of the control profile for chat. |
| `damageAlignBottom` | boolean | Align damage text by its bottom edge. |
| `damageOffset` | text | Damage text offset as a 2D point. |
| `damageTimeout` | number | How long damage text stays. |
| `verticalDamageOffset` | number | Height of damage text above the shape. |
| `useShapeSize` | boolean | Place labels by the shape's size. |
| `fillColor` | color | Label background. |
| `frameColor` | color | Label frame. |
| `maxDistance` | number | Farthest distance a label is drawn at. |
| `showFill` | boolean | Draw the background. |
| `showFrame` | boolean | Draw the frame. |
| `verticalOffset` | number | Height of the label above the shape. |
| `distanceFade` | number | Distance over which labels fade. |

```gs2
new GuiShapeNameHud("Names") {
  position = {0, 0};
  extent = {screenwidth, screenheight};
  showFill = true;
  fillColor = "0 0 0 0.5";
  showFrame = false;
  verticalOffset = 0.3;
  maxDistance = 120;
  distanceFade = 20;
}
View.addcontrol(Names);   // View: the 3D view control
```

The control walks the objects of its group and draws, over each game object that is flagged as named, in sight and not the controlled object itself, its **nickname** in its nickname color (with a shadow), and its chat text. A remote player's object carries a nickname ([Multiplayer](multiplayer.md)).

## GuiPlayerView

A child of `GuiControl` that shows **one shape** the mouse can turn.

| Member | Type | Access | Meaning |
| --- | --- | --- | --- |
| `shape` | text | read, write | Shape file shown. |
| `shapeobject` | object | read | The shown shape object. |
| `modelrotx`, `modelrotz` | number | read, write | Rotation of the model. |
| `cameraz` | number | read, write | Camera height. |
| `ambientcolor` | color | read, write | Ambient light. |
| `lightcolor` | color | read, write | Directional light color. |
| `lightdirection` | text | read, write | Directional light direction. |

```gs2
new GuiWindowCtrl("PreviewWindow") {
  position = {64, 64};
  extent = {260, 300};
  text = "Preview";
  new GuiPlayerView("Preview") {
    position = {8, 28};
    extent = {244, 264};
    ambientcolor = "0.4 0.4 0.4 1";
    lightcolor = "1 1 1 1";
    lightdirection = "0 1 -1";
  }
}
GraalControl.addcontrol(PreviewWindow);
Preview.shape = "chair.dts";
```

## GuiMapOverviewCtrl

A child of `GuiBitmapCtrl` that marks the players on its map picture: objects with the engine's marker flag and a non-empty nickname, with their names. Desktop builds only.

| Member | Type | Meaning |
| --- | --- | --- |
| `mapalpha` | number | Opacity of the map. |
| `pointsize` | number | Size of a player's mark. |

## Terraformer

`new Terraformer(name)` turns greyscale pictures into the heights of the current terrain. A **register** is a numbered slot holding one height map.

| Function | Returns | Meaning |
| --- | --- | --- |
| `loadgreyscale(register, picture)` | boolean | Loads a picture into a register; `loadgrayscale` is the same function. |
| `savegreyscale(register, name)` | boolean | Saves a register as a picture in the terrain folder. |
| `setterrain(register)` | boolean | Applies a register to the terrain and relights it. |

## TerrainEditor

`new TerrainEditor(name)` is a view control (child of `GuiControl`) that edits the terrain with a brush. Attach it to a terrain with `attachTerrain` before anything else; the editor writes to the terrain and sends the changed squares to the server. Desktop builds only.

| Property | Type | Meaning |
| --- | --- | --- |
| `isDirty`, `isMissionDirty` | boolean | Unsaved terrain or mission changes. |
| `renderBorder`, `borderLineMode` | boolean | Draw the block's border, as a line or as walls. |
| `borderHeight` | number | Height of the walls above the highest point. |
| `borderFillColor`, `borderFrameColor` | text | `"r,g,b[,a]"`, each 0 to 255. |
| `selectionHidden`, `renderVertexSelection` | boolean | Hide the selection; draw its vertices. |
| `enableSoftBrushes`, `processUsesBrush` | boolean | Soft brushes; whether `processAction` uses the brush. |
| `brushPos` | text | `"x,y"` of the brush in grid points. |
| `adjustHeightVal`, `setHeightVal`, `scaleVal`, `smoothFactor`, `adjustHeightMouseScale` | number | Values of the height actions. |
| `materialGroup` | integer | Material group of the material actions. |
| `softSelectRadius` | number | Radius of soft selections. |
| `softSelectFilter`, `softSelectDefaultFilter` | text | Falloff filter of soft selections. |
| `paintMaterial` | text | Material the paint action sets. |

| Function | Meaning |
| --- | --- |
| `attachTerrain(name)` | Attaches to the terrain block a variable names; empty for the current terrain. |
| `setBrushType(type)` | `box`, `ellipse` or `selection`. |
| `setBrushSize(width, height)` | 1 to 40 grid points each. |
| `getBrushPos()`, `setBrushPos(text)` | The brush's grid place. |
| `getNumActions()`, `getActionName(index)`, `getCurrentAction()`, `setAction(name)` | The editor's actions. |
| `processAction(name)` | Runs an action on the selection or the brush. |
| `resetSelWeights(selectedOnly)` | Resets the weights of the selection. |
| `undo()`, `redo()`, `clearSelection()` | |
| `getTerrainMaterials()` | The material names of the terrain, as an array. |
| `setTerrainMaterials(names)`, `buildMaterialMap()` | Sets the names; rebuilds the map. |
| `getNumTextures()`, `getTextureName(index)` | The terrain's textures. |
| `pushBaseMaterialInfo()`, `popBaseMaterialInfo()`, `setLoneBaseMaterial(name)` | Keeps and restores the base materials. |
| `markEmptySquares()`, `clearModifiedFlags()`, `mirrorTerrain(type)` | |

The editor raises `onGuiUpdate(brushCount, brushHeight, selectionCount, selectionHeight)` on the control when the brush or the selection changes.

## WorldEditor

`new WorldEditor(name)` is a view control that selects, moves, turns and scales the objects of the level. Its edits are sent to the server as `changenpc` transfers. Desktop builds only.

| Property | Type | Meaning |
| --- | --- | --- |
| `automaticsync`, `isDirty`, `planarMovement`, `boundingBoxCollision`, `objectsUseBoxCenter`, `selectionLocked`, `toggleIgnoreList` | boolean | Behaviour switches. |
| `undoLimit`, `axisGizmoMaxScreenLen` | integer | Undo depth; length of the axis marks in pixels. |
| `dropType` | text | Where a drop puts objects. |
| `projectDistance`, `planeDim`, `mouseMoveScale`, `mouseRotateScale`, `mouseScaleScale`, `minScaleFactor`, `maxScaleFactor`, `rotationSnap`, `nameMaxDistance`, `nameDistanceFade` | number | Distances and scales. |
| `renderPlane`, `renderPlaneHashes`, `renderPopupBackground`, `showMousePopupInfo`, `renderObjText`, `renderObjHandle`, `renderSelectionBox`, `renderNav`, `axisGizmoActive`, `snapToGrid`, `snapRotations` | boolean | What is drawn and snapped. |
| `gridSize` | text | `"x y z"`. |
| `gridColor`, `popupBackgroundColor`, `popupTextColor`, `objectTextColor`, `objSelectColor`, `objMouseOverSelectColor`, `objMouseOverColor`, `dragRectColor`, `faceSelectColor`, `selectionBoxColor` | text | `"r,g,b[,a]"`, each 0 to 255. |
| `objTextFormat` | text | Text drawn at objects, with `%id%`, `%name%`, `%class%`, `%namespace%` (the namespace is always empty here). |
| `selectHandle`, `defaultHandle`, `lockedHandle` | text | Pictures of the object handles. |

| Function | Meaning |
| --- | --- |
| `getSelectedObject(index)`, `getSelectionSize()`, `getSelectionCentroid()` | The selection. |
| `selectObject(object)`, `unselectObject(object)`, `clearSelection()` | |
| `deleteSelection()`, `dropSelection()`, `lightSelection()`, `syncSelection()`, `reloadSelection()` | Act on the selection. |
| `hideSelection(hidden)`, `lockSelection(locked)` | |
| `getMode()`, `setMode(name)` | The editing mode. |
| `ignoreObjClass(names)`, `clearIgnoreList()` | Classes the mouse passes over. |
| `addUndoState()`, `undo()`, `redo()` | |

Events on the control: `onGuiUpdate()`, `onClick(object)`, `onDblClick(object)` and `onRightClick(object)`.

The engine's own font drawing, which the editors' text goes through (object text, the mouse popup), has a glyph tessellator on the desktop builds but not on the web and Android builds. Name labels and the player view use the client's own fonts.
