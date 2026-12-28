"use strict";
{
const $ = (id) => document.getElementById(id);
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };

/* ---------- Texte je Sprache, gewählt über <html lang> ----------
   lines: Plattform, Name, Farbe, Text, Art
   shots: Titel, Datei, Text, Bildbeschreibung (Deutsch liegt in de/, Englisch direkt hier) */
const TEXT = {
  de: {
    forYou: "@ Für dich", folder: "de/", motionOn: "Animationen einschalten", motionOff: "Animationen ausschalten", me: "du", sure: "Sicher?", toggle: "ein- oder ausblenden",
    themes: { dark: "Dunkel", light: "Hell", oled: "OLED-Schwarz", glass: "Glas", pixel: "Pixel", xp: "XP", xpdark: "XP Dunkel", neon: "Neon", terminal: "Terminal", pastel: "Pastell" },
    lines: [
      ["twitch", "pixelpia", "#ff6fae", "Hallo zusammen, schönen Abend!"],
      ["kick", "NachtEule77", "#8dff6a", "Kick ist auch da"],
      ["twitch", "lunaflux", "#6fc3ff", "Endlich beide Chats in einem Fenster"],
      ["youtube", "ben_brettspiel", "#ffc861", "Welche Map kommt als Nächstes?"],
      ["tiktok", "turboTina", "#ff8a65", "gg!"],
      ["twitch", "5 Subs", "", "kaffeekasse verschenkt 5 Subs", "event"],
      ["twitch", "streamfan_24", "#5fe3c0", "@modmax kannst du den Link anpinnen?", "mention"],
      ["kick", "mirko_mit_k", "#6fc3ff", "Grüße aus Kiel"],
      ["twitch", "spam_bot_01", "#c9a2ff", "GRATIS Follower auf example.com", "spam"],
      ["youtube", "keksdose99", "#ffc861", "Endlich wieder Bauabend"],
      ["kick", "Sub", "", "NachtEule77 abonniert seit 12 Monaten", "event"],
      ["twitch", "500 Bits", "", "pixelpia: Weiter so!", "event coins"],
      ["tiktok", "minzblatt", "#5fe3c0", "Dach blau, bin dabei"],
      ["twitch", "frau_holle", "#9fb4ff", "Der Turm sieht mega aus"],
      ["kick", "Kanalpunkte", "", "turboTina löst „Lied wünschen“ ein", "event points"],
      ["kick", "tobi_baut", "#ff8a65", "Mach das Dach blau!"],
      ["youtube", "waldgeist", "#5fe3c0", "Der Sound ist heute super"],
    ],
    shots: [
      ["Chat und Moderation", "chat.gif", $("caption").textContent, $("shot").alt],
      ["Streamer wechseln", "streamer.gif", "Die Kanalliste zeigt deine Favoriten und wem du folgst, mit Zuschauerzahlen. Ein Klick wechselt zum anderen Streamer. Die Mod-Werkzeuge lassen sich mit einem Klick aus- und einblenden.", "In der Kanalliste wird von einem Streamer zum nächsten gewechselt, dann werden die Mod-Werkzeuge aus- und wieder eingeblendet"],
      ["Emotes", "emotes.gif", "Emotes von Twitch, Kick, BetterTTV, FrankerFaceZ und 7TV, mit Favoriten. Ein Kick-Emote geht nur an Kick.", "In der Emote-Auswahl wird ein Kick-Emote zum Favoriten und in die Nachricht gesetzt"],
      ["Vorschläge und Befehle", "typing.gif", "Beim Tippen erscheinen passende Emotes, Namen und Befehle. Tab fügt sie ein, Enter sendet weiter deine Nachricht.", "Beim Tippen erscheinen passende Emotes, dann bekommt ein Spammer mit /timeout einen Timeout"],
      ["Umfragen", "poll.gif", "/poll startet eine Umfrage. Zuschauer schreiben eine Nummer in den Chat, und MultiChat zählt die Stimmen aller Plattformen zusammen.", "Die Stimmen von vier Plattformen füllen die Balken einer Umfrage, dann steht das Ergebnis im Chat"],
      ["Antworten und Beleidigungen", "highlights.gif", "Antworten an dich und @Erwähnungen fallen auf. Für Mods kann MultiChat Beleidigungen in über 30 Sprachen markieren und zeigen, was sie bedeuten. Zensiert wird nichts, die Sternchen gibt es nur in diesem Bild.", "Eine Antwort und eine Erwähnung sind umrahmt, drei Beleidigungen mit Warnschild markiert"],
      ["Video", "video.gif", "Den Stream dazu ansehen, die Größe ziehen, den Chat unten, rechts oder links zeigen.", "Die Linie zwischen Video und Chat wird gezogen, der Chat wechselt die Seite"],
      ["Design", "design.gif", "Zehn Designs von schlicht bis XP und Terminal, Akzentfarben und durchsichtiges Glas mit stufenlosem Milchglas. Der Desktop hinter dem Glas ist erfunden.", "Wechsel zwischen Dunkel, Hell, OLED-Schwarz und Glas, zum Schluss Neon, Terminal, XP, Pixel und Pastell"],
      ["Animationen", "animation.gif", "Nachrichten, Leisten, Listen und Fenster gleiten weich. Jede Animation hat ihren eigenen Schalter, dazu gibt es einen für alle.", "Nachrichten gleiten in den Chat, Leisten fahren ein und aus"],
      ["Streaming-Modus", "streaming-modus.gif", "Konten, Zugangsdaten und gelöschte Texte verschwinden, damit im Stream nichts zu sehen ist.", "Der Streaming-Modus blendet private Angaben aus"],
      ["Auslastung und RAM-Grenze", "usage.png", "Vier Leistungsprofile von „Sehr niedrig“ bis „Hoch“ passen MultiChat an deinen Rechner an. Du kannst eine Grenze für den Arbeitsspeicher setzen und bewegte Emotes anhalten.", "Oben neben den Plattformen die Auslastung, rechts Mod-Protokoll und Events in einer Liste"],
      ["Backup", "backup.png", "Alle Einstellungen in eine Datei sichern, verschlüsselt mit deinem Passwort, und auf einem anderen Rechner wiederherstellen. Anmeldungen sind nicht dabei.", "Der Tab Backup in den Einstellungen mit Feldern für das Passwort"],
    ],
  },
  en: {
    forYou: "@ For you", folder: "", motionOn: "Turn animations on", motionOff: "Turn animations off", me: "you", sure: "Sure?", toggle: "show or hide",
    themes: { dark: "Dark", light: "Light", oled: "OLED black", glass: "Glass", pixel: "Pixel", xp: "XP", xpdark: "XP dark", neon: "Neon", terminal: "Terminal", pastel: "Pastel" },
    lines: [
      ["twitch", "pixelpia", "#ff6fae", "Hi everyone, good evening!"],
      ["kick", "NightOwl77", "#8dff6a", "Kick is here too"],
      ["twitch", "lunaflux", "#6fc3ff", "Finally both chats in one window"],
      ["youtube", "ben_boardgame", "#ffc861", "Which map is next?"],
      ["tiktok", "turboTina", "#ff8a65", "gg!"],
      ["twitch", "5 Subs", "", "coffeefund gifts 5 subs", "event"],
      ["twitch", "streamfan_24", "#5fe3c0", "@modmax can you pin the link?", "mention"],
      ["kick", "mike_with_a_k", "#6fc3ff", "Greetings from Dublin"],
      ["twitch", "spam_bot_01", "#c9a2ff", "Cheap followers at example.com", "spam"],
      ["youtube", "cookiejar99", "#ffc861", "Building night again, finally"],
      ["kick", "Sub", "", "NightOwl77 subscribed for 12 months", "event"],
      ["twitch", "500 Bits", "", "pixelpia: Keep it up!", "event coins"],
      ["tiktok", "mintleaf", "#5fe3c0", "Blue roof, I'm in"],
      ["twitch", "snowqueen", "#9fb4ff", "The tower looks amazing"],
      ["kick", "Channel points", "", "turboTina redeems “Request a song”", "event points"],
      ["kick", "toby_builds", "#ff8a65", "Make the roof blue!"],
      ["youtube", "forestghost", "#5fe3c0", "The sound is great today"],
    ],
    shots: [
      ["Chat and moderation", "chat.gif", $("caption").textContent, $("shot").alt],
      ["Switch streamers", "streamer.gif", "The channel list shows your favorites and who you follow, with viewer counts. One click switches to another streamer, another one hides or shows the mod tools.", "Switching from one streamer to the next in the channel list, then the mod tools are hidden and shown again"],
      ["Emotes", "emotes.gif", "Emotes from Twitch, Kick, BetterTTV, FrankerFaceZ and 7TV, with favorites. A Kick emote only goes to Kick.", "In the emote picker, a Kick emote is added to the favorites and to the message"],
      ["Suggestions and commands", "typing.gif", "Emotes, names and commands show up while you type. Tab inserts them, Enter still sends your message.", "Matching emotes appear while typing, then a spammer gets a timeout with /timeout"],
      ["Polls", "poll.gif", "/poll starts a poll. Viewers type a number in chat, and MultiChat counts the votes from all platforms together.", "The votes from four platforms fill the bars of a poll, then the result is posted in chat"],
      ["Replies and insults", "highlights.gif", "Replies to you and @mentions stand out. For mods, MultiChat can mark insults in over 30 languages and show what they mean. Nothing is censored, the asterisks are only in this picture.", "A reply and a mention are framed, three insults are marked with a warning label"],
      ["Video", "video.gif", "Watch the stream alongside, drag the size, place the chat below, right or left.", "The line between video and chat is dragged, the chat changes sides"],
      ["Design", "design.gif", "Ten themes from plain to XP and Terminal, accent colors and transparent glass with adjustable frosting. The desktop behind the glass is made up.", "Switching between dark, light, OLED black and glass, finally Neon, Terminal, XP, Pixel and Pastel"],
      ["Animations", "animation.gif", "Messages, bars, lists and windows glide smoothly. Every animation has its own switch, plus one for all of them.", "Messages glide into the chat, bars slide in and out"],
      ["Streaming mode", "streaming-modus.gif", "Accounts, credentials and deleted messages disappear, so nothing shows up on stream.", "Streaming mode hides private details"],
      ["Usage and memory limit", "usage.png", "Four performance profiles from “Very low” to “High” match MultiChat to your computer. You can set a memory limit and stop animated emotes.", "The usage next to the platforms at the top, the mod log and events in one list on the right"],
      ["Backup", "backup.png", "Save all settings to a file encrypted with your password, and restore them on another computer. Sign-ins are not included.", "The Backup tab in the settings with fields for the password"],
    ],
  },
};
const T = TEXT[document.documentElement.lang] || TEXT.en;
const THEMES = T.themes, LINES = T.lines, SHOTS = T.shots;

/* ---------- Demo im Kopf ---------- */
const LOGO = {
  twitch: "M11.571 4.714h1.715v5.143H11.57zm4.715 0H18v5.143h-1.714zM6 0L1.714 4.286v15.428h5.143V24l4.286-4.286h3.428L22.286 12V0zm14.571 11.143l-3.428 3.428h-3.429l-3 3v-3H6.857V1.714h13.714Z",
  kick: "M1.333 0h8v5.333H12V2.667h2.667V0h8v8H20v2.667h-2.667v2.666H20V16h2.667v8h-8v-2.667H12v-2.666H9.333V24h-8Z",
  youtube: "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z",
  tiktok: "M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z",
};
const LABEL = { twitch: "Twitch", kick: "Kick", youtube: "YouTube", tiktok: "TikTok" };
const VIEWERS = { twitch: "12.4k", kick: "3121", youtube: "10.2k", tiktok: "512" };
const log = $("log"), hidden = new Set(), root = document.documentElement;
let next = 0, count = 0;

function logo(p) {
  const ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg"), d = document.createElementNS(ns, "path");
  s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", "logo"); s.setAttribute("role", "img"); s.setAttribute("aria-label", LABEL[p]);
  d.setAttribute("d", LOGO[p]); s.append(d);
  return s;
}
function add([p, name, color, text, kind], fresh) {
  const b = el("b", { textContent: name }), row = el("div", { className: `msg ${p} ${kind || ""}${count++ % 2 ? " odd" : ""}${fresh ? " new" : ""}` }, logo(p), b, el("span", { textContent: text }));
  if (kind === "mention") b.before(el("i", { textContent: T.forYou }));
  if (color) b.style.setProperty("--n", color);
  row.dataset.p = p; row.hidden = hidden.has(p);
  if (row.hidden) row.style.display = "none";
  if (!kind?.startsWith("event") && kind !== "me" && p !== "tiktok") {
    const t = el("button", { type: "button", textContent: "Timeout" });
    t.addEventListener("click", () => {
      if (!t.classList.contains("armed")) { t.classList.add("armed"); t.textContent = T.sure; return; }
      row.classList.remove("spam"); row.classList.add("gone"); row.lastChild.remove();
      row.append(el("em", { textContent: "Timeout 10 min" }));
    });
    row.append(t);
  }
  log.append(row);
  while (log.children.length > 40) log.firstChild.remove();
}
const step = (fresh) => add(LINES[next++ % LINES.length], fresh);

for (const p in LOGO) {
  const b = el("button", { type: "button", className: p, title: `${LABEL[p]}: ${T.toggle}` }, logo(p), el("b", { textContent: "Live" }), el("span", { textContent: VIEWERS[p] }));
  b.setAttribute("aria-pressed", "true");
  b.addEventListener("click", () => {
    const off = !hidden.delete(p); if (off) hidden.add(p);
    b.setAttribute("aria-pressed", String(!off));
    for (const row of log.children) row.style.display = hidden.has(row.dataset.p) ? "none" : "";
  });
  $("counts").append(b);
}
/* Farbfeld je Design: Hintergrund und typische Farbe */
const SWATCH = { dark: ["#14161a", "#ff9147"], light: ["#ffffff", "#4aa3ff"], oled: ["#000000", "#ff5c6c"], glass: ["#3a3460", "#2dd4bf"], pixel: ["#262b44", "#ffbf47"], xp: ["#0053ee", "#ece9d8"], xpdark: ["#2d2f35", "#8db8ff"], neon: ["#150a2e", "#ff4fd8"], terminal: ["#050805", "#58f07a"], pastel: ["#fde3ee", "#e0669f"] };
function setTheme(key) { $("app").dataset.theme = key; $("theme-name").textContent = THEMES[key]; }
for (const key in THEMES) {
  const i = el("input", { type: "radio", name: "theme", value: key, id: "theme-" + key, checked: key === "oled", title: THEMES[key] }), dot = el("span");
  i.setAttribute("aria-label", THEMES[key]);
  i.addEventListener("change", () => setTheme(key));
  dot.style.background = `linear-gradient(135deg, ${SWATCH[key][0]} 50%, ${SWATCH[key][1]} 50%)`;
  $("themes").append(el("label", {}, i, dot));
}
setTheme("oled");
for (let i = 0; i < 15; i++) { step(false); log.lastChild.style.setProperty("--i", Math.max(0, i - 4)); }
log.classList.add("intro"); setTimeout(() => log.classList.remove("intro"), 1300);
/* Wie in der App: Solange die Maus über dem Chat ist, steht er still. */
setInterval(() => { if (!document.hidden && root.classList.contains("motion") && !log.matches(":hover, :focus-within")) step(true); }, 1500);
const motionText = () => { $("motion").textContent = root.classList.contains("motion") ? T.motionOff : T.motionOn; };
$("motion").addEventListener("click", () => {
  const on = root.classList.toggle("motion");
  try { localStorage.setItem("motion", on ? "on" : "off"); } catch {}
  motionText();
});
motionText();
$("send").addEventListener("submit", (e) => {
  e.preventDefault();
  const text = $("msg").value.trim();
  if (!text) return;
  for (const p of ["twitch", "kick", "youtube"]) add([p, T.me, "#ffffff", text, "me"], true);
  $("msg").value = "";
});

/* ---------- Bewegung ---------- */
/* Überschriften in Wörter teilen, damit sie nacheinander erscheinen */
for (const h of document.querySelectorAll("h2")) {
  const words = h.textContent.split(" ");
  h.replaceChildren(...words.flatMap((w, i) => { const s = el("span", { className: "word", textContent: w }); s.style.setProperty("--i", i); return i ? [" ", s] : [s]; }));
}
/* Fenster folgt der Maus */
if (matchMedia("(pointer: fine)").matches) {
  const hero = document.querySelector(".hero"), box = document.querySelector(".merge");
  const tilt = (x, y) => { box.style.setProperty("--ry", x * 9 + "deg"); box.style.setProperty("--rx", y * -7 + "deg"); };
  hero.addEventListener("pointermove", (e) => {
    if (box.contains(e.target)) return tilt(0, 0); /* beim Bedienen gerade */
    const r = hero.getBoundingClientRect(); tilt((e.clientX - r.left) / r.width - .5, (e.clientY - r.top) / r.height - .5);
  });
  hero.addEventListener("pointerleave", () => tilt(0, 0));
}
/* Abschnitte erscheinen beim Scrollen */
{
  const start = performance.now();
  const seen = new IntersectionObserver((list) => { for (const e of list) if (e.isIntersecting) { e.target.classList.add("in"); if (performance.now() - start < 500) e.target.classList.add("still"); seen.unobserve(e.target); } }, { rootMargin: "0px 0px -8% 0px" });
  for (const n of document.querySelectorAll("h2, .viewer, .matrix > div, .wide, .split > div, .two > div, .pills > li")) {
    n.style.setProperty("--d", [...n.parentElement.children].indexOf(n)); n.classList.add("show"); seen.observe(n);
  }
  root.classList.add("ready");
}

/* ---------- Linux-Nutzern zuerst Linux anbieten ---------- */
if (/Linux/.test(navigator.userAgent) && !/Android/.test(navigator.userAgent)) {
  $("dl-linux").classList.remove("line"); $("dl-win").classList.add("line"); $("dl-win").before($("dl-linux"));
}

/* ---------- Funktionen ---------- */
const tabs = SHOTS.map(([title], i) => {
  const b = el("button", { type: "button", id: "tab-" + i, textContent: title });
  b.setAttribute("role", "tab"); b.setAttribute("aria-controls", "panel");
  b.addEventListener("click", () => pick(i));
  return b;
});
function pick(i, load = true) {
  const [, file, text, alt] = SHOTS[i];
  tabs.forEach((t, k) => { t.setAttribute("aria-selected", String(k === i)); t.tabIndex = k === i ? 0 : -1; });
  $("panel").setAttribute("aria-labelledby", "tab-" + i);
  if (load) { $("shot").classList.remove("swap"); void $("shot").offsetWidth; $("shot").classList.add("swap"); $("shot").src = T.folder + file; $("shot").alt = alt; $("caption").textContent = text; }
}
$("tabs").append(...tabs);
$("tabs").addEventListener("keydown", (e) => {
  const now = tabs.indexOf(document.activeElement), move = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
  if (!move || now < 0) return;
  e.preventDefault();
  const to = (now + move + tabs.length) % tabs.length;
  pick(to); tabs[to].focus();
});
pick(0, false);
}
