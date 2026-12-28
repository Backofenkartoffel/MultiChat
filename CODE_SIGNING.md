# Code signing policy

**English** · [Deutsch](#richtlinie-zur-signatur)

**Status: planned.** The Windows files are not signed yet. MultiChat is being prepared for free code signing by [SignPath.io](https://signpath.io) with a certificate from the [SignPath Foundation](https://signpath.org). This page will say so once it is active.

## What will be signed

Only `MultiChat-Setup.exe`, built by [GitHub Actions](.github/workflows/windows.yml) from the code in this repository and in [MultiChat OBS Tools](https://github.com/Backofenkartoffel/MultiChat-OBS-Tools). Every release is approved by hand.

## Roles

- Committer and reviewer: [Backofenkartoffel](https://github.com/Backofenkartoffel)
- Approver: [Backofenkartoffel](https://github.com/Backofenkartoffel)

Changes from others are reviewed before they get in.

## Privacy

There is no MultiChat server, no statistics and no tracking. MultiChat connects to

- the platforms you enter: [Twitch](https://www.twitch.tv/p/legal/privacy-notice/), [Kick](https://kick.com/privacy-policy) including its chat service [Pusher](https://pusher.com/legal), [YouTube](https://policies.google.com/privacy) and [TikTok](https://www.tiktok.com/legal/privacy-policy)
- BetterTTV, FrankerFaceZ and 7TV to load emotes
- [GitHub](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement) to look for updates

More in the [README](README.md#privacy).

---

# Richtlinie zur Signatur

**Stand: geplant.** Die Windows-Dateien sind noch nicht signiert. MultiChat wird für die kostenlose Signatur über [SignPath.io](https://signpath.io) mit einem Zertifikat der [SignPath Foundation](https://signpath.org) vorbereitet. Sobald sie aktiv ist, steht es hier.

- **Was signiert wird:** nur `MultiChat-Setup.exe`, gebaut von [GitHub Actions](.github/workflows/windows.yml) aus dem Code in diesem Repository und den [MultiChat OBS Tools](https://github.com/Backofenkartoffel/MultiChat-OBS-Tools). Jede Version wird von Hand freigegeben.
- **Rollen:** Entwicklung, Prüfung und Freigabe liegen bei [Backofenkartoffel](https://github.com/Backofenkartoffel). Änderungen von anderen werden vorher geprüft.
- **Datenschutz:** Es gibt keinen MultiChat-Server, keine Statistik und keine Nachverfolgung. Mit welchen Diensten sich MultiChat verbindet, steht oben und in der [README](README.de.md#datenschutz).
