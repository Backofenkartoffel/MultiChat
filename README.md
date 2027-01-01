**English** · [Deutsch](README.de.md)

<img src="docs/logo.svg" alt="MultiChat logo" width="96">

# MultiChat

[![version](https://img.shields.io/github/v/release/Backofenkartoffel/MultiChat?label=version&color=9146ff)](https://github.com/Backofenkartoffel/MultiChat/releases/latest) [![downloads total](https://img.shields.io/github/downloads/Backofenkartoffel/MultiChat/total?label=downloads%20total&color=2ea8e5)](https://github.com/Backofenkartoffel/MultiChat/releases) [![downloads latest version](https://img.shields.io/github/downloads/Backofenkartoffel/MultiChat/latest/total?label=downloads%20latest%20version&color=2ea8e5)](https://github.com/Backofenkartoffel/MultiChat/releases/latest) [![Windows](https://img.shields.io/github/actions/workflow/status/Backofenkartoffel/MultiChat/windows.yml?branch=main&label=Windows)](https://github.com/Backofenkartoffel/MultiChat/actions/workflows/windows.yml) [![Linux](https://img.shields.io/github/actions/workflow/status/Backofenkartoffel/MultiChat/linux.yml?branch=main&label=Linux)](https://github.com/Backofenkartoffel/MultiChat/actions/workflows/linux.yml) [![license](https://img.shields.io/badge/license-MIT-53fc18)](LICENSE)

**Twitch, Kick, YouTube and TikTok in one chat window.** Read, chat and moderate without jumping between tabs. For Windows and Linux.

### [Download for Windows](https://github.com/Backofenkartoffel/MultiChat/releases/latest/download/MultiChat-Setup.exe) · [Download for Linux](#linux) · [Tools for OBS](https://github.com/Backofenkartoffel/MultiChat-OBS-Tools)

**Getting started:** Install, enter a channel, done. **You don't need to sign in to read along.**

| | Read | Write | Moderate | Video |
|---|:---:|:---:|:---:|:---:|
| **Twitch, Kick** | ✅ | ✅ | ✅ | ✅ |
| **YouTube** | ✅ | ✅ complicated setup | ✅ | ✅ |
| **TikTok** | ✅ unofficial | – | – | – |

## Preview

Click a line to see the feature.

<details name="preview" open>
<summary><b>Chat and moderation</b></summary>

All chats run in one window. Delete, timeout and ban work right on the message, with a quick “Sure?” first. Subs, bits, Kicks and redeemed channel points stand out in color.

![Chats from four platforms in one window, a spammer gets a timeout, then subs, bits, Kicks and channel points show up in color in chat and under Events](docs/chat.gif)

</details>

<details name="preview">
<summary><b>Switch streamers</b></summary>

The channel list shows your favorites and who you follow, with viewer counts. One click switches to another streamer, another one hides or shows the mod tools.

![Switching from one streamer to the next in the channel list, then the mod tools are hidden and shown again](docs/streamer.gif)

</details>

<details name="preview">
<summary><b>Emotes</b></summary>

Emotes from Twitch, Kick, BetterTTV, FrankerFaceZ and 7TV, with favorites. A Kick emote only goes to Kick.

![A Kick emote is added to the favorites and to the message, which then only goes to Kick](docs/emotes.gif)

</details>

<details name="preview">
<summary><b>Suggestions and commands</b></summary>

Emotes, names and commands show up while you type. Tab inserts them, Enter still sends your message.

![While typing, matching emotes appear above the text field, then a spammer gets a timeout with the /timeout command](docs/typing.gif)

</details>

<details name="preview">
<summary><b>Polls</b></summary>

`/poll` starts a poll. Viewers type a number in chat, and MultiChat counts the votes from all platforms together. With the source “MultiChat Poll” in OBS, your viewers see the bars grow live.

![A poll is created, the votes from four platforms fill the bars, then the result is posted in chat](docs/poll.gif)

</details>

<details name="preview">
<summary><b>Replies and insults</b></summary>

Replies to you and @mentions stand out. For mods, MultiChat can also mark insults in over 30 languages and show what they mean. Nothing is censored in chat, the asterisks are only in this picture.

![A reply and a mention are framed, three insults in different languages are marked with a warning label, then the two switches in the settings](docs/highlights.gif)

</details>

<details name="preview">
<summary><b>Video</b></summary>

Watch the stream alongside, drag the size, place the chat below, right or left.

![The line between video and chat is dragged, the chat changes sides](docs/video.gif)

</details>

<details name="preview">
<summary><b>Design</b></summary>

Ten themes from plain to XP and Terminal, accent colors and transparent glass with adjustable frosting.

![Switching between dark, light, OLED black and glass, then the frosted glass gets blurrier step by step, finally Neon, Terminal, XP, Pixel and Pastel](docs/design.gif)

</details>

<details name="preview">
<summary><b>Animations</b></summary>

Messages, bars, lists and windows glide smoothly. Every animation has its own switch, plus one for all of them.

![Messages glide into the chat, the top bar and sidebar slide in and out, the settings grow out of their button](docs/animation.gif)

</details>

<details name="preview">
<summary><b>Docks in OBS</b></summary>

MultiChat right inside OBS Studio, with its own streamer, design and mod view. Events and the mod log each have a dock of their own. Chat, viewer count and polls can also be shown on stream as sources, and the “Multichat Dockmanager” switches between dock layouts, for example for streaming and recording.

![OBS Studio with three MultiChat docks on the right: events with subs, bits, Kicks and a raid, the mod log below, and the chat](docs/obs-docks.png)

The top bar folds away, the viewer counts stay visible.

![OBS Studio with the theme MultiChat Dark: the menu Multichat Dockmanager is open, the scene shows the chat and the viewer count](docs/obs-tools.png)

![The narrow dock: chat with a highlighted user, the top bar folds away and comes back](docs/obs-dock.gif)

</details>

<details name="preview">
<summary><b>Backup</b></summary>

Save all settings to a file encrypted with your password, and restore them on another computer. Sign-ins are not included.

![The Backup tab in the settings with fields for the password and buttons to save and to open a backup](docs/backup.png)

</details>

<details name="preview">
<summary><b>Usage and memory limit</b></summary>

Four performance profiles from “Very low” to “High” set animations and emotes to match your computer in one step. If you like, the top bar shows how much CPU and memory MultiChat uses and how many messages come in. You can set a memory limit and stop animated emotes. The “Both” tab shows the mod log and events together.

![The usage next to the platforms at the top, the mod log and events in one list on the right](docs/usage.png)

</details>

<details name="preview">
<summary><b>Streaming mode</b></summary>

Accounts, credentials and deleted messages disappear, so nothing shows up on stream.

![Streaming mode hides private details](docs/streaming-modus.gif)

</details>

<sub>All names, messages, emotes and the desktop behind the glass are made up.</sub>

## Install

### Windows

Download [MultiChat-Setup.exe](https://github.com/Backofenkartoffel/MultiChat/releases/latest/download/MultiChat-Setup.exe) and run it. A wizard asks whether you want only MultiChat or the OBS Tools as well, and where to put it. Run the file again later to repair, add the OBS Tools or remove everything. You can change the location at any time in the settings under “General”, MultiChat then moves itself. The file is not signed. If Windows warns you about it, continue with “More info” and “Run anyway”.

Some virus scanners, including Microsoft Defender, may report the file as suspicious. This is fairly common for unsigned programs that unpack themselves on start. Only download MultiChat from here. If you are unsure, read the code and [build the file yourself](#build-it-yourself).

### Linux

Get the right file from the [downloads](https://github.com/Backofenkartoffel/MultiChat/releases/latest).

| System | File | Install |
|---|---|---|
| Ubuntu 22.04 or newer, Debian 13, Mint, elementary OS, Pop!_OS | `multichat_…_all.deb` | double-click or `sudo apt install ./multichat_*_all.deb` |
| Fedora | `multichat-….noarch.rpm` | `sudo dnf install ./multichat-*.rpm` |
| openSUSE Tumbleweed | `multichat-….noarch.rpm` | `sudo zypper install --allow-unsigned-rpm ./multichat-*.rpm` |
| Arch, Manjaro and others | `MultiChat-…-linux.tar.gz` | unpack, run `./install.sh`. If something is missing, it tells you the command. |

<details>
<summary><b>More about Linux</b></summary>

![MultiChat on Linux with rounded corners and window buttons arranged by the desktop](docs/linux.png)

- **Window buttons:** Your desktop decides on which side they are and in which order.
- **Glass theme:** Transparency works almost everywhere, frosted glass only where the desktop offers it (Pantheon, KDE).
- **Icon next to the clock:** KDE, Cinnamon and XFCE show it, GNOME only with the “AppIndicator” extension. Without the icon, the X quits the app.
- **Old computers:** The chat needs hardly any power. Video, animated emotes (above all from 7TV) and TikTok need much more. Emotes can be turned off under “Chat”.
- **OBS dock:** Windows only for now. If there is demand, it can be built for Linux too, [just write](https://github.com/Backofenkartoffel/MultiChat/issues).

</details>

### macOS

Not available yet, but in the works: a first version is being tested.

### Updates

When a new version is out, an “Update to …” button appears at the top. One click is enough, your settings and sign-ins are kept. Under “Updates” in the settings you can also update directly or ignore a version. With .deb and .rpm the system asks for your password.

## Set up

| You want to | What you need |
|---|---|
| **read** | just the channel name, entered in the settings under “Streamers” |
| **chat** | to sign in to the platform once |
| **moderate** | to be signed in, and the streamer must have made you a mod. Not needed in your own channel. |

There are two ways to sign in, you choose one per platform. Chat is only read and written through one of them at a time, so nothing arrives or is sent twice.

**Popout chat (Windows only):** Easier to set up, but uses more memory and CPU. MultiChat opens the popout chat of Twitch, Kick or YouTube invisibly in the background and reads and writes through it. The program needs your login directly for this: you sign in in a window on the real site of the platform. MultiChat does not read your password, and the sign-in stays on your PC. The video then uses your account too, as far as the platform allows it. For that, MultiChat sets the tracking protection of its own built-in browser to “Basic” while you are signed in this way. Deleting single messages does not work this way, and on YouTube no mod actions.

You can also use the popout sign-in just as an addition: reading and writing then stays official, and it only adds what the platforms don't offer officially, for example who you follow on Kick and your pulled Kick emotes.

**Official way:** Uses few resources and has all mod actions. For this you create a free “app” on the platform once:

<details>
<summary><b>Twitch</b></summary>

Create an app at https://dev.twitch.tv/console/apps/create (redirect URL `http://localhost`, category Chat Bot, client type Public). Enter the client ID and click “Sign in to Twitch”.

Twitch requires two-factor authentication on your account for this.

</details>

<details>
<summary><b>Kick</b></summary>

Create an app at https://kick.com/settings/developer (redirect URL `http://localhost:8765/kick/callback`). Permissions: read user, read channel, write to chat, ban, moderate chat messages. Enter the client ID and secret and click “Sign in to Kick”.

Kick requires two-factor authentication on your account for this.

</details>

<details>
<summary><b>YouTube</b> (complicated, only for writing and moderating)</summary>

The setup is cumbersome because Google requires your own project for it. You don't need it for reading. You need a free Google project once:

1. [Create a Google project](https://console.cloud.google.com/projectcreate).
2. [Enable the YouTube Data API v3](https://console.cloud.google.com/apis/library/youtube.googleapis.com).
3. [Set up the consent screen](https://console.cloud.google.com/auth/overview): pick any name, your email address, audience **External**. You can skip the scopes.
4. [Create an OAuth client ID](https://console.cloud.google.com/auth/clients/create), **not an API key**: that can only read. If Google asks “What data will you be accessing?”, choose **User data**.
5. Application type **Web application**. Under “Authorized redirect URIs”, enter exactly `http://localhost:8765/youtube/callback`. Leave “Authorized JavaScript origins” empty.
6. Enter the client ID and client secret in MultiChat under Settings, YouTube. Never share the secret.
7. In the Google console, under [Audience](https://console.cloud.google.com/auth/audience), click **Publish app**. Otherwise your sign-in expires every week.
8. Click “Sign in to YouTube” in MultiChat. Google warns about an unverified app. That is your own app: **Advanced**, then continue.

**Daily limit:** Google allows 10,000 points per day. A ban or timeout costs 200, a message 20, so that is about 50 bans at most. On very busy days you can hit the limit, and writing and moderating only work again the next day. For more, you have to [apply to Google and pass an audit](https://developers.google.com/youtube/data/guides/quota_and_compliance_audits). Reading always keeps working.

</details>

## What MultiChat can do

**Chat**
- Several streamers as profiles, switched with one click at the top left. Colored dots show who is live where.
- Live status and viewer count for each platform
- Emotes from Twitch, Kick, BetterTTV, FrankerFaceZ and 7TV, with favorites
- Reload button (F5): video, chats and channel list, the messages stay. On Windows, a stuck video reloads by itself
- Frame rate of 30, 60 or unlimited. On Windows, 30 also applies to the video of Twitch, Kick and YouTube (streams that broadcast at 60 are then limited to 480p)
- Channel list with the button at the top left: everyone you follow on Twitch and Kick, favorites on top, viewers of all platforms added up. For Kick this needs the popout sign-in
- Search in the channel list also finds channels that are live right now on Twitch, Kick and YouTube. For Twitch this needs the official sign-in
- Sub, mod, VIP and other badges as text or as the platform's icons, including the streamer's own sub badges
- Suggestions while typing: emotes, names after @ and commands after /
- Arrow up in the text field brings back what you sent before, as in a terminal
- Replies to you and @mentions stand out
- Subs, gifted subs, bits, Kicks and redeemed channel points (Twitch and Kick) in color in the chat and collected under “Events”, along with raids
- When someone celebrates a renewed sub on Kick, the number of months is shown
- Search by name or message, highlight users and words, hide individual people

**Moderation**
- Hover over a message: reply, delete, timeout, ban. MultiChat asks once before doing it.
- Click a name: recent messages, highlight, hide, warn (Twitch only), unban and more
- Optional: mark insults in over 30 languages, with their meaning. Nothing is censored, only mods see it.
- Log with the actions of all mods, on its own or together with the events, “Undo” reverses a ban
- Commands like `/ban`, `/timeout`, `/slow` or `/announce`. `/poll` starts a poll that counts the votes from all chats.
- “Mod off” hides all tools when you just want to watch

**View**
- Video next to or above the chat, freely resizable
- Ten themes: dark, light, OLED black, glass, Pixel, XP, XP dark, Neon, Terminal and Pastel, your own accent color, font size
- Full screen with F11, top bar and sidebar fold away
- Sidebar on the right, left, top or bottom, just drag it there by its arrow
- Animations, switchable one by one or all together
- English and German
- Encrypted backup of all settings to a file, without sign-ins
- Performance profiles from “Very low” to “High” for weak and fast computers, or your own mix
- Usage display and memory limit, both optional

**For streamers**
- **Streaming mode** hides accounts, credentials and deleted messages in case the window is visible on stream
- **OBS docks** (Windows, OBS 32 or newer): chat, events and mod log right inside OBS, plus chat, viewer count and polls as sources for your stream, a manager for dock layouts and nine OBS themes, installed in the settings under “OBS” or [on its own](https://github.com/Backofenkartoffel/MultiChat-OBS-Tools)

<details>
<summary><b>Tips</b></summary>

- **The chat pauses** while the mouse is over it, so you hit the right message. You can turn this off under “Chat”.
- **Emotes:** The smiley next to “Send” opens the picker. The star or a right-click makes an emote a favorite. A message with a Kick emote only goes to Kick, one with a Twitch emote only to Twitch.
- **Resizing:** Drag the lines between chat, video and sidebar, double-click to reset them.
- **“chat only”:** The streamer is offline, but the chat is connected. MultiChat only sees whether someone is live on Twitch if you are signed in there.
- **Icon next to the clock:** The first time you close the window, MultiChat asks whether to keep running in the background. You can change this under “General”.
- **OBS dock:** Sign-ins and streamers are the same as in the app. It remembers its own design, which streamer it shows and whether mod mode is on. There are separate docks for the mod log and for events. If one won't snap into place, untick “Lock Docks” in the “Docks” menu of OBS.

</details>

## About this project

I moderate a multistream and got tired of jumping between four chats. That's how MultiChat started.

I don't know much about coding: AI (Claude) wrote about 98% of the code. The ideas and most of the design are mine, and I try out new versions myself. Every week I try to find bugs and add new ideas.

The code is open source under the [MIT license](LICENSE), so you can read, use and change all of it. Something broken or missing? [Let me know](https://github.com/Backofenkartoffel/MultiChat/issues).

## Privacy

- MultiChat only runs on your computer. There is no server and no tracking. Websites and other user accounts on the same computer have no access to it.
- Sign-ins and settings are stored encrypted on your side: tied to your user account on Windows, in the keyring on Linux. If there is no keyring on Linux, MultiChat says so in the settings.
- It only connects to the platforms you enter (for Kick including its chat service Pusher), to BetterTTV, FrankerFaceZ and 7TV for emotes and to GitHub for updates. The search in the channel list also asks Twitch, Kick and YouTube for the name you type.

<details>
<summary><b>Known limits</b></summary>

- **Kick:** MultiChat reads the chat through the same unofficial access as the Kick website. If Kick changes it, reading may stop working.
- **Chat modes** like slow mode or followers only can only be changed for Twitch, Kick does not offer this.
- **Polls:** Twitch and YouTube only let the streamer start real polls, Kick has no interface for it. So MultiChat counts numbers typed in chat. If you are signed in as the streamer yourself, you can also start a real Twitch poll.
- **Channel points:** On Twitch, MultiChat only sees rewards redeemed with a message, and not their name. Channel points do not appear in the chat source for your stream.
- **YouTube:** Only bans made through MultiChat can be undone.
- **TikTok** has no API for this. MultiChat opens the live page invisibly in the background, without signing in. This takes performance and may stop working.
- **Animations:** If your system is set to reduced motion, they are off until you turn them on.
- **BetterTTV and FrankerFaceZ** only have channel emotes for Twitch. MultiChat also shows them in the same streamer's Kick chat.

</details>

<a id="build-it-yourself"></a>

<details>
<summary><b>Build it yourself</b></summary>

**Windows:** Needs Python 3. `start.bat` runs it straight from the source, `bauen.ps1` builds the setup file. For the OBS plugin, the repo [MultiChat-OBS-Tools](https://github.com/Backofenkartoffel/MultiChat-OBS-Tools) has to be next to it, already built.

```powershell
python -m pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File bauen.ps1
```

**Linux:** `python3 linux/pakete.py` builds .deb and .tar.gz, `linux/multichat.spec` the .rpm, `linux/bauen.sh` a Flatpak for your own use.

**New version:** Raise `VERSION` in `version.py`, build, and upload the files as a release with a matching tag, for example `v1.0.1`. The texts in the code are German, the English ones are in `web/en.json`.

</details>

## License and code signing policy

MultiChat is licensed under the [MIT license](LICENSE). The [OBS Tools](https://github.com/Backofenkartoffel/MultiChat-OBS-Tools) included in the Windows version are licensed under the GPL 2, bundled libraries such as Python, pywebview, Python.NET and WebView2 under their own licenses.

The Windows files are not signed yet, it is planned: [Code signing policy](CODE_SIGNING.md)

---

Questions, bugs or ideas? [Write here](https://github.com/Backofenkartoffel/MultiChat/issues).

<sub>MultiChat is a private project and is not affiliated with Twitch, Kick, YouTube, TikTok, BetterTTV, FrankerFaceZ or 7TV.</sub>
