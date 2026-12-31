"""YouTube-Livechat mitlesen, ohne Anmeldung, ueber dieselbe Abfrage wie die YouTube-Webseite."""
import json
import re
import urllib.error
import urllib.parse
import urllib.request

import sprache
from sprache import tr

WEB = "https://www.youtube.com"
# SOCS=CAI: optionale Cookies abgelehnt, sonst kommt statt der Seite die Cookie-Abfrage.
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36",
           "Cookie": "SOCS=CAI"}
BADGES = {"OWNER": "Streamer", "MODERATOR": "Mod", "VERIFIED": "✓"}


class NotFound(Exception):
    pass


class Offline(Exception):
    pass


def _get(url, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers={
        **HEADERS, "Accept-Language": sprache.lang, **({"Content-Type": "application/json"} if body else {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", "replace")


def _place(channel):
    """Adresse des Kanals: Kanal-ID (UC...) oder Handle, auch mit Umlauten."""
    return f"channel/{channel}" if re.fullmatch(r"UC[\w-]{22}", channel) else "@" + urllib.parse.quote(channel)


def find_live(channel):
    """Video-ID des laufenden Streams. channel ist ein Handle ohne @ oder eine Kanal-ID (UC...)."""
    try:
        page = _get(f"{WEB}/{_place(channel)}/live")
    except urllib.error.HTTPError as e:
        raise NotFound() if e.code == 404 else OSError(f"YouTube {e.code}")
    m = re.search(r'<link rel="canonical" href="https://www\.youtube\.com/watch\?v=([\w-]{11})"', page)
    # Bei einem geplanten Stream ("beginnt in ...") steht auch "isLive":true auf der Seite, aber isLiveNow ist false
    if not m or '"isLiveNow":true' not in page:
        raise Offline()
    return m.group(1)


def viewers(video):
    """Zuschauerzahl des laufenden Streams, None wenn er vorbei ist oder YouTube keine nennt."""
    data = _get(f"{WEB}/youtubei/v1/updated_metadata?prettyPrint=false", {
        "context": {"client": {"clientName": "WEB", "clientVersion": "2.20261222.00.00", "hl": "en"}}, "videoId": video})
    for a in json.loads(data).get("actions", []):
        v = ((a.get("updateViewershipAction") or {}).get("viewCount") or {}).get("videoViewCountRenderer") or {}
        if v.get("isLive") and str(v.get("originalViewCount", "")).isdigit():
            return int(v["originalViewCount"])
    return None


def avatar(channel):
    """Profilbild des Kanals, "" wenn keins dasteht."""
    page = _get(f"{WEB}/{_place(channel)}")
    m = re.search(r'<meta property="og:image" content="([^"]+)"', page)
    return re.sub(r"=s\d+-", "=s88-", m.group(1)) if m else ""


def _walk(value, key):
    if isinstance(value, dict):
        if key in value:
            yield value[key]
        for x in value.values():
            yield from _walk(x, key)
    elif isinstance(value, list):
        for x in value:
            yield from _walk(x, key)


def search_live(text):
    """Laufende Streams zu einem Suchwort: [{login, name, views, pic}]. YouTube sucht auch in Titeln, aussortiert wird spaeter."""
    page = _get(f"{WEB}/results?search_query={urllib.parse.quote(text)}&sp=EgJAAQ%3D%3D")  # sp: nur was gerade live ist
    m = re.search(r"ytInitialData = (\{.*?\});</script>", page, re.S)
    if not m:
        raise OSError("YouTube: unbekannte Seite")
    out = {}
    for v in _walk(json.loads(m.group(1)), "videoRenderer"):
        owner = ((v.get("ownerText") or {}).get("runs") or [{}])[0]
        to = (owner.get("navigationEndpoint") or {}).get("browseEndpoint") or {}
        handle = urllib.parse.unquote(str(to.get("canonicalBaseUrl") or ""))[2:].lower()
        login = handle if re.fullmatch(r"[\w.·-]{1,40}", handle) else str(to.get("browseId") or "")
        # Ohne "1.234 Zuschauer" ist es ein geplanter oder alter Stream. "1,2 Mio." laesst sich nicht genau lesen: dann ohne Zahl.
        live = any((b.get("metadataBadgeRenderer") or {}).get("style") == "BADGE_STYLE_TYPE_LIVE_NOW" for b in v.get("badges", []))
        if not live or not login:
            continue
        count = _text(v.get("viewCountText")).split()
        digits = re.sub(r"[.,]", "", count[0]) if count and len(count) == 2 else ""
        views = int(digits) if digits.isascii() and digits.isdigit() else -1
        pics = next(_walk(v.get("channelThumbnailSupportedRenderers"), "thumbnails"), None) or [{}]
        if login not in out or views > out[login]["views"]:
            out[login] = {"login": login, "name": str(owner.get("text") or login), "views": views, "pic": str(pics[-1].get("url") or "")}
    return list(out.values())


def open_chat(video):
    """(naechster Abruf-Schluessel, schon vorhandene Ereignisse)"""
    page = _get(f"{WEB}/live_chat?is_popout=1&v={video}")
    m = re.search(r'window\["ytInitialData"\] = (\{.*?\});</script>', page)
    chat = ((json.loads(m.group(1)) if m else {}).get("contents") or {}).get("liveChatRenderer")
    if not chat:
        raise Offline()
    # Zweiter Eintrag ist "Livechat" mit allen Nachrichten, der erste nur "Top-Chat".
    items = chat["header"]["liveChatHeaderRenderer"]["viewSelector"]["sortFilterSubMenuRenderer"]["subMenuItems"]
    return poll(items[-1]["continuation"]["reloadContinuationData"]["continuation"])


def poll(key):
    data = json.loads(_get(f"{WEB}/youtubei/v1/live_chat/get_live_chat?prettyPrint=false", {
        "context": {"client": {"clientName": "WEB", "clientVersion": "2.20261222.00.00", "hl": sprache.lang}},
        "continuation": key}))
    chat = (data.get("continuationContents") or {}).get("liveChatContinuation")
    if not chat or not chat.get("continuations"):
        raise Offline()  # Stream beendet
    key = next(iter(chat["continuations"][0].values())).get("continuation")
    events = [e for a in chat.get("actions", []) for e in _event(a)]
    return key, events


def events(raw):
    """Aus einer Antwort, die der Popout-Chat selbst abgeholt hat."""
    try:
        chat = (json.loads(raw).get("continuationContents") or {}).get("liveChatContinuation") or {}
        return [e for a in chat.get("actions", []) for e in _event(a)]
    except (ValueError, KeyError, TypeError, AttributeError):
        return []


def _text(value):
    value = value or {}
    return value.get("simpleText") or "".join(r.get("text", "") for r in value.get("runs", []))


def _parts(message):
    out = []
    for r in (message or {}).get("runs", []):
        if "text" in r:
            out.append(r["text"])
        elif "emoji" in r:
            e = r["emoji"]
            if e.get("isCustomEmoji"):
                pics = (e.get("image") or {}).get("thumbnails") or [{}]
                out.append({"img": pics[-1].get("url", ""), "alt": (e.get("shortcuts") or [":emoji:"])[0]})
            else:
                out.append(e.get("emojiId", ""))
    return out


def _message(item):
    kind, x = next(iter(item.items()))
    if "authorExternalChannelId" not in x:
        return []
    base = {"id": x["id"], "user": x["authorExternalChannelId"], "name": _text(x.get("authorName")).lstrip("@"),
            "time": int(x.get("timestampUsec", 0)) // 1000}
    if kind in ("liveChatTextMessageRenderer", "liveChatPaidMessageRenderer"):
        badges = []
        for b in x.get("authorBadges", []):
            b = b.get("liveChatAuthorBadgeRenderer", {})
            pics = (b.get("customThumbnail") or {}).get("thumbnails") or []  # Mitglieder: Bild des Kanals
            badges.append(BADGES.get((b.get("icon") or {}).get("iconType"), "") or
                          ({"t": tr("Mitglied"), "img": pics[-1].get("url", ""), "tip": str(b.get("tooltip") or "")[:80]} if pics else ""))
        amount = _text(x.get("purchaseAmountText"))
        return [{"type": "msg", **base, "parts": _parts(x.get("message")), "badges": [b for b in [*badges, amount] if b], "amount": amount}]
    if kind == "liveChatPaidStickerRenderer":
        return [{"type": "sys", **base, "text": f"{base['name']}: Super Sticker {_text(x.get('purchaseAmountText'))}", "amount": _text(x.get("purchaseAmountText"))}]
    if kind == "liveChatMembershipItemRenderer":
        return [{"type": "sys", **base, "text": f"{base['name']}: {_text(x.get('headerPrimaryText')) or _text(x.get('headerSubtext'))}", "member": True}]
    return []


def _event(action):
    for name, a in action.items():
        if name == "addChatItemAction":
            return _message(a["item"])
        if name == "replaceChatItemAction":
            return _message(a["replacementItem"])
        if name in ("removeChatItemAction", "markChatItemAsDeletedAction"):
            return [{"type": "del", "id": a.get("targetItemId")}]
        if name in ("removeChatItemByAuthorAction", "markChatItemsByAuthorAsDeletedAction"):
            return [{"type": "ban", "user": a.get("externalChannelId")}]
    return []
