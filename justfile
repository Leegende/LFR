set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

# Show available LFR tasks
default:
    @just --list

# Lint specific file(s) with lfr_quick_check.py
check *files:
    python .agents/scripts/lfr_quick_check.py --files {{files}}

# Lint all git-changed files
changed:
    python .agents/scripts/lfr_quick_check.py --changed

# Summarize deduplicated HOI4 error.log (optional regex filter)
errors filter="":
    if ("{{filter}}" -ne "") { python .agents/scripts/lfr_quick_check.py --error-log --filter "{{filter}}" } else { python .agents/scripts/lfr_quick_check.py --error-log }

# Search LFR + Vanilla GFX sprites
sprite query:
    python .agents/scripts/lfr_quick_check.py --find-sprite "{{query}}"

# Verify subunit, category, terrain, equipment, or modifier
vocab term:
    python .agents/scripts/lfr_quick_check.py --check-mod "{{term}}"

# Validate focus tree coordinates and references
focus file:
    python .agents/skills/lfr-focus-and-country/scripts/check_focus_grid.py "{{file}}"

# Validate localisation files (UTF-8 BOM, headers, duplicate keys)
loc:
    python .agents/skills/lfr-localisation/scripts/check_loc.py localisation

# Fast map BMP & definition.csv check
map-quick:
    python .agents/skills/lfr-map-and-buildings/scripts/check_map_integrity.py --quick

# Full pixel-level map coastal & buildings.txt check
map-full:
    python .agents/skills/lfr-map-and-buildings/scripts/check_map_integrity.py --full

# Audit all 18 LFR tags & shared scripts
audit:
    python .agents/scripts/lfr_audit_all_tags.py --ci

# Run legacy GER/Infantry/OKW validator + error.log check
validate-ger:
    python scripts/validate_hoi4.py --check-log

# Install staged-only Git pre-commit hook
install-hooks:
    python .agents/scripts/install_git_hooks.py

# Run headless cwtools_cli semantic validation against LFR + Vanilla
cwtools:
    & "$env:USERPROFILE\.lfr-tools\bin\cwtools_cli.exe" validate -g hoi4 -d . -r "$env:USERPROFILE\.lfr-tools\cwtools-hoi4-config\Config" --vanilla "C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV" --case-sensitive-files false --min-severity error --fail-on none
