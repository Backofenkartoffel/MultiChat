"""Zweiter Weg zu Twitch, Kick und YouTube: ueber deren eigenen Popout-Chat.

Der Nutzer meldet sich in einem sichtbaren Fenster auf der echten Seite der Plattform an. Danach laeuft der Popout-Chat
stumm neben dem Bildschirm. Mitgelesen wird, was die Seite selbst empfaengt, geschrieben wird in ihr Textfeld.
Alle Popout-Fenster und das Hauptfenster teilen sich ein Browser-Profil, damit auch das eingebettete Video das Konto kennt.
Was in Anmeldefeldern steht und welche Schluessel die Seite benutzt, liest MultiChat nicht. Bisher nur fuer Windows.
"""
import itertools
import json
import re
import shutil
import sys
import threading
import time
from collections import deque

import ablage
import bildrate
import youtube
from sprache import tr

AVAILABLE = sys.platform == "win32"
FOLDER = "popout"  # neben daten.json, siehe installer.py
IDLE = 180         # so lange darf niemand nachfragen, bevor ein Fenster zugeht
CHAT = {"twitch": "https://www.twitch.tv/popout/{0}/chat?popout=", "kick": "https://kick.com/popout/{0}/chat",
        "youtube": "https://www.youtube.com/live_chat?is_popout=1&v={0}"}
LOGIN = {"twitch": "https://www.twitch.tv/login", "kick": "https://kick.com/login",
         "youtube": "https://accounts.google.com/ServiceLogin?service=youtube&continue=https%3A%2F%2Fwww.youtube.com%2F"}
HOME = {"twitch": "https://www.twitch.tv/", "kick": "https://kick.com/", "youtube": "https://www.youtube.com/"}
HOSTS = {"twitch": "www.twitch.tv", "kick": "kick.com", "youtube": "www.youtube.com"}
LABEL = {"twitch": "Twitch", "kick": "Kick", "youtube": "YouTube"}

# Laeuft vor den Skripten der Seite. Aufgehoben werden nur Chat-Ereignisse. Von dem, was die Seite sendet, zaehlt nur
# die eigene Chatnachricht, nie die Anmeldung (PASS).
HOOK = r"""(() => {
  if (window !== top || window.__mc) return;
  const out = [], put = (x) => { out.push(x); if (out.length > 3000) out.splice(0, 1000); };
  Object.defineProperty(window, "__mc", { value: out });
  let mine = "";
  const irc = (data) => {
    for (const l of data.split("\r\n")) {
      if (!/ (PRIVMSG|USERNOTICE|CLEARCHAT|CLEARMSG|ROOMSTATE|USERSTATE|NOTICE) #/.test(l)) continue;
      put(l);
      const own = /^(?:@\S* )?:\S+ USERSTATE (#\w+)$/.exec(l); // eigene Nachrichten schickt Twitch nicht an die Verbindung zurueck, die sie gesendet hat
      if (own && mine && l[0] === "@") {
        const nick = (/display-name=([^;]*)/.exec(l)?.[1] || "").toLowerCase();
        put(l.split(" ")[0] + ";tmi-sent-ts=" + Date.now() + " :" + nick + "!" + nick + "@x PRIVMSG " + own[1] + " :" + mine);
        mine = "";
      }
    }
  };
  const kick = (data) => {
    for (const l of data.split("\n")) {
      if (!l.includes('"push"')) continue;
      const p = JSON.parse(l).push, d = p?.pub?.data;
      if (d?.event && /^(chatroom|channel)/.test(p.channel)) put(JSON.stringify({ event: d.event, channel: p.channel, data: d.data }));
    }
  };
  window.WebSocket = new Proxy(WebSocket, { construct(target, args) {
    const ws = new target(...args), host = new URL(args[0], location).hostname;
    const read = host === "irc-ws.chat.twitch.tv" ? irc : /(^|\.)kick\.com$/.test(host) ? kick : null;
    if (read) ws.addEventListener("message", (e) => { if (typeof e.data === "string") try { read(e.data); } catch { /* anderes Format */ } });
    if (read === irc) {
      const send = ws.send;
      ws.send = function (d) { const m = typeof d === "string" && /(?:^|\s)PRIVMSG #\w+ :([^\r\n]*)/.exec(d); if (m) mine = m[1]; return send.call(this, d); };
    }
    return ws;
  } });
  // Den Namen fragt Kicks Seite selbst ab
  if (location.hostname === "kick.com") {
    const get = window.fetch;
    window.fetch = async function (...a) {
      const r = await get.apply(this, a);
      const url = String(a[0]?.url || a[0]);
      if (r.ok && /\/api\/v1\/user(\?|$)/.test(url)) r.clone().json().then((d) => { if (d?.username) window.__who = d.username; }).catch(() => {});
      // Emote-Liste des Chats. Fuer angemeldete Konten stehen auch gezogene und die aus anderen Abos darin
      if (r.ok && /\/emotes\/[\w-]+(\?|$)/.test(url)) r.clone().json().then((d) => { if (Array.isArray(d)) window.__emotes = d; }).catch(() => {});
      return r;
    };
  }
  // Die eigene Seite "Gefolgt" laedt die Liste selbst, hier wird sie nur mitgelesen. Siehe following().
  if (/following/.test(location.pathname)) {
    const get = window.fetch, found = new Map();
    const add = (login, name, views) => { if (typeof login === "string" && !(found.get(login)?.views >= 0 && views == null)) found.set(login, { login, name: name || login, views }); };
    const walk = (x, inside) => {
      if (!x || typeof x !== "object") return;
      if (inside && typeof x.login === "string" && typeof x.displayName === "string") add(x.login, x.displayName, x.stream ? x.stream.viewersCount ?? -1 : null);
      for (const [k, v] of Object.entries(x)) walk(v, inside || /^follow(s|ed|edLiveUsers|edChannels)$/i.test(k));
    };
    Object.defineProperty(window, "__follows", { value: { found, answers: 0 } });
    window.fetch = async function (...a) {
      const r = await get.apply(this, a), url = String(a[0]?.url || a[0]);
      const kick = /\/channels\/followed|\/user\/livestreams/.test(url);
      if (r.ok && (kick || /gql\.twitch\.tv/.test(url))) r.clone().json().then((d) => {
        if (kick) {
          for (const c of d.channels || []) add(c.channel_slug, c.user_username, c.is_live ? c.viewer_count ?? -1 : null);
          for (const c of Array.isArray(d) ? d : Array.isArray(d.data) ? d.data : []) add(c.channel?.slug, c.channel?.user?.username || c.channel?.username, c.viewer_count ?? c.viewers ?? -1);
        }
        else walk(d, false);
        window.__follows.answers++;
      }).catch(() => {});
      return r;
    };
  }
  if (location.hostname === "www.youtube.com") {
    const get = window.fetch;
    window.fetch = async function (...a) {
      const r = await get.apply(this, a);
      if (String(a[0]?.url || a[0]).includes("/live_chat/get_live_chat")) r.clone().text().then(put).catch(() => {});
      return r;
    };
  }
})()"""

DRAIN = r"""(() => {
  const yt = location.hostname === "www.youtube.com";
  if (yt && !window.__all) { // "Top-Chat" laesst Nachrichten weg, der zweite Eintrag zeigt alle
    const all = document.querySelectorAll("yt-live-chat-header-renderer tp-yt-paper-listbox > *")[1];
    if (all) { window.__all = true; all.click(); }
  }
  return JSON.stringify({ host: location.hostname, ready: !!window.__mc && document.readyState === "complete", items: (window.__mc || []).splice(0),
    gone: yt && document.readyState === "complete" && !document.querySelector("yt-live-chat-app, yt-live-chat-renderer") });
})()"""

# Wer angemeldet ist: nur der Name, wie ihn die Seite selbst anzeigt oder ausliefert. "" = niemand
WHO = {
    "twitch": r"""(() => { const m = /(?:^|; )login=([^;]+)/.exec(document.cookie); return m ? decodeURIComponent(m[1]) : ""; })()""",
    "kick": r"""(() => {
      if (location.hostname !== "kick.com") return "";
      if (!window.__asked || Date.now() - window.__asked > 4000) {
        window.__asked = Date.now();
        fetch("/api/v1/user", { headers: { Accept: "application/json" } }).then((r) => r.ok ? r.json() : null).then((d) => { window.__who = d?.username || ""; }).catch(() => {});
      }
      return window.__who || (/(?:^|; )session_token=./.test(document.cookie) ? "?" : "");
    })()""",
    "youtube": r"""(() => { if (location.hostname !== "www.youtube.com" || !window.ytcfg?.get?.("LOGGED_IN")) return "";
      return document.querySelector("yt-live-chat-message-input-renderer #author-name")?.textContent.trim() || "?"; })()""",
}

FOLLOWING = {"twitch": ("https://www.twitch.tv/directory/following/live", "https://www.twitch.tv/directory/following/channels"),
             "kick": ("https://kick.com/following",)}
# Blaettert weiter, bis nichts mehr nachkommt
MORE = r"""(() => {
  const f = window.__follows;
  // Was der Server von Kick schon fertig mitgeliefert hat, laedt die Seite nicht noch einmal: aus den Seitendaten und den Karten lesen
  if (f && location.hostname === "kick.com") {
    const keep = (login, name, views) => { if (login && !(f.found.get(login)?.views >= 0)) { f.found.set(login, { login, name: name || login, views }); f.answers ||= 1; } };
    if (document.readyState === "complete" && !f.read) {
      f.read = true;
      for (const s of document.scripts) if (!s.src && s.textContent.includes("channel_slug")) for (const m of s.textContent.replace(/\\"/g, '"').matchAll(/\{[^{}]*"channel_slug":\s*"[\w-]+"[^{}]*\}/g)) {
        try { const c = JSON.parse(m[0]); if ("user_username" in c) keep(c.channel_slug, c.user_username, c.is_live ? c.viewer_count ?? -1 : null); } catch { /* anderes Format */ }
      }
    }
    for (const n of document.querySelectorAll('[data-testid^="channel-card-"]')) { const login = n.dataset.testid.slice(13); if (!f.found.has(login)) keep(login, n.querySelector("span")?.textContent.trim(), null); }
  }
  for (const n of [document.scrollingElement, ...document.querySelectorAll("main, main *, [class*=scroll]")]) if (n && n.scrollHeight > n.clientHeight + 50 && /auto|scroll/.test(getComputedStyle(n).overflowY + (n === document.scrollingElement ? "auto" : ""))) n.scrollTop = n.scrollHeight;
  return JSON.stringify({ host: location.hostname, path: location.pathname, answers: f?.answers || 0, list: f ? [...f.found.values()] : [] });
})()"""

OPEN_KICK = r"""(() => {
  const seen = (n) => !!n && n.offsetWidth > 0 && n.offsetHeight > 0;
  if (document.readyState !== "complete" || seen(document.querySelector("input[type=password]"))) return "";
  // Der Cookie-Hinweis schliesst die Anmeldung wieder. Dort waehlt der Nutzer selbst, erst danach geht sie auf.
  if ([...document.querySelectorAll("button")].some((b) => seen(b) && /^(reject all|alle ablehnen|i accept|accept all|alle akzeptieren)$/i.test(b.textContent.trim()))) { window.__calm = 0; return "cookies"; }
  window.__calm = (window.__calm || 0) + 1;
  const b = document.querySelector('[data-testid="login"]');
  if (!b || window.__calm < 2 || (window.__opened || 0) > 3) return "";
  window.__opened = (window.__opened || 0) + 1;
  b.click();
  return "auf";
})()"""

FIELD = {"twitch": '[data-a-target="chat-input"][contenteditable=true], textarea[data-a-target="chat-input"]',
         "kick": '[data-testid="chat-input"][contenteditable=true]', "youtube": "yt-live-chat-text-input-field-renderer #input[contenteditable]"}
BUTTON = {"twitch": '[data-a-target="chat-send-button"]', "kick": "#send-message-button, button[data-testid=send-message-button]", "youtube": "#send-button button"}


ORIGINS = {"twitch": ("https://www.twitch.tv", "https://player.twitch.tv", "https://gql.twitch.tv", "https://id.twitch.tv", "https://passport.twitch.tv"),
           "kick": ("https://kick.com", "https://player.kick.com", "https://web.kick.com", "https://id.kick.com"),
           "youtube": ("https://www.youtube.com", "https://accounts.google.com", "https://www.google.com", "https://myaccount.google.com", "https://accounts.youtube.com")}
main = None  # Hauptfenster, setzt server.py vor dem Start
names = {}      # Plattform -> Kontoname, sobald following() ihn gesehen hat
fps = lambda: 0  # Grenze fuer eingebettete Videos, setzt server.py
signed = False  # ist jemand ueber einen Popout-Chat angemeldet?


def folder():
    return ablage.folder() / FOLDER / "konto"


class Failed(Exception):
    pass


class Chat:
    """Ein Popout-Fenster. App, Docks und Quellen teilen es sich."""

    def __init__(self, platform, channel, changed):
        self.platform, self.channel, self.changed = platform, channel, changed
        self.lock, self.writing = threading.RLock(), threading.Lock()
        self.stop, self.again, self.viewers = threading.Event(), threading.Event(), {}
        self.video = ""
        self.room, self.me = [], ""  # Twitch: Kanaldaten und eigener Stand kommen nur beim Beitritt
        self.state, self.seq, self.events, self.window = "connecting", 0, deque(maxlen=3000), None

    def idle(self):
        now = time.monotonic()
        return all(now - t > IDLE for t in list(self.viewers.values()))

    def run(self):
        while not self.stop.is_set():
            try:
                self.watch()
            except Exception as e:  # Fenster weg oder Seite kaputt: neu oeffnen
                print("Popout:", self.platform, repr(e)[:200])
            finally:
                window, self.window = self.window, None
                if self.state == "live":
                    self.state = "connecting"
                close(window)
            for _ in range(60 if self.state == "offline" else 8):
                if self.again.is_set() or self.stop.wait(1):
                    break
                if self.idle():
                    self.stop.set()
            self.again.clear()

    def watch(self):
        import webview.errors
        place = self.channel
        if self.platform == "youtube":
            try:
                place = youtube.find_live(self.channel)
            except youtube.NotFound:
                place = None
            if not place:
                self.state = "offline"
                return
            self.video = place
        self.state = "connecting"
        self.window = open_window(self.platform, CHAT[self.platform].format(place), hidden=True)
        started, asked = time.monotonic(), 0
        while not self.stop.wait(0.3):
            if self.idle():
                self.stop.set()
            if self.stop.is_set() or self.again.is_set():
                return
            try:
                raw = self.window.evaluate_js(DRAIN)
            except webview.errors.JavascriptException:  # mitten im Seitenwechsel
                raw = None
            d = json.loads(raw) if raw else {}
            if not d.get("ready") or d["host"] != HOSTS[self.platform]:
                if time.monotonic() - started > 60:
                    return
                continue
            started = time.monotonic()
            if d["gone"]:
                self.state = "offline"
                return
            self.state = "live"
            if time.monotonic() - asked > 15:  # der Name steht manchmal erst im Chat
                asked = time.monotonic()
                try:
                    name = self.window.evaluate_js(WHO[self.platform])
                except webview.errors.JavascriptException:
                    name = ""
                if name and name != "?":
                    self.changed(self.platform, name[:60], False)
            with self.lock:
                for x in d["items"]:
                    self.seq += 1
                    self.events.append((self.seq, x if self.platform != "youtube" else youtube.events(x)))
                    kind = re.match(r"(?:@\S* )?(?::\S+ )?([A-Z]+) #", x) if self.platform == "twitch" else None  # nur an seiner Stelle, nicht im Text einer Nachricht
                    if kind and kind[1] == "ROOMSTATE":  # spaeter kommt nur noch, was sich aendert
                        self.room = [x] if "room-id=" in x and "followers-only=" in x and "slow=" in x else [*self.room, x][-40:]
                    elif kind and kind[1] == "USERSTATE":
                        self.me = x

    def send(self, text):
        """Tippt in das Textfeld der Seite und schickt ab."""
        with self.writing:
            window, field = self.window, json.dumps(FIELD[self.platform])
            if not window or self.state != "live":
                raise Failed(tr("Der Popout-Chat von {0} lädt noch. Versuch es gleich nochmal.", LABEL[self.platform]))
            ask = lambda js: json.loads(window.evaluate_js(f"JSON.stringify((() => {{ const n = document.querySelector({field}); {js} }})())") or "null")
            content = 'const read = () => (n.value ?? n.innerText).replace(/[\\u200b\\ufeff\\u00a0]/g, " ").trim();'
            if not ask("if (!n) return false; n.focus(); return true;"):
                raise Failed(tr("{0} lässt dich hier gerade nicht schreiben. Bist du über den Popout-Weg angemeldet?", LABEL[self.platform]))
            devtools(window, "Emulation.setFocusEmulationEnabled", {"enabled": True})
            if ask(content + "return read();"):  # von einem gescheiterten Versuch
                self.empty(window)
            devtools(window, "Input.insertText", {"text": text + " "})  # Leerzeichen: schliesst die Vorschlagsliste der Seite
            time.sleep(0.15)
            if not ask(content + "return read();"):
                raise Failed(tr("{0} nimmt die Nachricht nicht an.", LABEL[self.platform]))
            if not ask(f"const b = document.querySelector({json.dumps(BUTTON[self.platform])}); if (!b || b.disabled) return false; b.click(); return true;"):
                key(window, "Enter", 13, "\r")
            for _ in range(12):
                time.sleep(0.15)
                if not ask("if (!n) return true;" + content + "return !read();"):
                    continue
                return
            self.empty(window)
            raise Failed(tr("{0} hat die Nachricht nicht gesendet. Vielleicht ist Slow-Modus, oder nur Follower oder Subs dürfen schreiben.", LABEL[self.platform]))

    @staticmethod
    def empty(window):
        key(window, "a", 65, "", 2)
        key(window, "Backspace", 8, "")


def following(platform, stop):
    """Wem das angemeldete Konto folgt: [{login, name, views}]. views None: nicht live, -1: live ohne Zahl.
    None: nicht angemeldet. LookupError: angemeldet, aber die Seite zeigt keine Liste."""
    found, asked, who, answered, last = {}, False, "", False, None
    for url in FOLLOWING[platform]:
        window = open_window(platform, url, hidden=True, wide=True)  # schmal blenden die Seiten die Listen aus
        try:
            count, still, d = -1, 0, {}
            for _ in range(60):  # alte Rechner brauchen fuer die Seite eine halbe Minute
                if stop.wait(1):
                    return None
                try:  # Mitten im Laden geht jede Abfrage einmal schief. Das naechste Mal klappt es.
                    d = json.loads(window.evaluate_js(MORE) or "{}")
                    if d.get("host") == HOSTS[platform]:
                        answered = True
                        who = window.evaluate_js(WHO[platform]) or who
                except Exception as e:
                    last = e
                    continue
                if d.get("host") != HOSTS[platform] or not d["answers"]:
                    continue
                asked = asked or "following" in d["path"]
                still = still + 1 if len(d["list"]) == count else 0
                count = len(d["list"])
                if still >= (4 if count else 9):
                    break
            for x in d.get("list", []):
                name = str(x["login"]).lower()
                if name not in found or found[name]["views"] is None:
                    found[name] = {"login": name, "name": str(x["name"])[:40], "views": x["views"] if isinstance(x["views"], int) else None}
        finally:
            close(window)
    if who not in ("", "?"):
        names[platform] = who[:60]
    if not answered:
        raise OSError(f"Seite antwortet nicht: {last!r}"[:200])
    if not asked and who:
        raise LookupError(platform)
    return list(found.values())[:1000] if asked else None


def kick_emotes(slug, stop):
    """Die Emote-Liste, wie sie Kicks Chat fuer das angemeldete Konto laedt. None: nicht bekommen."""
    window = open_window("kick", CHAT["kick"].format(slug), hidden=True, wide=True)
    try:
        for _ in range(25):
            if stop.wait(1):
                return None
            try:
                raw = window.evaluate_js("window.__emotes ? JSON.stringify(window.__emotes.map((g) => ({ name: g.user?.username || g.name || '', slug: g.slug || '', emotes: (g.emotes || []).map((e) => [e.id, e.name]) }))) : ''")
            except Exception:  # mitten im Seitenwechsel
                continue
            if raw:
                return json.loads(raw)
    finally:
        close(window)


def key(window, name, code, text, modifiers=0):
    base = {"key": name, "code": "KeyA" if name == "a" else name, "windowsVirtualKeyCode": code, "modifiers": modifiers}
    more = {"commands": ["selectAll"]} if modifiers else {}
    devtools(window, "Input.dispatchKeyEvent", {**base, **more, "type": "keyDown" if text else "rawKeyDown", **({"text": text} if text else {})})
    devtools(window, "Input.dispatchKeyEvent", {**base, "type": "keyUp"})


def forget_cookies(window, origin):
    """Loescht alle Cookies, die diese Adresse bekaeme, ohne ihren Inhalt anzusehen."""
    from System import Action
    form, done, errors = window.native, threading.Event(), []

    def call():
        try:
            jar = form.browser.webview.CoreWebView2.CookieManager
            task = jar.GetCookiesAsync(origin)

            def drop():
                try:
                    for cookie in task.Result:
                        jar.DeleteCookie(cookie)
                except Exception as e:
                    errors.append(e)
                done.set()
            task.GetAwaiter().OnCompleted(Action(drop))
        except Exception as e:
            errors.append(e)
            done.set()
    form.BeginInvoke(Action(call))
    if not done.wait(5) or errors:
        raise Failed(tr("Der Popout-Chat reagiert nicht."))


def devtools(window, method, params):
    from System import Action
    form = window.native
    done, errors = threading.Event(), []

    def call():
        try:
            task = form.browser.webview.CoreWebView2.CallDevToolsProtocolMethodAsync(method, json.dumps(params))
            task.GetAwaiter().OnCompleted(Action(done.set))
        except Exception as e:
            errors.append(e)
            done.set()
    form.BeginInvoke(Action(call))
    if not done.wait(5) or errors:
        raise Failed(tr("Der Popout-Chat reagiert nicht."))


# ---------- Fenster ----------

_kinds = {}  # Titel -> (Plattform, versteckt). Der Titel steht schon fest, bevor pywebview den Browser anlegt.


def kind_of(window):
    return _kinds.get(getattr(window, "title", None))


def lasts(window):
    return window is not None and (window is main or bool(kind_of(window)))


def shown(window):
    """Ein Anmeldefenster, das der Nutzer sehen soll. Alle anderen Nebenfenster laufen still."""
    kind = kind_of(window)
    return bool(kind) and not kind[1]


def hook():
    """Gibt dem Haupt- und den Popout-Fenstern das gemeinsame Profil, alle anderen (TikTok) bleiben ohne Gedaechtnis. Nach Frame.hook() aufrufen."""
    from webview import _state
    from webview.platforms import edgechromium
    edge = edgechromium.EdgeChrome
    make, ready, clear, popup = edge.__init__, edge.on_webview_ready, edge.clear_user_data, edge.on_new_window_request

    def lasting(fn):  # laeuft immer im Fenster-Thread, darum kommt nichts dazwischen
        before, _state["private_mode"] = _state["private_mode"], False
        try:
            fn()
        finally:
            _state["private_mode"] = before

    def new_init(self, form, window, cache_dir):
        if not lasts(window):
            return make(self, form, window, cache_dir)
        place = folder()
        place.mkdir(parents=True, exist_ok=True)
        lasting(lambda: make(self, form, window, str(place)))

    def new_ready(self, sender, args):
        kind = kind_of(self.pywebview_window)
        if not lasts(self.pywebview_window):
            return ready(self, sender, args)
        if args.IsSuccess:
            sender.CoreWebView2.Settings.IsPasswordAutosaveEnabled = False
            sender.CoreWebView2.Settings.IsGeneralAutofillEnabled = False
            _protect(sender.CoreWebView2)
            if self.pywebview_window is main:
                try:
                    bildrate.hook(sender.CoreWebView2, self.form, lambda: fps())
                except Exception as e:  # alte WebView2-Version: dann ohne Grenze
                    print("Bildrate:", repr(e)[:160])
            if kind and kind[1]:
                sender.CoreWebView2.AddScriptToExecuteOnDocumentCreatedAsync(HOOK)
        lasting(lambda: ready(self, sender, args))

    def new_clear(self):
        if not lasts(self.pywebview_window):  # das Profil soll bleiben, sonst waere die Anmeldung weg
            clear(self)

    def new_popup(self, sender, args):
        kind = kind_of(self.pywebview_window)
        if not kind:
            return popup(self, sender, args)
        args.Handled = kind[1]  # Anmelden ueber Google und Co. braucht ein echtes zweites Fenster, der stille Chat keins

    edge.__init__, edge.on_webview_ready, edge.clear_user_data, edge.on_new_window_request = new_init, new_ready, new_clear, new_popup


_count = itertools.count(1)


def _protect(core):
    """Der Tracking-Schutz von Edge sperrt dem eingebetteten Video die Anmeldung. Nur solange es eine gibt, gilt die einfache
    Stufe, sonst die uebliche. Betrifft nur das Profil von MultiChat, nicht den Browser des Nutzers."""
    from Microsoft.Web.WebView2.Core import CoreWebView2TrackingPreventionLevel as Level
    try:
        core.Profile.PreferredTrackingPreventionLevel = Level.Basic if signed else Level.Balanced
    except Exception as e:  # alte WebView2-Version
        print("Tracking-Schutz:", repr(e)[:120])


def set_signed(value):
    global signed
    signed = bool(value)
    form = getattr(main, "native", None)
    if form:
        from System import Action
        form.BeginInvoke(Action(lambda: _protect(form.browser.webview.CoreWebView2)))


def open_window(platform, url, hidden, wide=False):
    import webview
    title = f"MultiChat {LABEL[platform]} {next(_count)}" if hidden else tr("Bei {0} anmelden", LABEL[platform])
    _kinds[title] = (platform, hidden)
    place = {"x": -12000, "y": 0, "focus": False} if hidden else {}
    return webview.create_window(title, url, width=1400 if wide else 460 if hidden else 1100, height=900 if wide or not hidden else 760, **place)


def close(window):
    if window:
        try:
            window.destroy()
        except Exception:
            pass


class Popouts:
    def __init__(self, changed):
        self.lock, self.chats, self.logins = threading.RLock(), {}, {}
        self.closing = threading.Event()  # MultiChat geht zu: keine Fenster mehr oeffnen, sie hielten es offen
        self.changed = changed  # (Plattform, Name): Anmeldung hat sich geaendert, None = abgemeldet

    def poll(self, platform, channel, since, viewer):
        if self.closing.is_set():
            return {"state": "connecting", "video": "", "seq": 0, "items": []}
        with self.lock:
            chat = self.chats.get((platform, channel))
            if not chat or chat.stop.is_set():
                chat = self.chats[platform, channel] = Chat(platform, channel, self.changed)
                threading.Thread(target=chat.run, daemon=True).start()
                since = 0
            chat.viewers[viewer] = time.monotonic()
        with chat.lock:
            # since -1: neu dazugekommen, dann nur ab jetzt. Ist der Zaehler kleiner, ist es ein neues Fenster.
            late = since < 0
            since = chat.seq if late else 0 if since > chat.seq else since
            items = [*chat.room, *([chat.me] if chat.me else [])] if late else [x for n, x in chat.events if n > since]
            return {"state": chat.state, "video": chat.video, "seq": chat.seq, "items": items}

    def leave(self, platform, channel, viewer):
        with self.lock:
            chat = self.chats.get((platform, channel))
            if chat:
                chat.viewers.pop(viewer, None)
                if chat.idle():
                    chat.stop.set()
                    del self.chats[platform, channel]

    def send(self, platform, channel, text):
        chat = self.chats.get((platform, channel))
        if not chat:
            raise Failed(tr("Der Popout-Chat von {0} lädt noch. Versuch es gleich nochmal.", LABEL[platform]))
        chat.send(text)

    def login(self, platform):
        with self.lock:
            if platform not in self.logins and not self.closing.is_set():
                self.logins[platform] = threading.Event()  # gesetzt: der Nutzer sagt, dass er angemeldet ist
                threading.Thread(target=self._login, args=(platform, self.logins[platform]), daemon=True).start()

    def confirm(self, platform):
        if platform in self.logins:
            self.logins[platform].set()

    def waiting(self):
        return list(self.logins)

    def _login(self, platform, sure):
        import webview.errors
        window, name, since = None, "", 0
        try:
            window = open_window(platform, LOGIN[platform], hidden=False)
            gone = threading.Event()
            window.events.closed += gone.set
            while not gone.wait(1) and not self.closing.is_set():
                try:
                    name = window.evaluate_js(WHO[platform]) or ""
                except webview.errors.JavascriptException:
                    name = ""
                since = (since or time.monotonic()) if name else 0
                if not name and platform == "kick":  # Kick oeffnet die Anmeldung nicht von selbst und versteckt den Knopf in schmalen Fenstern
                    window.evaluate_js(OPEN_KICK)
                # "?": angemeldet, aber der Name steht noch nicht da
                if name not in ("", "?") or name and time.monotonic() - since > 6 or sure.is_set():
                    name = name or "?"
                    break
        except Exception as e:
            print("Popout-Anmeldung:", platform, repr(e)[:200])
        finally:
            close(window)
            if not name and not self.closing.is_set():  # vielleicht war die Anmeldung schon fertig, als das Fenster zuging
                name = self.look(platform)
            self.logins.pop(platform, None)
        if self.closing.is_set() and not name:
            return
        self.changed(platform, name[:60] if name else None, not name)
        if name:
            self.restart(platform)

    def look(self, platform):
        """Sieht still nach, ob das Profil bei dieser Plattform angemeldet ist. Gibt den Namen, "?" oder ""."""
        window, name = None, ""
        try:
            window = open_window(platform, HOME[platform], hidden=True, wide=True)
            for _ in range(14):
                if self.closing.wait(1):
                    break
                try:
                    found = window.evaluate_js(WHO[platform])
                except Exception:  # mitten im Seitenwechsel
                    continue
                name = found or name
                if name not in ("", "?"):
                    break
        except Exception as e:
            print("Popout-Anmeldung pruefen:", platform, repr(e)[:200])
        finally:
            close(window)
        return name

    def restart(self, platform, channel=None):
        """Laedt die Popout-Fenster neu, zum Beispiel damit sie die Anmeldung kennen."""
        for (p, c), chat in list(self.chats.items()):
            if p == platform and channel in (None, c):
                chat.again.set()

    def logout(self, platform):
        """Vergisst die Anmeldung: Fenster zu, alles von dieser Plattform aus dem Profil loeschen."""
        with self.lock:
            for key in [k for k in self.chats if k[0] == platform]:
                self.chats.pop(key).stop.set()
        import webview
        window = main or webview.windows[0]
        for origin in ORIGINS[platform]:
            devtools(window, "Storage.clearDataForOrigin", {"origin": origin, "storageTypes": "all"})
            forget_cookies(window, origin)
        names.pop(platform, None)
        self.changed(platform, None, False)

    def close_all(self):
        self.closing.set()
        with self.lock:
            for chat in self.chats.values():
                chat.stop.set()
            self.chats.clear()
