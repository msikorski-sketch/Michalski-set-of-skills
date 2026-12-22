---
name: edit-reels
description: Montuj i poprawiaj pionowe filmy z nagrań użytkownika na Instagram Reels, TikTok i YouTube Shorts. Używaj przy prośbach o montaż rolki, skrócenie dłuższego filmu, cięcia pod rytm, napisy, przebitki, instruktaż z ekranem, rolkę produktową, relację z wydarzenia lub przygotowanie kolejnej wersji MP4. Obsługuje dowolną tematykę i opcjonalne profile marek, w tym AIHub.
---

# Montaż rolek

Dostarcz gotowy film. Zachowaj oryginały, plan montażu i kolejne wersje w folderze projektu. Pisz w języku użytkownika.

## Ustal kierunek na podstawie materiałów

1. Odczytaj najnowsze uwagi, brief, wskazane nagrania i zaakceptowaną wersję. Przy poprawkach zachowaj wszystko poza zakresem zmiany. Pracuj z planu i źródeł, żeby uniknąć ponownej kompresji i zdublowanych napisów.
2. Sprawdź przez ffprobe długości, orientację, klatkaż, ścieżki audio i kolor. Obejrzyj próbki w miejscach cięć i posłuchaj wypowiedzi. Do materiału mówionego przygotuj transkrypcję z czasami dostępnym narzędziem. Porównaj ją z nagraniem, zwłaszcza nazwy, liczby i negacje. Scenariusz wyznacza intencję, a nagranie określa czas słów.
3. Dobierz długość, format, tempo i styl do celu. Gdy brakuje wytycznych, wybierz pion 9:16 i naturalną długość jednej zamkniętej historii. Pytaj tylko o brakujące materiały lub decyzje, które rzeczywiście blokują pracę.

## Zbuduj sekwencję

Zacznij od najmocniejszego zdania, rezultatu albo ruchu. Usuń rozbieg, powtórki i nieudane duble. Zachowaj sens, oddech oraz ciągłość ruchu. Zakończ puentą, efektem końcowym lub zaplanowanym wezwaniem do działania.

| Materiał | Jak poprowadzić widza |
| --- | --- |
| Wypowiedź, wywiad, podcast | Wybierz spójną myśl. Tnij na frazach. Użyj przebitki w chwili, gdy pada konkret. |
| Produkt, przepis, metamorfoza | Pokaż efekt, kluczowe etapy i detal. Zachowaj kierunek ruchu oraz czytelną zmianę między ujęciami. |
| Podróż, wydarzenie, lifestyle | Przeplataj plan ogólny, akcję i detale. Łącz ruch z rytmem lub naturalnym dźwiękiem. Zostaw miejsce na atmosferę. |
| Tutorial i demonstracja ekranu | Zgraj działanie z komentarzem. Powiększ istotny fragment prawdziwego nagrania lub zrzutu. Ukryj dane prywatne, powiadomienia i klucze przed eksportem. |

Wybieraj między pełnym kadrem, podziałem ekranu i przebitką zgodnie z tematem. Pilnuj twarzy, dłoni, produktu i tekstów przy kadrowaniu. Używaj sprawdzonych materiałów. Nie przedstawiaj makiety jako autentycznego interfejsu. Gdy zabraknie ilustracji, wróć do dobrego ujęcia lub zastosuj krótki napis.

## Dopracuj obraz i dźwięk

- Jeśli film korzysta z napisów, synchronizuj krótkie frazy z wypowiedzią po cięciach. Akcentuj pojedyncze słowa. Sprawdź polskie znaki, kontrast i odstęp od interfejsu platformy. W montażu czysto wizualnym napisy są opcjonalne.
- Używaj muzyki z odpowiednimi prawami. Zachowaj zrozumiały głos i potrzebne dźwięki otoczenia. Wycisz niezamierzony dźwięk przebitek. Odsłuchaj cięcia i przejście do outro.
- Uruchamiaj profil marki tylko na życzenie lub przy kontynuacji projektu tej marki. W zwykłej rolce pomiń profil. Nie przenoś znaków, muzyki ani końcówek z obcych projektów.
- W serii AIHub z demonstracją aplikacji trzymaj prowadzącego u góry i prawdziwe materiały z aplikacji na dole przez całą część mówioną. Dopasuj krótkie podpisy i zweryfikowane ikony do wymienianych narzędzi. Zachowaj płynność narracji bez wstawek z próbkami audio. Pokaż przezroczysty znak w lewym dolnym rogu bez tła i poświaty. Sprawdź widoczność na gradiencie. Zostaw oryginalną animację końcową bez dodatkowych nakładek.

## Wykonaj i sprawdź

1. Przeczytaj [opis planu i poleceń](references/plan.md). Zapisz plan JSON obok materiałów roboczych. Uruchom `scripts/render.py` najpierw bez pliku wyjściowego, potem z nową ścieżką MP4. Skrypt składa plan. Dobór ujęć, rozpoznanie mowy i decyzje montażowe wykonaj przed renderem.
2. Jeśli brief wymaga innych proporcji, śledzenia kadru, konwersji HDR, maskowania lub efektów spoza skryptu, opracuj potrzebne ujęcia lub cały eksport osobno w FFmpeg albo dostępnym edytorze. Zachowaj parametry źródła tam, gdzie ma to znaczenie.
3. Sprawdź początek, wszystkie zmiany układu, synchronizację w środku i przy końcu, ostatnie klatki i miks. Obejrzyj kadry w rozmiarze telefonu. Napraw zauważone usterki i sprawdź nowy eksport. Automatyczny test dekodowania nie zastępuje odsłuchu.
4. Podaj link do MP4, czas trwania, istotne założenia i ewentualne braki w weryfikacji. Publikuj tylko na wyraźne polecenie.
