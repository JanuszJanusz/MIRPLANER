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
- Po ocenie wszystkich grup zapisywany jest najlepszy średni wynik kompletnego planu w `rekordy.json`. Usunięcie tego pliku przy wyłączonej grze resetuje rekordy. Stałe bloki są uwzględniane w ocenie długości dnia i przerw.
- Usunięto z aktywnego Sprintu 3 motyw piwny, żartobliwe przyciski, logo GIF, easter egg i nieużywane grafiki związane ze starym menu. Zachowano wcześniejsze sprinty i historyczną kopię kodu przed zmianą orientacji, które nie są uruchamiane przez Sprint 3. Kopię źródłową z grafikami można odzyskać z poprzedniego ZIP-a.
- Mod Studio otrzymało ciemny interfejs. Format plików poziomów i motywów pozostaje zgodny z wcześniejszą wersją.

## Poziomy semestralne – edycja Overdrive: Utrudnienia

| Poziom | Grupy | Przedmioty na grupę | Bloki na grupę | Kafelki łącznie | Sale | Nauczyciele |
|---|---:|---:|---:|---:|---:|---:|
| Akademia startu | 1 | 2 | 4 | 4 | 9 | 2 |
| Tydzień planisty | 2 | 5 | 11 | 17 | 8 | 6 |
| Pierwszy semestr | 3 | 7 | 15 | 31 | 8 | 14 |
| Plan pod presją | 4 | 8 | 17 | 44 | 7 | 16 |
| Wysokie stawki | 6 | 9 | 20 | 84 | 5 | 18 |
| Koszmar planisty | 8 | 10 | 22 | 116 | 5 | 20 |

Dane to fikcyjne, realistycznie stylizowane scenariusze informatyczne, nie oficjalne plany UWM. Każdy przedmiot ma wykład i osobne ćwiczenia lub laboratorium dla grupy. Wykłady są wspólne w ramach rocznika. Dwa ostatnie poziomy obejmują dwa roczniki, korzystające z tych samych sal i kadry. Dodano projekty, obowiązki kadry (do 11 na nauczyciela) oraz stałe bloki studentów: angielski 90 min, humanizujący 90 min, dziekański 120 min, a na dwóch ostatnich poziomach także WF 90 min. Liczby kafelków w tabeli nie obejmują stałych bloków. Trudność jest oszacowaniem projektowym, nie pomiarem czasu gry. Zachowano format CSV i identyfikatory folderów. Poziom treningowy pozostał niezmieniony; pięć pozostałych ma nowe dane. Testowy plik `test_plany_semestrowe.json` zawiera przykładowe rozwiązania, których gra nie wczytuje. Jeśli przenosisz własne rekordy ze starej wersji, usuń stary `rekordy.json`, ponieważ wyniki dawnych scenariuszy nie są porównywalne.

## Mod Studio – tworzenie poziomu

1. Otwórz zakładkę POZIOMY. Wybierz pusty poziom, wzór testowy lub wczytaj istniejący folder.
2. Podaj identyfikator (wyłącznie małe litery a–z), nazwę w grze i opis.
3. W każdej zakładce edytuj dane CSV lub dodaj wiersz formularzem. Pola rozdziela średnik; elementy listy – pionowa kreska `|`. Wspólne wykłady zapisuj w jednym wierszu, podając kilka grup oddzielonych `|`.
4. Wybierz „Sprawdź dane”. Walidator sprawdza nagłówki, liczbę pól, odwołania do grup, nauczycieli, sal i przedmiotów, wymagane zajęcia oraz format godzin. Ostrzega też o pojemności i wyposażeniu sugerowanych sal. Walidacja strukturalna nie gwarantuje, że dowolny poziom użytkownika jest rozwiązywalny.
5. Wybierz „Zapisz nowy poziom”. Edytor nie nadpisuje istniejących folderów. Poziom można skopiować pod innym identyfikatorem, zachowując oryginał.
6. W grze wróć do wyboru poziomu lub naciśnij F5 na ekranie wyboru.

Format planu nauczycieli: `nazwa|dzień|HH:MM-HH:MM|kategoria`; kolejne aktywności w jednym polu oddziela średnik (pole CSV z tym separatorem musi być ujęte w cudzysłów – formularz robi to automatycznie). Dozwolone godziny: 08:00–20:00 w kroku 15 minut. Czas zajęć: 45, 90, 135 lub 180 minut. Plik `blokady.csv` jest opcjonalny. Wiersz: `nazwa;dzien;godzina_rozpoczecia;godzina_zakonczenia;grupy` (grupy rozdzielone znakiem `|`). Bloki są nieruchome, również wspólne wykłady nie mogą na nie nachodzić. Reset planu zachowuje blokady. Mod Studio waliduje zakres godzin, grupy i nakładanie blokad. Zajęty nauczyciel jest oznaczony w liście; dotychczasowa kara za jego aktywność wynosi 10 pkt.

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
python -m unittest -v test_sprint3 test_soundtrack
```

Testy sprawdzają wczytywanie nowych i starych poziomów, możliwość ułożenia nowych poziomów bez kolizji z poprawnymi salami i nauczycielami, zapis/odczyt modów, wykrywanie błędów, pozycje kafelków przy przewijaniu, granice siatki, kolizje, zmianę widoku i reset.

W środowisku przygotowania tej edycji: 24 testy zaliczone, 1 pominięty (brak Pygame). Testy logiki wykonano z minimalnym zastępnikiem `pygame.Rect`, bez emulowania renderowania. Dla pięciu nowych scenariuszy sprawdzono kompletne rozwiązania, brak kolizji grup, nauczycieli i sal, wyposażenie, pojemność, kwalifikacje oraz aktywności kadry. Wszystkie grupy w przykładowych rozwiązaniach uzyskały co najmniej 58/100 (zaliczenie). Wyniki nie są optimum; nowe stałe bloki wpływają na punktację za przerwy i długość dnia. Wyniki zapisano w `WYNIKI_TESTOW.txt`.

Przed oddaniem projektu sprawdź na komputerze z Pygame: przeciąganie LPM, umieszczanie PPM, przewijanie, wybór sal i nauczycieli na kafelkach 45-minutowych, ocenę planu i menu z dodanymi modami. Pełnej interaktywnej rozgrywki w Pygame nie zweryfikowano w środowisku przygotowania.


## Soundtrack — Neon Overdrive

Oryginalny, syntetyzowany utwór elektroniczny (132 BPM, ok. 87 sekund) w `audio/neon_overdrive.ogg`. Muzyka rozpoczyna się automatycznie po uruchomieniu gry i jest zapętlona we wszystkich ekranach. Głośność początkowa 55%.

- F6 — wycisz / przywróć muzykę.
- F7 — zmniejsz głośność o 10 punktów procentowych.
- F8 — zwiększ głośność o 10 punktów procentowych.

Nie potrzeba dodatkowych bibliotek ani internetu. Jeśli urządzenie audio nie działa lub brakuje pliku OGG, gra uruchamia się bez muzyki. Ścieżka audio została wygenerowana dla projektu, bez sampli z istniejących utworów.
