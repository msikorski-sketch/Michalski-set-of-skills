# Od świtu do biwaku w 6,5 sekundy

Zaplanuj trzy ujęcia i sprawdź, czy napisy trafiają we właściwy moment. Ćwiczenie pokazuje różnicę między czasem w pliku źródłowym a czasem w gotowej rolce. Do pierwszej części wystarczy czat tekstowy albo kartka.

## 1. Przygotuj plan

Wklej do wybranego czatu [instrukcję montażu](../../chat/edit-reels.txt) i poniższe zadanie. Możesz też rozwiązać je samodzielnie według [opisu formatu JSON](../../skills/edit-reels/references/plan.md).

```text
Zaplanuj pionową rolkę 9:16 o wyprawie w góry. Zwróć tabelę z czasem
w plikach i w gotowym filmie, a pod nią kompletny plan JSON dla edit-reels.
Pracuj na podanych danych. Pomiń eksport, muzykę, logo i outro.

Materiały są ilustracjami bez dźwięku.
• swit.mp4 trwa 5 s i pokazuje wschód słońca nad górami.
• trasa.png to pozioma mapa szlaku.
• biwak.mp4 trwa 3 s i pokazuje namiot pod gwiazdami.

Użyj fragmentu swit.mp4 od 0,5 do 2,5 s na pełnym ekranie.
Pokaż dalszy ciąg od 2,5 s do końca w górnej połowie kadru,
z focus [0.5, 0.4]. Na dole umieść mapę z etykietą „Szlak • 5 km”.
Zakończ pełnym kadrem z biwak.mp4 od 0,5 do 2,5 s.

Na pierwszym ujęciu dodaj „Ruszamy o świcie.”, na ostatnim „Noc pod
gwiazdami.”. Każdy napis rozpocznij 0,1 s po wejściu sceny i zakończ
0,1 s przed jej końcem. Wyróżnij ostatnie słowo kolorem #FFC66A.
```

**Sprawdź wynik.** Film powinien trwać 6,5 s. Mapa zajmuje odcinek od 2 do 4,5 s. Ostatni napis wchodzi w 4,6 s i znika w 6,4 s, chociaż sam plik z biwakiem trwa tylko 3 s. Porównaj odpowiedź z [przykładowym rozwiązaniem](plan.json).

## 2. Opcjonalnie wykonaj montaż na komputerze

Po zainstalowaniu Pythona 3.10+, Pillow 10+ i FFmpeg z libx264 oraz ffprobe możesz wykonać całość offline. Polecenia instalacji znajdziesz w [README](../../README.md#eksport-filmu-na-komputerze). Otwórz terminal w katalogu głównym rozpakowanej kolekcji, czyli w tym z plikiem `README.md`. W razie potrzeby zamień `python` na `python3`.

```sh
python examples/edit-reels/create_media.py
python skills/edit-reels/scripts/render.py examples/edit-reels/plan.json
python skills/edit-reels/scripts/render.py examples/edit-reels/plan.json biwak-v01.mp4
```

Pierwsze polecenie tworzy ilustracje i klipy w katalogu ćwiczenia. Drugie sprawdza plan. Trzecie zapisuje w katalogu głównym niemy film `biwak-v01.mp4` złożony ze 195 klatek.

**Wypróbuj własną wersję.** Zapisz sam JSON z czatu w pliku `moj-plan.json` obok `plan.json`. W dwóch ostatnich poleceniach zmień nazwę planu i wybierz nową nazwę filmu. Obejrzyj oba montaże. Jak zmieniłby się czas wejścia ostatniego napisu po skróceniu mapy o pół sekundy?
