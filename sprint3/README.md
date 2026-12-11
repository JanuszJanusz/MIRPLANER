# M.I.R. Planner – Sprint 3

Symulator planowania zajęć akademickich — edycja Neon Atlas.

## Uruchomienie (Windows / PyCharm)

Otwórz folder `sprint3` w PyCharm lub przejdź do niego w terminalu. W tym samym interpreterze zainstaluj zależności:

```powershell
python -m pip install -r requirements.txt
python main.py
```

Gra korzysta z oryginalnego Pygame 2.6.1 (zalecany Python 3.13). Animacje są generowane w Pygame, bez Pillow. Edytor modów jest samodzielny i korzysta wyłącznie z biblioteki standardowej Python (Tkinter). W systemie Linux może być potrzebny pakiet systemowy `python3-tk`.

```powershell
python mod_manager.py
```

Możesz również uruchomić `main.py` lub `mod_manager.py` bezpośrednio w PyCharm. Narzędzie zapisuje dane względem swojego położenia, nie katalogu roboczego terminala.

## Neon Atlas – nowa oprawa i mechanizmy zaangażowania

- Nowe menu z animowanym tłem i miniaturą planu, płynnymi podświetleniami przycisków oraz przejściami ekranów.
- Sześć scenariuszy uporządkowanych według trudności; karty pokazują liczbę grup i wpisów CSV. Dodatkowe mody są dostępne po przewinięciu w poziomie (kółko, strzałki lub pasek). Kliknięcie karty uruchamia poziom.
- Czytelniejsza plansza, stały kolor każdego przedmiotu, animacja poprawnego umieszczenia kafelka oraz komunikat podglądu pola do upuszczenia.
- Pasek postępu rozróżnia zajęcia umieszczone na planie od kompletnych (mają też prowadzącego i salę). Kompletność nie jest równoznaczna z poprawnością ocenianą przez grę.
- Po ocenie wszystkich grup zapisywany jest najlepszy średni wynik kompletnego planu w `rekordy.json`. Usunięcie tego pliku przy wyłączonej grze resetuje rekordy. Nie zmieniono zasad przyznawania punktów.
- Usunięto z aktywnego Sprintu 3 motyw piwny, żartobliwe przyciski, logo GIF, easter egg i nieużywane grafiki związane ze starym menu. Zachowano wcześniejsze sprinty i historyczną kopię kodu przed zmianą orientacji, które nie są uruchamiane przez Sprint 3. Kopię źródłową z grafikami można odzyskać z poprzedniego ZIP-a.
- Mod Studio otrzymało ciemny interfejs. Format plików poziomów i motywów pozostaje zgodny z wcześniejszą wersją.

## Nowe poziomy

| ID folderu | Nazwa | Grupy | Kafelki | Sale | Nauczyciele |
|---|---|---:|---:|---:|---:|
| `akademiastartu` | Łatwy – Akademia startu | 1 | 4 | 9 | 2 |
| `tydzienplanisty` | Średni – Tydzień planisty | 2 | 10 | 9 | 2 |
| `wysokiestawki` | Trudny – Wysokie stawki | 4 | 21 | 6 | 5 |

Poziomy zbudowano na podstawie formatu `poziomy/testowy`. Trudność rośnie wraz z liczbą grup, zajęć i obowiązków kadry, zróżnicowaniem czasu trwania zajęć oraz ograniczeniem liczby sal. W trudnym poziomie część aktywności kadry przypada na środek dnia. Dane CSV trzech poprzednich poziomów zachowano; uporządkowano ich nazwy i opisy. Nowe poziomy są automatycznie wykrywane w menu gry.

## Mod Studio – tworzenie poziomu

1. Otwórz zakładkę POZIOMY. Wybierz pusty poziom, wzór testowy lub wczytaj istniejący folder.
2. Podaj identyfikator (wyłącznie małe litery a–z), nazwę w grze i opis.
3. W każdej zakładce edytuj dane CSV lub dodaj wiersz formularzem. Pola rozdziela średnik; elementy listy – pionowa kreska `|`. Wspólne wykłady zapisuj w jednym wierszu, podając kilka grup oddzielonych `|`.
4. Wybierz „Sprawdź dane”. Walidator sprawdza nagłówki, liczbę pól, odwołania do grup, nauczycieli, sal i przedmiotów, wymagane zajęcia oraz format godzin. Ostrzega też o pojemności i wyposażeniu sugerowanych sal. Walidacja strukturalna nie gwarantuje, że dowolny poziom użytkownika jest rozwiązywalny.
5. Wybierz „Zapisz nowy poziom”. Edytor nie nadpisuje istniejących folderów. Poziom można skopiować pod innym identyfikatorem, zachowując oryginał.
6. W grze wróć do wyboru poziomu lub naciśnij F5 na ekranie wyboru.

Format planu nauczycieli: `nazwa|dzień|HH:MM-HH:MM|kategoria`; kolejne aktywności w jednym polu oddziela średnik (pole CSV z tym separatorem musi być ujęte w cudzysłów – formularz robi to automatycznie). Dozwolone godziny: 08:00–20:00 w kroku 15 minut. Czas zajęć: 45, 90, 135 lub 180 minut. Plik `blokady.csv` jest opcjonalny i zachowywany dla zgodności z poziomami źródłowymi; obecna gra go nie interpretuje.

## Mod Studio – tworzenie motywu

1. Otwórz zakładkę MOTYWY; użyj wzoru Neon Atlas lub wczytaj plik CSV.
2. Wpisz nową nazwę pliku oraz unikalną nazwę motywu w grze.
3. Ustaw kolory przez wpisanie `#RRGGBB` lub kliknięcie próbek, które otwierają paletę.
4. Zapisz motyw. Narzędzie sprawdza format kolorów, zgodność z `motywy/wzor.csv` oraz chroni istniejące pliki przed nadpisaniem.
5. W menu gry ponownie otwórz selektor motywów – lista wczytuje się na nowo.

Dołączono dodatkowy motyw **Midnight Circuit** – ciemne granatowo-szare tło z niebieskimi oraz czerwonymi akcentami.

## Kontrola orientacji planu

Zachowano pionowy układ: dni tygodnia w kolumnach, godziny w wierszach. Logiczne współrzędne pozostają zgodne z dotychczasowym kodem: `placed_col` oznacza slot czasu, `placed_row` dzień tygodnia.

- Wspólna funkcja przeliczania kursora dla PPM, przeciągania LPM i podglądu upuszczenia.
- Uwzględnienie pionowego przewinięcia oraz pozycji kafelka przy zwolnieniu LPM.
- Poprawione upuszczanie na pierwszym slocie (08:00), zaokrąglanie przewijania i przyciski krótkich kafelków.
- Nowy poziom otwiera domyślny widok grupy zamiast poprzedniego widoku nauczyciela.
- Zachowano oryginalną kopię `main.py.przedzmianaorientacji` bez modyfikacji.

## Testy

```powershell
python -m unittest -v test_sprint3
```

Testy sprawdzają wczytywanie nowych i starych poziomów, możliwość ułożenia nowych poziomów bez kolizji z poprawnymi salami i nauczycielami, zapis/odczyt modów, wykrywanie błędów, pozycje kafelków przy przewijaniu, granice siatki, kolizje, zmianę widoku i reset.

W środowisku przygotowania projektu: 14 testów zaliczonych, 1 pominięty (brak Pygame i brak możliwości pobrania biblioteki). Testy logiki wykonano z minimalnym zastępnikiem `pygame.Rect`, bez emulowania renderowania; test pełnego renderowania uruchamia się po zainstalowaniu prawdziwego Pygame. Edytor Tkinter uruchomiono w wirtualnym środowisku graficznym Xvfb i sprawdzono jego inicjalizację oraz wczytanie poziomu. Wynik zapisano w `WYNIKI_TESTOW.txt`.

Przed oddaniem projektu sprawdź na komputerze z Pygame: przeciąganie LPM, umieszczanie PPM, przewijanie, wybór sal i nauczycieli na kafelkach 45-minutowych, ocenę planu i menu z dodanymi modami. Pełnej interaktywnej rozgrywki w Pygame nie zweryfikowano w środowisku przygotowania.


### Korekta progresji
Kolejność: Akademia startu (4), Tydzień planisty (10), Pierwszy semestr (18), Plan pod presją (21), Wysokie stawki (21), Koszmar planisty (24). Zachowano oryginalny interfejs Neon Atlas oraz pliki CSV. Kolejność trudności jest szacunkiem projektowym, nie wynikiem testów graczy.

## Soundtrack — Neon Overdrive

Oryginalny, syntetyzowany utwór elektroniczny (132 BPM, ok. 87 sekund) w `audio/neon_overdrive.ogg`. Muzyka rozpoczyna się automatycznie po uruchomieniu gry i jest zapętlona we wszystkich ekranach. Głośność początkowa 55%.

- F6 — wycisz / przywróć muzykę.
- F7 — zmniejsz głośność o 10 punktów procentowych.
- F8 — zwiększ głośność o 10 punktów procentowych.

Nie potrzeba dodatkowych bibliotek ani internetu. Jeśli urządzenie audio nie działa lub brakuje pliku OGG, gra uruchamia się bez muzyki. Ścieżka audio została wygenerowana dla projektu, bez sampli z istniejących utworów.
