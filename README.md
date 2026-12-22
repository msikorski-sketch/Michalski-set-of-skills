# Michalski set of skills

Kolekcja skilli do Codex. Każdy katalog w [skills](skills) zawiera osobny skill, który możesz zainstalować niezależnie.

| Skill | Zastosowanie |
| --- | --- |
| [`$edit-reels`](skills/edit-reels/SKILL.md) | Montaż Reels, Shorts i TikToków z nagrań, od wypowiedzi i tutoriali po rolki produktowe i relacje z wydarzeń. |

## Jak używać

Dołącz nagrania lub wskaż ich folder. Podaj cel filmu i istotne ograniczenia. Przykładowe polecenia

> $edit-reels Zmontuj z tych ujęć 25-sekundową rolkę z wyjazdu. Zacznij od widoku ze szczytu. Zostaw dźwięk wiatru na końcu.

> $edit-reels Skróć wywiad do jednej myśli. Dodaj polskie napisy i pokaż produkt w chwili, gdy pada jego nazwa.

> $edit-reels Zmień tylko pierwsze trzy sekundy ostatniej wersji. Zachowaj dalsze cięcia, napisy i miks.

Domyślny montaż nie dodaje znaków marki, muzyki ani outro. [Plan montażu i profile](skills/edit-reels/references/plan.md) opisują, jak podłączyć własne materiały. Nagrania i zasoby marek trzymaj poza repozytorium.

## Instalacja

Wymagany jest dostęp do tego prywatnego repozytorium. Do sklonowania przez GitHub CLI zaloguj się przez `gh auth login`, jeśli nie masz aktywnej sesji. Zainstaluj Python 3.10 lub nowszy oraz FFmpeg z libx264 i ffprobe w PATH.

### Windows · PowerShell

```powershell
gh repo clone msikorski-sketch/Michalski-set-of-skills
Set-Location Michalski-set-of-skills
python -m pip install "Pillow>=10"
$base = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$skills = Join-Path $base "skills"
New-Item -ItemType Directory -Force -Path $skills | Out-Null
$target = Join-Path $skills "edit-reels"
if (Test-Path $target) { throw "Skill jest już zainstalowany." }
Copy-Item -Recurse -LiteralPath "skills/edit-reels" -Destination $target
```

### macOS i Linux

```sh
gh repo clone msikorski-sketch/Michalski-set-of-skills
cd Michalski-set-of-skills
python3 -m pip install "Pillow>=10"
target="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$target"
test ! -e "$target/edit-reels" && cp -R skills/edit-reels "$target/"
```

Uruchom ponownie Codex i wywołaj `$edit-reels` w nowej rozmowie. Przy aktualizacji pobierz zmiany przez `git pull --ff-only` i wymień lokalną kopię skilla po zachowaniu własnych modyfikacji.

## Sprawdzenie instalacji narzędzi

Uruchom `python tests/smoke.py` z katalogu repozytorium, używając interpretera z Pillow. Test tworzy tymczasowe plansze i ton, renderuje krótki film i sprawdza m.in. kadrowanie, wyciszenie po cięciu oraz ochronę poprzedniego eksportu. Nie pobiera materiałów z sieci.

Codex dobiera ujęcia i przygotowuje plan. Dołączony [skrypt](skills/edit-reels/scripts/render.py) składa go lokalnie w MP4. Rozpoznanie mowy wymaga osobnego narzędzia dostępnego w danym środowisku.

Dołączone fonty Montserrat i Libre Baskerville są objęte licencją SIL Open Font License 1.1. Treść licencji znajduje się obok [plików fontów](skills/edit-reels/assets).
