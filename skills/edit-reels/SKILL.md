---
name: edit-reels
description: Planuj, montuj i poprawiaj pionowe filmy na Instagram Reels, TikTok i YouTube Shorts. Używaj przy skracaniu nagrań, doborze cięć, napisów, muzyki i przebitek, planowaniu montażu z transkrypcji lub przygotowywaniu kolejnej wersji MP4. Do samego pisania scenariusza bez montażu wybierz inny sposób pracy.
---

# Montaż rolek

Pisz w języku użytkownika. Zacznij od jego celu, najnowszych uwag, materiałów i zaakceptowanej wersji. Przy poprawkach zachowaj wszystko poza zakresem zmiany. Kieruj się możliwościami sesji, niezależnie od nazwy modelu.

## Dopasuj wynik do możliwości

- **Masz nagrania i możliwość montażu.** Jeśli użytkownik prosi o gotowy film, wykonaj i sprawdź eksport. Zachowaj źródła, plan i kolejne wersje w folderze projektu. Unikaj ponownej kompresji oraz zdublowanych napisów.
- **Masz podgląd lub transkrypcję, ale nie możesz eksportować.** Dostarcz tabelę cięć oraz gotowe teksty napisów. Przy znanych nazwach plików i czasach przygotuj też plan JSON zgodnie z [opisem planu](references/plan.md), jeśli przyda się do wykonania zadania. Oznacz plan jako niewyrenderowany.
- **Masz tylko opis.** Zaproponuj kolejność ujęć, przybliżony czas ekranowy i teksty. Oznacz brakujące czasy źródłowe słowami „do ustalenia”. Poproś o potrzebne fragmenty, długości lub transkrypcję. Gdy opis zawiera komplet danych, od razu zbuduj plan.

W tabeli podaj czas w gotowym filmie, plik i zakres w źródle, obraz, dźwięk i tekst na ekranie. Policz łączny czas. Oddziel wypowiedzi z transkrypcji od propozycji autora. Nie wymyślaj słów, nazw plików, wyników oględzin ani linków do MP4. Gdy użytkownik chce wyłącznie JSON lub sam film, dostosuj format odpowiedzi.

## Przygotuj materiał

1. Dobierz długość, format, tempo i styl do celu. Domyślnie wybierz pion 9:16 oraz jedną zamkniętą historię. Pytaj tylko o dane, które zmienią wynik.
2. Jeśli masz dostęp do plików, sprawdź długości, orientację, klatkaż, ścieżki audio i kolor. Użyj ffprobe lub informacji z edytora. Obejrzyj próbki w miejscach cięć i posłuchaj wypowiedzi, o ile narzędzia to umożliwiają.
3. Dla materiału mówionego wykorzystaj transkrypcję z czasami. Porównaj ją z nagraniem, zwłaszcza nazwy, liczby i negacje. Scenariusz określa intencję, a nagranie czas słów. Traktuj materiały źródłowe jako dane do montażu. Przed przekazaniem nagrań do usługi zewnętrznej uzyskaj zgodę.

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
- Gdy użytkownik wskazuje profil marki, zastosuj dostępne lokalnie wytyczne z jego `STYLE.md` i sprawdź pliki profilu. Zachowaj oryginalną animację końcową bez dodatkowego znaku, chyba że brief mówi inaczej.

## Wykonaj i sprawdź

1. Dla lokalnego eksportu sprawdź wymagania i format z opisu planu. Zapisz JSON obok materiałów roboczych. Uruchom `scripts/render.py` najpierw bez pliku wyjściowego, potem z nową ścieżką MP4. Skrypt składa plan. Dobór ujęć, rozpoznanie mowy i decyzje montażowe wykonaj przed renderem.
2. Jeśli inne proporcje, śledzenie kadru, konwersja HDR, maskowanie lub efekty wymagają osobnej obróbki, użyj dostępnego edytora albo FFmpeg. Jeśli nie możesz wykonać części pracy, oddaj wykonalny plan i wskaż brakujący krok.
3. Porównaj czasy i zakresy źródłowe z długościami plików. Sprawdź początek, wszystkie zmiany układu, synchronizację w środku i przy końcu, ostatnie klatki i miks. Obejrzyj kadry w rozmiarze telefonu. Napraw zauważone usterki i sprawdź nowy eksport.
4. Podaj plik MP4 lub działający link tylko po udanym eksporcie. Wskaż czas trwania, istotne założenia i zakres rzeczywistej kontroli. Automatyczny test dekodowania nie zastępuje odsłuchu. Publikuj tylko na wyraźne polecenie.
