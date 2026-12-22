# Jak dodać kolejny skill

Wtyczka `michalski` zawiera cały folder `skills/`. Claude Code i Codex mają własne manifesty, ale czytają te same instrukcje. Kolejne skille mogą dotyczyć dowolnej dziedziny.

1. W kopii Git utwórz `skills/nazwa-skilla/SKILL.md` zgodnie z [Agent Skills](https://agentskills.io/specification). Stosuj małe litery ASCII, cyfry i pojedyncze łączniki. Nazwa w nagłówku musi zgadzać się z nazwą folderu.
2. Opisz, kiedy użyć skilla i co uznać za gotowy wynik. Oddziel kroki wykonalne w zwykłym czacie od pracy z plikami, programami i usługami. Dołącz tylko potrzebne skrypty i zasoby.
3. Umieść materiały dla grupy w `examples/nazwa-skilla/START.md`. Podaj dane wejściowe, zadanie i sposób sprawdzenia odpowiedzi. Dodaj wiersz w [katalogu](../README.md).
4. Uruchom `python tools/export.py`. Powstanie plik `chat/nazwa-skilla.txt` do użycia w czacie. Poprawiaj instrukcję źródłową, a po zmianach wygeneruj tekst ponownie. Generator dołącza pliki Markdown podlinkowane bezpośrednio w `SKILL.md` w postaci `[opis](references/plik.md)`. Unikaj odwołań do kolejnych plików potrzebnych w trybie tekstowym.

## Minimalny wzór

```markdown
---
name: nazwa-skilla
description: Opisz w jednym wierszu rezultat, typowe prośby i granice zastosowania.
---

# Cel zadania

Ustal dane wejściowe i oczekiwany format wyniku.
W zwykłym czacie przygotuj użyteczną wersję na podstawie dostępnych danych.
Jeśli masz narzędzia, wykonaj zadanie i sprawdź wynik.
Wyjaśnij braki w danych i wskaż, które czynności udało się potwierdzić.
```

## Przed wydaniem

Sprawdź scenariusz z narzędziami oraz rozmowę z samym TXT. Zweryfikuj, że praca bez danych nie prowadzi do wymyślania wykonanych czynności. Przejrzyj listę plików pod kątem danych osobowych, kluczy, prywatnych nagrań i praw do materiałów.

Zwiększ tę samą wersję w `plugin.json` i `.claude-plugin/plugin.json`. Identyfikator wtyczki oraz nazwa marketplace’u pozostają stałe. Sprawdź manifesty i aktualność plików

```sh
python tools/export.py --check
claude plugin validate .
python tests/smoke.py
```

Po zatwierdzeniu zmian uruchom `python tools/export.py --pack` z czystej kopii Git. Skrypt bierze wybrane pliki z HEAD. Wyślij do wydania GitHub paczkę `dist/Michalski-set-of-skills.zip` i każdą `dist/nazwa-skilla.zip`. Zachowaj nazwy paczek między wydaniami, żeby stałe odnośniki działały. Po aktualizacji wtyczki użytkownicy otrzymają wszystkie skille z tej wersji.
