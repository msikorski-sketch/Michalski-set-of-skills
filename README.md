# Michalski set of skills

Polskojęzyczne skille AI do pracy i na zajęcia. Każdy skill ma instrukcję dla zwykłego czatu i wersję dla agenta z dostępem do narzędzi. Jedna wtyczka `michalski` udostępnia całą kolekcję.

**[Zacznij ćwiczenie bez instalacji](examples/edit-reels/START.md)** · [Pobierz paczkę na zajęcia](https://github.com/msikorski-sketch/Michalski-set-of-skills/releases/latest/download/Michalski-set-of-skills.zip) · [Dodaj kolejny skill](docs/adding-skills.md)

## Szybka instalacja

### Claude Code

Wklej do rozmowy w Claude Code jedno polecenie. Dodaje ono marketplace i instaluje wtyczkę na koncie lokalnego użytkownika.

```text
/plugin install michalski --marketplace msikorski-sketch/Michalski-set-of-skills
```

W terminalu to samo polecenie ma postać

```sh
claude plugin install michalski --marketplace msikorski-sketch/Michalski-set-of-skills
```

Jeśli sesja wymaga odświeżenia, wpisz `/reload-plugins` lub otwórz nową rozmowę. Wypróbuj

```text
/michalski:edit-reels Zaplanuj 20-sekundową rolkę z wyjazdu na podstawie listy ujęć.
```

W starszej wersji bez `--marketplace` wpisz kolejno `/plugin marketplace add msikorski-sketch/Michalski-set-of-skills` i `/plugin install michalski@michalski-skills`. [Dokumentacja Claude Code](https://code.claude.com/docs/en/plugins/install)

### Codex

W terminalu z Codex CLI uruchom kolejno

```sh
codex plugin marketplace add msikorski-sketch/Michalski-set-of-skills
codex plugin add michalski@michalski-skills
```

Otwórz nową rozmowę i wybierz `edit-reels` z listy skilli lub napisz „Użyj edit-reels z kolekcji Michalski i skróć ten materiał do 30 sekund”. W istniejącej instalacji ręcznej unikaj drugiej kopii skilla. [Dokumentacja wtyczek OpenAI](https://developers.openai.com/plugins/build/plugins)

## Katalog

| Skill | Co otrzymasz | Zwykły czat | Zajęcia |
| --- | --- | --- | --- |
| [edit-reels](skills/edit-reels/SKILL.md) | Plan cięć, napisy lub gotową rolkę MP4 | [Instrukcja TXT](chat/edit-reels.txt) | [Od świtu do biwaku](examples/edit-reels/START.md) |

### Dowolny czat

1. Otwórz instrukcję TXT z tabeli. Dołącz ją jako plik lub wklej całą zawartość.
2. Dodaj własny opis materiałów, listę ujęć lub transkrypcję z czasami. Na zajęciach możesz wkleić zadanie z ćwiczenia.
3. Poproś o konkretny wynik, np. „Zwróć tabelę cięć i plan JSON. Nie mam dostępu do edytora”. Możesz przenieść gotowy plan do innego narzędzia.

### Inni agenci

Foldery w [skills/](skills) mają format [Agent Skills](https://agentskills.io/specification). W narzędziu obsługującym import skilli wybierz [paczkę edit-reels](https://github.com/msikorski-sketch/Michalski-set-of-skills/releases/latest/download/edit-reels.zip) albo rozpakuj ją i skopiuj katalog `edit-reels` do lokalizacji obsługiwanej przez klienta. Przykładowo [Gemini CLI](https://geminicli.com/docs/cli/skills/) czyta `~/.agents/skills/`. Samo wklejenie adresu GitHuba do czatu nie daje modelowi dostępu do plików.

## Eksport filmu na komputerze

Do planowania wystarczy czat. Do utworzenia MP4 potrzebujesz dostępu do nagrań, Pythona 3.10+, Pillow 10+ i FFmpeg z libx264 oraz ffprobe. Instalacja wtyczki nie instaluje programów systemowych. Dla wybranego środowiska Pythona sprawdź zależności w terminalu

```sh
python -m pip install "Pillow>=10"
ffmpeg -version
ffprobe -version
```

Jeśli używasz `python3`, stosuj je zamiast `python` we wszystkich poleceniach. FFmpeg zainstalujesz poleceniem `winget install Gyan.FFmpeg` w Windows, `brew install ffmpeg` w macOS z Homebrew albo `sudo apt install ffmpeg` w Ubuntu i Debianie. Potem otwórz nowe okno terminala.

W Linuksie i macOS instalacja Pillow może zakończyć się błędem `externally-managed-environment` lub `No module named pip`. Utwórz wtedy w katalogu kolekcji osobne środowisko Pythona

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "Pillow>=10"
```

W Ubuntu i Debianie wcześniej uruchom `sudo apt install python3-venv`. Środowisko działa w bieżącym oknie terminala. W nowym oknie wróć do katalogu kolekcji i powtórz drugie polecenie.

W [ćwiczeniu](examples/edit-reels/START.md) znajdziesz generator materiałów działający lokalnie, wzorcowy plan i polecenia eksportu. [Opis parametrów](skills/edit-reels/references/plan.md) wyjaśnia, jak dodać własne logo, podkład i outro. Zasoby marki oraz prywatne nagrania przechowuj poza publicznym repozytorium.

## Dla prowadzących

Wyślij grupie link do ćwiczenia lub paczkę ZIP. Do pobrania materiałów nie trzeba konta GitHub. Grupa może używać różnych modeli, porównać czasy cięć i sprawdzić, czy każdy plan daje tę samą długość filmu. W rozpakowanej paczce zacznij od `examples/edit-reels/START.md`.

Wersje wtyczki i paczki znajdziesz w [wydaniach](https://github.com/msikorski-sketch/Michalski-set-of-skills/releases). Fonty są dołączone na licencji SIL Open Font License 1.1 • [Montserrat](skills/edit-reels/assets/montserrat-OFL.txt) • [Libre Baskerville](skills/edit-reels/assets/librebaskerville-OFL.txt).

## Licencja

[MITNC-1.1](LICENSE) (MIT + No Capture): wolno używać, zmieniać i sprzedawać, z wyjątkiem firm AI opisanych w sekcji 2 licencji. Kod jest dostępny do wglądu, ale nie jest to licencja open source według OSI. Fonty pozostają na licencji SIL OFL 1.1.
