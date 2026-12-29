# Voice chat (Alpaxis)

> The push-to-talk key preference, the emoticon preference, the output device and voice recognition were not re-checked against a live client.

Players talk through their microphones. The client records and encodes the voice, the game server passes it on to the players near the speaker, and each listener hears every speaker on a stream of their own, quieter with distance. Scripts control it from both sides: the client side has preferences, functions and voice recognition, the server side has three player members, one function, two events and three server options.

Where each name is also listed: client preferences in [client variables](client-globals-variables.md#audio), client functions in [client sound](client-globals-files-sound-net.md#voice-chat), player members in [the player object](server-objects-player.md#voice-chat), events in [server events](server-globals-events.md#voice-chat-events).

## How it works

1. While `$pref::audio::microon` is true and the client is connected, the client records the microphone at 16 kHz mono in frames of 20 ms.
2. A frame is sent when the voice is loud enough (**voice activation**, the default) or while the push-to-talk key is held. Each frame is one Opus packet (24, 16 or 12 kbit/s by the quality setting), sent as base64.
3. The server keeps the frame in the speaker's last 30 seconds (for `player.savevoice()`) and passes it on **unchanged** to the players in the speaker's range. It never decodes the voice.
4. While frames are being sent, the speaker's own client shows `emoticonmicro.png` over its player as an emoticon (renewed every 0.5 seconds), unless `$pref::audio::microemoticon` is `false`.
5. Each listener plays each speaker on a stream of their own with a small jitter buffer and packet loss concealment, at `$pref::audio::voicevolume`, fading with distance to silence at the edge of the speaker's range. A speaker's stream is closed after 3 seconds without a frame.

Voice chat works on Windows, Linux, Android and the web client. On Android the player is asked for the microphone the first time it records. On the web client the quality setting has no effect (the voice is about 19 kbit/s). On Linux the client needs the system library `libopus.so.0` (`libopus0`).

## Client side

Everything here is for scripts after `//#CLIENTSIDE`.

### Preferences

Every value is saved with the player's settings and read back at the next start.

| Preference | Type | Default | Meaning |
| --- | --- | --- | --- |
| `$pref::audio::microon` | boolean | `false` | Whether the microphone records. Scripts can read it everywhere; **writing only works on the Login server**, elsewhere the write is ignored. |
| `$pref::audio::voicevolume` | integer | `100` | Volume of other players' voices, 0..100; `0` plays none (and closes the streams). It existed before voice chat. |
| `$pref::audio::microactivatebyvolume` | boolean | `true` | `true`: sends while the microphone is loud enough. `false`: sends only while `setmicrokeypressed(true)` holds. |
| `$pref::audio::microactivationlevel` | integer | `50` | Level 0..100 from which voice activation sends; it keeps sending for half a second (25 frames) after the voice falls below it. Clamped to 0..100. |
| `$pref::audio::microvolumefactor` | integer | `64` | Microphone gain, 1..100; `64` leaves the samples as recorded. Clamped to 1..100. |
| `$pref::audio::choosenvoicecodec` | integer | `-1` | Quality: `0` high (24 kbit/s), `1` medium (16), `2` low (12). `-1` picks by the players in the level: up to 2 high, up to 6 medium, more low. Clamped to -1..2. |
| `$pref::audio::microinputdevice` | integer | `0` | The microphone's number in `getmicroinputdevices()`; a number that does not exist is the default microphone. Changing it while recording switches microphone. |
| `$pref::audio::micronoisesuppression` | boolean | `false` | Removes background noise from the recorded voice before it is sent. |
| `$pref::audio::voiceoutputdevice` | integer | `-1` | The output's number in `getvoiceoutputdevices()` that voice chat plays through; `-1`, or a number that does not exist, plays it with the other sound. |
| `$pref::audio::microkey` | integer | `0` | The key code of the push-to-talk key (set in the F3 options' Voice tab); holding it sends while `microactivatebyvolume` is `false`. `0` is none. |
| `$pref::audio::microemoticon` | boolean | `true` | Whether the player shows `emoticonmicro.png` while talking; `false` leaves it to scripts (`onStartedTalking`). |

A microphone that does not open is tried again every 2 seconds.

```gs2
//#CLIENTSIDE
// Login server only: turn the microphone on, with push-to-talk
$pref::audio::microon = true;
$pref::audio::microactivatebyvolume = false;
```

### Functions

| Function | Returns | Behaviour |
| --- | --- | --- |
| `setmicrokeypressed(pressed)` | none | Only in scripts of the Login server since client 7.038. Holds (`true`) or releases (`false`) the push-to-talk key. It sends only while `$pref::audio::microactivatebyvolume` is `false`. The key in `$pref::audio::microkey` does the same by itself; this is for an on-screen button or a key of the script's own. |
| `getmicrogain()` | integer | The loudest microphone level, 0..100, **since the last call**, for a level meter and for choosing `microactivationlevel`. `0` while the microphone is off. |
| `getmicroinputdevices()` | array | The names of the microphones, in the order `$pref::audio::microinputdevice` numbers them from 0. |
| `getvoiceoutputdevices()` | array | The names of the sound outputs, in the order `$pref::audio::voiceoutputdevice` numbers them from 0. |
| `mutevoice(account, muted)` | none | Mutes (`true`) or unmutes (`false`) an account's voice **for this player only**; the server still passes it on to everyone else. Not case sensitive. Kept until the program ends (not saved). |
| `isvoicemuted(account)` | boolean | Whether this player muted that account with `mutevoice`. |

```gs2
//#CLIENTSIDE
function GameControl.onKeyDown(keycode) {
  if (keycode == 86) setmicrokeypressed(true);    // V
}

function GameControl.onKeyUp(keycode) {
  if (keycode == 86) setmicrokeypressed(false);
}
```

```gs2
//#CLIENTSIDE
// A level meter and the list of microphones
function onTimeout() {
  MicLevel.setprogress(getmicrogain() / 100);
  settimer(0.05);
}

for (temp.device: getmicroinputdevices()) echo(temp.device);
```

```gs2
//#CLIENTSIDE
// Toggle the mute of one account
mutevoice("Account", !isvoicemuted("Account"));
```

### Traps

- `microon` is writable only from the Login server's scripts. A weapon or NPC of a game server that assigns it changes nothing.
- A muted account's frames are dropped on arrival, so unmuting does not replay what was said.
- `getmicrogain()` resets itself at every call: two scripts calling it share the reading.

### Voice recognition

Recognizes the microphone on the player's computer; nothing is sent anywhere. It works whether or not voice chat is on. It needs `$pref::audio::voicerecognition` on and phrases given by a script with `setvoicewords`.

- **Model.** The model of the language chosen at login is downloaded the first time and kept in `voicemodels/<locale>/`. Languages, folders and download sizes, read from the client's table: English `enUS` 40 MB, Deutsch `deDE` 45 MB, Español `esES` 38 MB, Français `frFR` 41 MB, Italiano `itIT` 48 MB, Nederlands `nlNL` 39 MB, Português `ptPT` 31 MB, Svenska `svSE` 290 MB. A language not in that list has no model (state `nomodel`). The recognizer itself, the Vosk 0.3.45 library, is downloaded with the first model: 15 MB on **Windows x64** (`voicemodels/vosk-win64-0.3.45/`) and 7 MB on **Linux x64** (`voicemodels/vosk-linux-x86_64-0.3.45/`). The client's table has no library for other systems or processors (Android and ARM are not in it).
- **When it listens.** While the voice is above `microactivationlevel` (`$pref::audio::voicerecognitionopen`), or only while its own push-to-talk key is held.

| Function or event | Behaviour |
| --- | --- |
| `setvoicewords(phrases)` | Sets the phrases to listen for, an array or one text; an empty array stops recognition. A phrase is words separated by spaces, matched without regard to case; `*` alone stands for any words, and `*` inside a word for any letters. When no phrase has a `*` the recognizer only hears those phrases, which is the most accurate; with a `*` it hears free speech and matches the phrases against it. |
| `getvoicerecognitionstate()` | `off`, `nomodel` (no model for the language), `waiting` (on, but no script listens for phrases), `downloading`, `loading`, `ready` or `failed`. |
| `setvoicerecognitionkeypressed(pressed)` | Holds or releases recognition's push-to-talk key from a script. |
| `getvoicemodelsize()` | An integer: the megabytes the model of the login language (with the library, when that is not here yet) **still needs to download**. `0` when it is already here or the language has no model. |
| `onVoiceWord(text, phrase)` | Called in the player's client weapons, in the NPCs around the player, and for `catchevent` on the universe, when a phrase is found: `text` the words heard, `phrase` the phrase of `setvoicewords` it matched, as given. |
| `onVoiceModelProgress(language, received, size, file)` | Called the same way while the recognizer or the model downloads: the login language, the bytes received, the size (`0` while unknown) and the file; `received` equals `size` once it ended. |

| Preference | Default | Meaning |
| --- | --- | --- |
| `$pref::audio::voicerecognition` | `false` | Whether the microphone is recognized. Readable everywhere; writing only works on the Login server. |
| `$pref::audio::voicerecognitionopen` | `true` | Listens while the voice is above `microactivationlevel`; `false` only while the push-to-talk key is held. |
| `$pref::audio::voicerecognitionkey` | `0` | The key code of recognition's push-to-talk key; `0` is none. |

```gs2
//#CLIENTSIDE
function onCreated() {
  setvoicewords({"snowball", "shoot the wall", "cast *"});
}

function onVoiceWord(text, phrase) {
  if (phrase == "snowball") throwSnowball();
  else if (text == "shoot the wall") shootWall();
  else if (phrase == "cast *") castSpell(text.substring(5));
}
```

## Server side

Everything here is for server-side scripts (NPC-Server): see [the player object](server-objects-player.md#voice-chat) for the members and [server events](server-globals-events.md#voice-chat-events) for the events.

### Range

`player.voicerange` is the distance in tiles within which **other** players hear the player. `-1` (the default) uses the server option `voicerange` (32 unless set). `0` is everyone the player's level area reaches (the level, or the nearby levels of a gmap), at full volume. The distance is measured in tiles across the whole gmap when the level is on a gmap, in the level otherwise. A listener hears the voice fade **linearly** with distance and silent at the edge; the listener's own `voicevolume` still applies. `voicerange` is not saved with the account, and the server never sends a speaker's voice back to the speaker.

A frame is also limited to the players inside the speaker's communication range (the same test the server uses for player-to-player messages), whatever the voice range says.

### Moderation

- `player.voicemuted = true` makes the server drop the player's voice: nobody hears it, it is not recorded for `savevoice()`, and the talking events are not raised. It is not saved with the account; set it again at login for a lasting mute.
- `player.savevoice()` saves the player's voice of the last 30 seconds as an Ogg Opus file in the server's `logs/voice` folder, named after the account and the UTC time (`logs/voice/account_20261216-224000.opus`), and returns that path; it returns an empty text when the player said nothing in that time. Characters of the account that are not valid in a file name become `_`. The file opens in common players. Silences are left out, so the file is the talking only.

```gs2
// A report command: keep the evidence, then mute
function onActionServerside(temp.command, temp.target) {
  if (temp.command == "reportvoice" && player.isstaff) {
    temp.pl = findplayer(temp.target);
    if (temp.pl == null) return;
    temp.file = temp.pl.savevoice();
    temp.pl.voicemuted = true;
    echo(player.account @ " muted " @ temp.pl.account @ "; voice saved to " @ temp.file);
  }
}
```

### Server options

In `config/serveroptions.txt` (group "weapons and combat"); they are added to the default server's options too.

| Option | Default | Meaning |
| --- | --- | --- |
| `novoicechat` | `false` | `true` refuses voice chat on the whole server: the voice a client sends is not passed on. |
| `voicerange` | `32` | The range in tiles of players whose `player.voicerange` is `-1`. `0` is the whole level area. A negative value reads as `0`. |
| `voicechatlevels` | (empty) | The levels and gmaps voice chat works in, comma-separated, `*` and `?` allowed, case-insensitive; a player's frames are dropped when neither the level's name nor its gmap's name matches. Empty means everywhere. |

A script can read them as `serveroptions.voicerange` (see [game variables](server-globals-game.md#variables)).

### What the server drops

A frame is ignored, without any message, when: `novoicechat` is on; the sender is not a normal game client (an RC, for instance) or is in no level; `player.voicemuted` is true; the level (or its gmap) is not in `voicechatlevels`; the frame is empty or longer than 400 characters; it is not valid base64; or the sender already sent 60 frames in the same second (real time is 50 a second).
