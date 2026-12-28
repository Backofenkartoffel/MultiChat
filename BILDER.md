# Bilder tauschen

Neue Datei mit **genau demselben Namen** hineinkopieren, fertig: deutsche Bilder in den Ordner `de/`, englische direkt neben `en.html`. Am Code ändert sich nichts.
Zeigt der Browser noch das alte Bild, mit Strg+F5 neu laden.

Die Tabelle nennt die deutschen Dateien. Die englischen heißen gleich, nur ohne `de/` davor, also `chat.gif` statt `de/chat.gif`.

| Datei | Wo auf der Seite | Größe jetzt |
|---|---|---|
| `de/chat.gif` | Funktionen: Chat und Moderation | 900 × 568 |
| `de/streamer.gif` | Funktionen: Streamer wechseln | 900 × 568 |
| `de/emotes.gif` | Funktionen: Emotes | 900 × 568 |
| `de/typing.gif` | Funktionen: Vorschläge und Befehle | 900 × 568 |
| `de/poll.gif` | Funktionen: Umfragen | 900 × 568 |
| `de/highlights.gif` | Funktionen: Antworten und Beleidigungen | 900 × 568 |
| `de/video.gif` | Funktionen: Video | 900 × 568 |
| `de/design.gif` | Funktionen: Design | 900 × 568 |
| `de/animation.gif` | Funktionen: Animationen | 900 × 568 |
| `de/streaming-modus.gif` | Funktionen: Streaming-Modus | 900 × 568 |
| `de/usage.png` | Funktionen: Auslastung und RAM-Grenze | 1000 × 631 |
| `de/backup.png` | Funktionen: Backup | 1000 × 631 |
| `de/obs-docks.png` | Abschnitt OBS | 1920 × 1039 |
| `logo.svg` | Logo oben, unten und im Browser-Tab | quadratisch |

Andere Größen gehen auch: Bilder werden eingepasst, nicht verzerrt oder abgeschnitten.

**Andere Dateiendung** (etwa `.webp` statt `.gif`) oder neuer Text: in `site.js` unter `TEXT` in der Liste `shots` der jeweiligen Sprache ändern.
Ausnahme: `chat.gif` und `obs-docks.png` samt ihren Texten stehen in `index.html` und `en.html`, `chat.gif` zusätzlich in `shots`.

## Vor dem Veröffentlichen

In neuen Bildern prüfen: echte Kontonamen, E-Mail-Adressen, Client-IDs und Secrets, Ordnerpfade mit Benutzernamen,
Namen und Nachrichten echter Zuschauer, andere Fenster und Benachrichtigungen. Bei GIFs jedes Einzelbild ansehen.
