# Plan montażu

Do przygotowania planu wystarczy opis ujęć z nazwami plików i czasami. Poniższe wymagania dotyczą wyłącznie lokalnego renderowania. Użyj Pythona 3.10+, Pillow 10+ z obsługą FreeType oraz programów ffmpeg z libx264 i ffprobe w PATH. Uruchom polecenia z katalogu skilla, podając ścieżki do projektu. Pierwsze sprawdza plan i treść napisów. Drugie eksportuje nowy plik.

```sh
python scripts/render.py /projekt/plan.json
python scripts/render.py /projekt/plan.json /projekt/rolka-v01.mp4
```

Ścieżki wewnątrz JSON są lokalne i liczone względem pliku planu. Działa też `~/`. W Windows używaj ukośników, np. `D:/Filmy/kadr.mov`. Do prostej rolki wystarczy `{"scenes":[{"source":"kadr.mov"}]}`.

## Przykład prezentacji produktu

```json
{
  "accent": "#FFD675",
  "scenes": [
    {"source": "produkt.mov", "start": 2, "end": 3.5, "mute": true},
    {"source": "opis.mp4", "start": 1, "end": 3.5, "layout": "split",
     "media": "detal.jpg", "label": "Obudowa", "focus": [0.5, 0.25]},
    {"source": "opis.mp4", "start": 3.5, "end": 6, "layout": "insert",
     "media": "test.mov", "media_start": 2}
  ],
  "captions": [
    [1.5, 2.7, "Obudowa jest"],
    [2.7, 4, "*wodoodporna*."],
    [4, 5.2, "Sprawdźmy to."]
  ]
}
```

## Oś czasu

- `scenes` określa kolejność. Każda scena wymaga lokalnego wideo `source`. `start` i `end` to sekundy w źródle od 0 do końca, z wyłączeniem klatki końcowej. Każde cięcie trafia w najbliższą pełną klatkę gotowego filmu przy 30 kl./s, więc łączny czas zgadza się z sumą scen. Dźwięk pochodzi z pierwszej ścieżki źródła. `mute: true` lub brak ścieżki daje ciszę.
- `layout` domyślnie przyjmuje `full`. Wypełnia kadr źródłem. `split` pokazuje źródło u góry i całe `media` w dolnym panelu. `insert` wypełnia ekran materiałem `media` pod głosem ze źródła. W dwóch ostatnich układach podaj `media` jako PNG, JPG, WebP, BMP lub wideo bez pobierania jego dźwięku. Wideo musi wystarczyć na całą scenę od `media_start`, domyślnie 0.
- `focus` określa położenie wycinka źródła w dostępnym nadmiarze szerokości i wysokości. `[0,0]` ustawia lewy górny róg, `[0.5,0.5]` środek, `[1,1]` prawy dolny róg. Przebitki `insert` kadrowane są centralnie. Przygotuj je osobno, jeśli wymagają innego wycinka.
- `label` to opcjonalny krótki podpis sceny. `icon` dodaje do podpisu ikonę z pliku.
- `captions` to uporządkowane trójki `[początek, koniec, tekst]` w sekundach **wynikowego filmu** przed outro. Unikaj nakładania i wielowierszowych napisów. Dołączone fonty nie mają emoji, więc pomiń je w napisach i w `label`. Para gwiazdek wyróżnia fragment kolorem `accent` i kursywą. `caption_y` ustawia środek napisu w pikselach od góry, domyślnie 1380. W układzie dzielonym jest stały na wysokości 897.
- `gradient` przyjmuje cztery kolory RGB w formacie hex od góry do dołu panelu. `logo` wskazuje przezroczysty PNG, maksymalnie 106 × 106 px po skalowaniu, z marginesem 16 px od lewego dolnego rogu. Sprawdź widoczność w docelowej aplikacji.
- `music` zapętla lokalny podkład pod częścią główną. `music_db` reguluje wzmocnienie od −80 do 0 dB, domyślnie −20. `outro` dodaje końcowe wideo z własnym dźwiękiem od `outro_start`, domyślnie 0. Podkład wygasa przed outro. Całość przechodzi normalizację z celem −15 LUFS i limitem −1,5 dBTP.
- Wynik to MP4 1080 × 1920, 30 kl./s, H.264 i AAC 48 kHz. Skrypt sprawdza liczbę klatek, czas audio i pełne dekodowanie przed zapisaniem kopii. Wybierz nową nazwę dla każdej wersji.

## Lokalne profile

Bez `profile` obowiązuje `neutral`, bez automatycznie dodanego znaku, podkładu ani zakończenia. Można je wskazać pojedynczo w planie.

Dla `"profile":"moja-marka"` utwórz `~/reel-assets/moja-marka/`. Nazwa profilu może zawierać małe litery ASCII, cyfry i łączniki. Umieść tam wybrane pliki `logo.png`, `music.mp3`, `outro.mov` i opcjonalny `profile.json`, np.

```json
{
  "accent": "#FFD675",
  "gradient": ["#392144", "#281B3A", "#191329", "#110F1E"],
  "music_db": -23,
  "caption_y": 1300,
  "outro_start": 0
}
```

Plan ma pierwszeństwo. Podaj np. `"music":null`, aby pominąć podkład profilu. Własne `outro` w planie resetuje przesunięcie do 0, jeśli nie ustawiono go jawnie. Sprawdź kompletność profilu przed renderem. Pliki są opcjonalne i pozostają na urządzeniu. Możesz dodać `STYLE.md` z opisem stylu i podfolder `icons/`. Montażysta czyta wytyczne i podaje ścieżki do ikon w scenach. Skrypt czyta wyłącznie konfigurację i media.

Zmienna `REEL_ASSETS_DIR` może wskazywać nadrzędny katalog wszystkich profili. Ustaw ją na ścieżkę bezwzględną. Wtedy renderer szuka profilu wyłącznie tam. Bez tej zmiennej sprawdza `~/reel-assets/`, a następnie starszy katalog `~/.codex/reel-assets/`.
