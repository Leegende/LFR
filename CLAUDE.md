# LFR – Projekt- & Git-Regeln

## Git-Workflow (Immer pushen)
- **Nach jeder abgeschlossenen Änderung** immer direkt committen und nach `origin main` (`https://github.com/Leegende/LFR.git`) pushen – ohne vorher extra nachzufragen.
- Immer eine **kurze, aussagekräftige Commit-Message** verwenden (kein reines `"a"`).
- Vor dem Commit `git status` prüfen und sicherstellen, dass keine temporären Skripte oder unnötigen Dateien mitcommittet werden.
- Falls der Push fehlschlägt (z. B. Authentifizierung, `rejected` / non-fast-forward), **niemals** ein Force-Push (`--force`) ausführen, sondern den Fehler direkt an den Nutzer melden.

## Projekt-Hinweise
- HOI4 `1.20.*` Total-Conversion-Map-Mod (**LFR**).
- `descriptor.mod` nutzt vollständige `replace_path`-Isolation.
- Aktueller Kartenstand: **16.774 Provinzen**, **544 States**, **103 Strategic Regions**.
