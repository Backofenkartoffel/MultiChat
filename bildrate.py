"""Kuemmert sich um die eingebetteten Videos (Windows): begrenzt sie auf 30 Bilder pro Sekunde und merkt, wenn eins haengt.

Jeder Player holt sich zuerst eine Liste seiner Qualitaetsstufen, samt Bildrate. Bei Kick und Twitch streicht MultiChat
daraus, was darueber liegt, der Player nimmt dann von selbst eine passende. Bei YouTube waehlt ein kleines Skript im
Player die beste Stufe ohne 50 oder 60. Es laufen also wirklich nur 30 Bilder, statt dass welche weggeworfen werden.
"""
import re
import threading
import urllib.request

LISTS = re.compile(r"https://(?:[\w-]+\.)*(?:playback\.live-video\.net|usher\.ttvnw\.net)/[^?]*\.m3u8(?:\?|$)")

# Nur im YouTube-Player und nur, wenn die Seite es ueber die Adresse verlangt
YOUTUBE = r"""if (/^www\.youtube(-nocookie)?\.com$/.test(location.hostname) && /[?&]mcgrenze=30\b/.test(location.search)) setInterval(() => {
  const p = document.querySelector("#movie_player"), all = p?.getAvailableQualityData?.() || [];
  const now = all.find((q) => q.quality === p.getPlaybackQuality?.()), good = all.find((q) => q.qualityLabel && q.quality !== "auto" && !/p(50|60)/.test(q.qualityLabel));
  if (good && (!now || /p(50|60)/.test(now.qualityLabel || ""))) p.setPlaybackQualityRange?.(good.quality, good.quality);
}, 1000);"""


# Laeuft in allen drei Playern. Meldet der Seite, wenn das Bild steht, obwohl niemand auf Pause gedrueckt hat, und traegt
# Ton und Lautstaerke ueber ein Neuladen hinweg.
WATCH = r"""if (parent !== window && /^(player\.kick\.com|player\.twitch\.tv|www\.youtube(-nocookie)?\.com)$/.test(location.hostname)) (() => {
  const tell = (x) => parent.postMessage({ mcvideo: x }, "*");
  let v = null, at = 0, still = 0, played = 0, want = null, said = "", held = false, seen = -1, frozen = 0;
  const kick = location.hostname === "player.kick.com";
  // Was beim Haenger los war, damit man die Ursache spaeter findet
  const why = (kind) => { const b = v?.buffered; return { stuck: true, why: [kind, v?.paused, v?.readyState, v?.networkState, v?.error?.code ?? 0, b?.length ? +(b.end(b.length - 1) - v.currentTime).toFixed(1) : -1, played, document.body.innerText.slice(0, 80).replace(/\s+/g, " ")] }; };
  const sound = () => { const now = v.muted + "|" + v.volume.toFixed(2); if (now !== said) { said = now; tell({ muted: v.muted, volume: v.volume }); } };
  addEventListener("message", (e) => { if (e.source === parent && /^http:\/\/localhost(:\d+)?$/.test(e.origin) && e.data?.mcsound) want = e.data.mcsound; });
  tell({ ready: true });
  setInterval(() => {
    const now = [...document.querySelectorAll("video")].find((x) => x.offsetWidth > 50) || document.querySelector("video");
    if (now && now !== v) {
      v = now; at = v.currentTime; still = 0; held = false;
      v.addEventListener("pause", () => { held = !v.error && !!navigator.userActivation?.isActive; }); // gerade geklickt: selbst angehalten
      v.addEventListener("play", () => { held = false; });
    }
    if (document.hidden) { still = 0; return; } // im Hintergrund haelt Twitch von selbst an
    if (!v) { if (played > 5 && ++still === 12) tell(why("weg")); return; }
    const moving = v.currentTime !== at;
    at = v.currentTime;
    if (moving) {
      if (++played === 4) tell({ alive: true });
      still = 0;
      if (want && played > 1) { try {
        const yt = document.querySelector("#movie_player"); // YouTube verwaltet den Ton selbst und setzte ihn sonst zurueck
        if (yt?.setVolume) { yt.setVolume(Math.round(want.volume * 100)); if (want.muted) yt.mute(); else yt.unMute(); }
        else { v.volume = want.volume; v.muted = want.muted; }
      } catch { /* darf nicht */ } want = null; }
      if (played > 3) sound();
      const count = v.getVideoPlaybackQuality?.().totalVideoFrames ?? -1; // der Ton laeuft weiter, das Bild steht
      frozen = count >= 0 && count === seen ? frozen + 1 : 0; seen = count;
      if (frozen === 12 && played > 20) tell(why("Bild"));
      return;
    }
    // Von Hand pausiert ist ein geladenes Video ohne Fehler. Alles andere ist ein Haenger.
    // Kicks Player haelt nie von selbst an, bei den anderen kann es Absicht sein.
    if (played < 6 || held || v.paused && !kick && !v.error && v.readyState > 2 || v.ended) { still = 0; return; }
    // Kicks Player leert nach ein paar Sekunden ohne Daten sein Video und versucht es nie wieder. Da gibt es nichts abzuwarten.
    const dead = v.readyState === 0, first = dead ? 4 : 12;
    still++;
    // Nochmal melden, falls die Seite gerade erst neu geladen hatte und noch wartet
    if (still === first || still > first && still % 10 === 0) tell(why(dead ? "leer" : "steht"));
  }, 1000);
})();"""


def shorten(text, fps):
    """Streicht alle Stufen ueber fps. Bliebe keine uebrig, bleibt die Liste, wie sie ist."""
    lines, out, i, kept = text.splitlines(), [], 0, 0
    while i < len(lines):
        if lines[i].startswith("#EXT-X-STREAM-INF"):
            rate = re.search(r"FRAME-RATE=([\d.]+)", lines[i])
            if rate and float(rate[1]) > fps + 3:  # 29.97 und 30.3 kommen auch vor
                i += 2
                continue
            kept += 1
            out.append(lines[i])
            i += 1
            if i == len(lines):
                break
        out.append(lines[i])
        i += 1
    return "\n".join(out) + "\n" if kept else text


def hook(core, form, limit):
    """limit() sagt bei jeder Anfrage, ob gerade begrenzt wird (0: nein)."""
    from System import Action
    from System.IO import MemoryStream
    from Microsoft.Web.WebView2.Core import CoreWebView2WebResourceContext as Context
    from Microsoft.Web.WebView2.Core import CoreWebView2WebResourceRequestSourceKinds as Kinds
    for place in ("https://*.playback.live-video.net/*", "https://usher.ttvnw.net/*"):
        core.AddWebResourceRequestedFilter(place, Context.All, Kinds.All)  # die Player laden aus einem Worker
    core.AddScriptToExecuteOnDocumentCreatedAsync(YOUTUBE)
    core.AddScriptToExecuteOnDocumentCreatedAsync(WATCH)

    def header(request, name):
        try:
            return request.Headers.GetHeader(name)
        except Exception:  # fehlt
            return ""

    def asked(sender, args):
        fps = limit()
        if not fps or not LISTS.match(args.Request.Uri):
            return
        url, origin, agent = args.Request.Uri, header(args.Request, "Origin"), header(args.Request, "User-Agent")
        later = args.GetDeferral()

        def load():
            body = None
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": agent or "Mozilla/5.0"}), timeout=6) as r:
                    text = r.read(2_000_000).decode("utf-8")
                if "#EXT-X-STREAM-INF" in text:
                    body = shorten(text, fps).encode()
            except Exception as e:  # dann fragt der Player eben selbst, ohne Grenze
                print("Bildrate:", repr(e)[:160])

            def answer():
                try:
                    if body is not None:
                        args.Response = sender.Environment.CreateWebResourceResponse(
                            MemoryStream(body), 200, "OK", "Content-Type: application/vnd.apple.mpegurl\r\n"
                            f"Access-Control-Allow-Origin: {origin or '*'}\r\nAccess-Control-Allow-Credentials: true\r\nCache-Control: no-store")
                except Exception as e:
                    print("Bildrate:", repr(e)[:160])
                finally:
                    later.Complete()
            form.BeginInvoke(Action(answer))
        threading.Thread(target=load, daemon=True).start()
    core.WebResourceRequested += asked
