# Translations: a game in several languages

The client translates texts with gettext `.po` files, one file for each language. A script marks a text with `_("...")`, the server offers the files, and each player reads the game in the language they chose. Checked against the client 7.030 and the server of the same date.

- [Quick start](#quick-start)
- [How it works](#how-it-works)
- [File names and language codes](#file-names-and-language-codes)
- [The .po file](#the-po-file)
- [Translating in a client script](#translating-in-a-client-script)
- [Changing the language](#changing-the-language)
- [Texts that come from the server](#texts-that-come-from-the-server)
- [Names](#names)
- [Traps](#traps)
- [When a text stays in English](#when-a-text-stays-in-english)

## Quick start

1. Choose a name for the texts of your server, the **domain**. Take one that no other server uses, such as `myserver`.
2. Make a folder `translations` in the server's main folder `levels/` and put one file for each language in it: `levels/translations/myserver_pt.po`, `levels/translations/myserver_es.po`.
3. Add a line to `config/foldersconfig.txt` (the folder configuration of the Remote Control). Without it the server does not send the files, and the default configuration does not have it:

   ```text
   file translations/*.po
   ```

4. Write the texts, in UTF-8:

   ```po
   msgid ""
   msgstr ""
   "Content-Type: text/plain; charset=UTF-8\n"

   msgid "Shop"
   msgstr "Loja"

   msgid "You bought %s for %d coins."
   msgstr "Você comprou %s por %d moedas."
   ```

5. Load the domain in a weapon that every player has, and use `_()`:

   ```gs2
   //#CLIENTSIDE
   function onCreated() {
     loadtranslation("myserver");
     player.chat = _("Shop");
   }
   ```

The first time, the file is still on its way when `onCreated` runs, so this shows `Shop` once. [Below](#translating-in-a-client-script) is the form that handles that.

## How it works

- The original text is the key. `_("Shop")` looks for `Shop` among the loaded files of the player's language and gives the translation, or the same text when there is none. Nothing breaks when a translation is missing, and English needs no file.
- `loadtranslation("myserver")` looks for `myserver_<code>.po`, with the code of the language in use. When the client has the file it loads it at once and asks the server for a newer one. Otherwise it asks the server for the file and loads it when it arrives.
- The client keeps the files in `levels/translations/` of its own folder and loads **all** files of the player's language from there when it starts, also those of other servers.
- When a file changes on the server, the players who asked for it get the new one while they play, and `onTranslationUpdated` is raised.
- Only text that goes through `_()` is translated. The client does not translate the text of a control, a sign or a chat line by itself.

## File names and language codes

The name is `<domain>_<code>.po`, in lower case. The code comes from how the **name of the language** starts:

| Language name starts with | Code |
| --- | --- |
| `ger` | `de` |
| `po` | `pt` |
| `ne`, `hol` | `nl` |
| `sw`, `sv` | `se` |
| `ko`, `co` | `kr` |
| anything else | its first two letters |

So the languages the client always offers have these files:

| Language | File | Language | File |
| --- | --- | --- | --- |
| `Deutsch` | `myserver_de.po` | `Nederlands` | `myserver_nl.po` |
| `English` | none needed (`myserver_en.po`) | `Norsk` | `myserver_no.po` |
| `Español` | `myserver_es.po` | `Português` | `myserver_pt.po` |
| `Français` | `myserver_fr.po` | `Svenska` | `myserver_se.po` |
| `Italiano` | `myserver_it.po` | | |

- The codes are not always the usual ones: Swedish is `se`, not `sv`, and Korean is `kr`, not `ko`.
- There are no regions. `myserver_pt-br.po` is never loaded: Brazilian and European Portuguese share `pt`.
- `Polski` starts with `po` and gets `pt`. For Polish use the language name `Pl` and the file `myserver_pl.po`.
- `Spanish` gives `sp`, but `Español` gives `es`. Take the names from `installedlanguages` and do not make up your own.
- A file for another language that the client has in its folder adds that language to `installedlanguages`, written as its code with a capital: `myserver_ja.po` adds `Ja`. A player who does not have the file yet does not see it there, so offer such a language in your own menu.

## The .po file

Programs such as Poedit write this format. The client reads a part of it:

| In the file | What the client does |
| --- | --- |
| `msgid "text"` | The original text. Upper and lower case do not matter in the search. |
| `msgstr "text"` | The translation. An empty one counts as missing. |
| `msgid ""` or `msgstr ""` followed by lines in quotes | The lines are joined to one text, without a line break between them. |
| `\n`, `\r`, `\t`, `\"`, `\'`, `\\` | The usual characters. The backslash of any other pair is dropped. |
| `msgid_plural`, `msgstr[0]`, `msgstr[1]` | `_()` always gives `msgstr[0]`. **Plural forms are never used.** |
| `msgctxt` | Ignored. Two entries with one `msgid` are one entry, and the last one wins. |
| `#` comments, `#, fuzzy` | Skipped. An entry marked fuzzy **is used**. |
| The header (`msgid ""` at the top) | Not needed by the client; keep it for the editor. |

**The number of `%` signs must be the same** in the original and in the translation, or the entry is dropped without a message. This protects `format`. It also counts the sign in `50%`, and `%%` counts as two.

Save the file as UTF-8 without a byte order mark. `.mo` files are not read.

## Translating in a client script

A window has to be made again, or its texts set again, when the language or a file changes. Keep the texts in one function and call it from both events:

```gs2
//#CLIENTSIDE
function onCreated() {
  loadtranslation("myserver");
  makeWindow();
}

function makeWindow() {
  new GuiWindowCtrl("MyShop_Window") {
    profile = "GuiBlueWindowProfile";
    x = 100;
    y = 100;
    width = 260;
    height = 120;
    new GuiTextCtrl("MyShop_Info") {
      profile = "GuiBlueTextProfile";
      x = 20;
      y = 40;
      width = 220;
      height = 20;
    }
  }
  setTexts();
}

function setTexts() {
  MyShop_Window.text = _("Shop");
  MyShop_Info.text = format(_("You have %d coins."), player.gralats);
}

// The player chose another language
function onPlayerLanguageChanges(pl, language) {
  setTexts();
}

// The file arrived or changed
function onTranslationUpdated(domain) {
  if (domain == "myserver") setTexts();
}
```

Both events are needed. When the player changes the language, `onPlayerLanguageChanges` comes at once; if the client does not have the file of that language yet, `onTranslationUpdated` follows when it has arrived.

- **Translate whole sentences.** Write `format(_("%s joined the guild."), temp.who)`, not `temp.who @ _(" joined the guild.")`, because the order of words differs between languages. When the values change places, number them: `"%2$s ... %1$s"`.
- **Translate the pattern, not the result.** `_(format("You have %d coins.", 5))` looks for `You have 5 coins.`, which is in no file.
- **One or many** is up to the script, since plural forms are not used: `temp.n == 1 ? _("1 coin") : format(_("%d coins"), temp.n)`.
- **A text in a variable** works too: `_(temp.key)`. Tools that collect the texts from scripts do not find it, so put the text into the `.po` file by hand.
- **Leave room.** Translations are often longer than English. Measure with [`gettextwidth`](client-globals-screen-input-gui.md#text-measuring-and-wrapping) or let the text wrap.
- **HTML pages**: put the translated text into the page, `Page.setvar("title", _("Shop"));`, and set it again in the two events. See [templates](gui-html-ctrl.md#templates).

## Changing the language

`$pref::game::language` is the name of the player's language, such as `Português`, not its code. Any client script may assign it. The client then saves it with the settings, loads the files, tells the server and raises `onPlayerLanguageChanges`. It holds for every server, so change it only when the player asks for it.

The client starts in **English** until the player chooses a language: the language of the operating system is not read on any platform now. A menu in your game helps, because many players never open the one on the login screen:

```gs2
//#CLIENTSIDE
function onCreated() {
  new GuiPopUpMenuCtrl("MyLanguage_Menu") {
    profile = "GuiBluePopUpMenuProfile";
    x = 20;
    y = 20;
    width = 140;
    height = 24;
  }
  temp.languages = installedlanguages.tokenize(",");
  for (temp.i = 0; temp.i < temp.languages.size(); temp.i++)
    MyLanguage_Menu.addrow(temp.i, temp.languages[temp.i]);
  MyLanguage_Menu.text = $pref::game::language;
}

function MyLanguage_Menu.onSelect(id, text) {
  $pref::game::language = text;
}
```

`player.language` gives the name and `player.languagedomain` the code (`pt`, `de`, ...), on the client and on the server.

## Texts that come from the server

**`_()` on the server does not translate**: it returns its text. There is no `loadtranslation` there either. Two ways work.

**Send the original text and let the client translate it.** This is the better way: all texts stay in the `.po` files and the server does not need to know the language.

```gs2
function onActionServerSide(command) {
  if (command == "buy") {
    // ... check the price, take the coins, give the item ...
    triggerclient("weapon", this.name, "message", "You bought %s for %d coins.", "Sword", 50);
  }
}

//#CLIENTSIDE
function onActionClientSide(command, pattern, item, price) {
  if (command == "message")
    player.chat = format(_(pattern), _(item), price);
}
```

**Choose the text on the server** when no client script shows it, such as a private message or a sign from `say2`:

```gs2
function onCreated() {
  this.welcome_en = "Welcome!";
  this.welcome_pt = "Bem-vindo!";
  this.welcome_es = "Bienvenido!";
}

function onPlayerChats() {
  if (player.chat != "/hello") return;
  temp.text = this.("welcome_" @ player.languagedomain);
  if (temp.text == "") temp.text = this.welcome_en;
  player.sendpm(temp.text);
}
```

- The client sends its language with its first data after the login. In `onPlayerLogin` the server may still have the language of the last visit, or `English` for a new player. When the client sends another one, the server raises `onPlayerLanguageChanges(player, language)` right after it.
- A script on the server can write `player.language`, but that does not change the language of the client.
- What everyone sees, such as the chat of an NPC, is one text for all when the server sets it. Set it in the client part of the NPC with `_()` to show each player their own.

## Names

| Name | Side | Meaning |
| --- | --- | --- |
| `_(text)` | both | The translation of the text on the client; the text itself on the server |
| `loadtranslation(domain)` | client | Loads a domain for the language in use and again after every change of the language. A second call with the same domain does nothing |
| `installedlanguages` | client, read only | The names of the languages to choose from, separated by commas |
| `$pref::game::language` | client | The name of the language in use; assigning changes it |
| `player.language`, `player.languagedomain` | both | The name and the code of the player's language |
| `onPlayerLanguageChanges(player, language)` | both | A player's language changed |
| `onTranslationUpdated(domain)` | client | A file of the language in use arrived or changed; `domain` is the name without `_<code>.po` |
| `n_(text)` | server | Returns the text; marks it for tools that collect texts. The client does not have it |
| `getactivelanguage()`, `setactivelanguage(language)` | | Not on Alpaxis |

## Traps

- **Texts are shared between servers.** The client loads the files of all servers into one list, and the first file that knows a text wins. Another server's `Shop` may come before yours. Whole sentences seldom meet; for a short word that must be yours, use a key of your own, such as `_("myserver.shop")`, and then also make a `myserver_en.po`, because a missing key is shown as it is.
- **A word with two meanings** needs two keys, since `msgctxt` is ignored.
- **Keep the original texts in plain ASCII.** The key in the script and in the file must have the same bytes, and accents in a script may be stored in another encoding than those in the file. Translations may use every character of UTF-8.
- **The folder `translations/` beside `levels/`**, which a new server has with empty files such as `deutsch.po`, is not used and its files are not sent. The files belong into `levels/translations/`.
- **Do not use a translated text as data.** Compare and save the original or an id: `if (text == "Buy")` fails for a player who sees `Comprar`.

## When a text stays in English

1. Is the text in `_()`, on the client side?
2. Does `player.languagedomain` give the code in the file name?
3. Does `config/foldersconfig.txt` have `file translations/*.po`, and is the file in `levels/translations/`?
4. Did the client get the file? `echo` in `onTranslationUpdated` shows it in the log (F2).
5. Is the `msgid` the same text, with the same spaces and line breaks?
6. Do the original and the translation have the same number of `%` signs?
7. Is the control's text set again after the file has arrived?
