---
name: lfr-git-safe-ship
description: >-
  Parallel-Session-sicherer Git-Commit- und Push-Workflow für LFR nach origin main.
  Immer laden am Ende eines Arbeitspakets, bevor Dateien gestagt, committet
  oder gepusht werden.
---

# LFR Parallel-Session-sicherer Commit & Push

Im LFR-Repo liegen häufig gleichzeitige Nutzer- oder Parallel-Session-Änderungen (`history/states/*`, `map/*`, `gfx/*`, `LFR_SOV*`, `LFR_3d_world_events*`).

## Verbindlicher Ablauf (Windows PowerShell 5.1)
1. **Validierung nachweisen**:
   - Eigene geänderte Dateien mit `.agents/scripts/lfr_quick_check.py --files <pfade>` auf `Errors: 0` prüfen (und Domänen-Checks je nach Arbeitspaket).
2. **Restkopien & Status prüfen**:
   - `git status --short` ausführen.
   - Prüfen, dass keine `*_fixed`, `*_backup`, `*_new` oder temporären Dateien erzeugt wurden.
   - Liste exakt **nur** die eigenen geänderten/erstellten Zieldateien auf.
3. **Explizit stagen (NIEMALS `git add .` oder `git add -A`)**:
   - `git add -- <pfad1> <pfad2> ...`
   - Danach `git diff --cached --stat` gegen die eigene Dateiliste abgleichen.
4. **Sinnvoller Commit & Push (NIEMALS `--force`)**:
   - `git commit -m "<prägnante Beschreibung>"`
   - `git push origin main`
   - Schlägt `git push` fehl (z. B. non-fast-forward oder Auth), **sofort abbrechen und dem Nutzer melden** — niemals `--force` ausführen.
