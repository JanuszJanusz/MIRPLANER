import re
import pygame
import ctypes
import sys
import csv
import os
import random
import colorsys
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Tuple, Any

# --- KONFIGURACJA I STAŁE BAZOWE ---
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# Kolory
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GRAY = (120, 120, 120)
LIGHT_GRAY = (225, 225, 225)
LIGHT_BLUE = (173, 216, 230)
TEAL = (0, 128, 128)
BG_COLOR = (245, 245, 245)
SCROLLBAR_COLOR = (100, 100, 100)
SCROLLBAR_BG = (200, 200, 200)
SCROLLBAR_ACTIVE = (70, 70, 70)
DROPDOWN_BG = (252, 252, 252)
DROPDOWN_HOVER = (210, 230, 255)
DROPDOWN_BTN_BG = (30, 30, 30)

# Kolory przycisków
BTN_RESET_BG = (220, 80, 80)
BTN_RESET_HOVER = (200, 50, 50)
BTN_INFO_BG = (70, 130, 180)
BTN_INFO_HOVER = (50, 100, 150)
BTN_GUIDE_BG = (46, 139, 87)
BTN_GUIDE_HOVER = (34, 107, 66)
BTN_SUBMIT_BG = (33, 150, 83)
BTN_SUBMIT_HOVER = (24, 115, 62)
BTN_TEXT = WHITE

# Bazowe ustawienia układu (dla skali 1.0 = 1280x720) - orientacja pionowa (dni w kolumnach, godziny w wierszach)
BASE_SIDEBAR_WIDTH = 285
BASE_DAYS_COLUMN_WIDTH = 66
BASE_GRID_START_Y = 104

# Ustawienia siatki 15-minutowej
START_HOUR = 8
END_HOUR = 20
SLOTS_PER_HOUR = 4
TOTAL_SLOTS = (END_HOUR - START_HOUR) * SLOTS_PER_HOUR
BASE_SLOT_WIDTH = 160
BASE_SLOT_HEIGHT = 14
MIN_DURATION_MINUTES = 45
MAX_DURATION_MINUTES = 4 * 45  # 180 min
DEFAULT_DURATION_MINUTES = 90
DEFAULT_DURATION_SLOTS = 6     # 90 min = 6 * 15 min
BASE_GRID_END_PADDING = 16

DAYS = ["Poniedziałek", "Wtorek", "Środa", "Czwartek", "Piątek"]

ZASADY_OCENIANIA_TEKST = [
    "=== ZASADY TWORZENIA I OCENIANIA PLANÓW (S7) ===",
    "",
    "1. Skala punktowa:",
    "   - Maksymalna ocena: 100 pkt, minimalna: 0 pkt.",
    "   - Każdy plan zaczyna z maksymalną liczbą punktów (100 pkt).",
    "   - Ocena dla identycznego planu jest zawsze taka sama.",
    "",
    "2. Przypadki powodujące ODJĘCIE punktów:",
    "   - Zajęcia w poniedziałki w godz. 8:00 - 8:30: -2 pkt",
    "   - Zajęcia w piątki kończące się po godz. 16:00: -4 pkt",
    "   - Przerwa między zajęciami dłuższa niż 1 godz.: -1 pkt za każde 30 min",
    "   - Dwa lub więcej zajęć w tym samym momencie: -100 pkt",
    "   - Tylko jedne zajęcia danego dnia i kończą się po 18:00: -5 pkt",
    "   - Zajęcia 8:00-8:30, gdy poprzedniego dnia kończyły się po 18:00: -5 pkt",
    "   - Dzień od rozpoczęcia do zakończenia zajęć > 8 godz.: -4 pkt",
    "   - Brak przerwy >= 30 min przy dniu trwającym > 8 godz.: -5 pkt",
    "   - Brak wymaganego przedmiotu grupy w planie: -100 pkt",
    "   - Nauczyciel ma w jednym momencie >= 2 zajęcia: -100 pkt",
    "   - Nauczyciel ma przerwę < 15 min między zajęciami: -3 pkt",
    "   - Przerwa między zajęciami < 15 min: -3 pkt",
    "   - Przydzielenie zajęć do sali w której nie ma wymaganego sprzętu: -5 pkt",
    "   - Przypisanie zajęć w trakcie, gdy nauczyciel ma w swoim planie inne aktywności: -10 pkt",
    "",
    "3. Przypadki powodujące DODANIE punktów:",
    "   - Dzień bez zajęć: +5 pkt",
    "",
    "4. Wskazówki do gry:",
    "   - Przeciągnij kafelek lewym przyciskiem myszy (LPM) z panelu na siatkę lub między polami na planie.",
    "   - Możesz też kliknąć prawym przyciskiem myszy (PPM) kafelek w panelu, a następnie PPM wolne pole na siatce.",
    "   - Po umieszczeniu kafelka na planie użyj pól 'Wybierz prowadzącego ▼'",
    "     oraz 'Wybierz salę ▼' (listy można przewijać kółkiem myszy).",
    "   - Prawym przyciskiem myszy na kafelku umieszczonym na siatce możesz go zdjąć z planu.",
]



KOLUMNY_MOTYWU = [
    "nazwa_motywu",
    "bg_main",
    "bg_menu",
    "bg_level_select",
    "panel_bg",
    "panel_border",
    "sidebar_bg",
    "days_col_bg",
    "day_cell_bg",
    "grid_bg",
    "grid_line_hour",
    "grid_line_sub",
    "text_primary",
    "text_secondary",
    "text_muted",
    "text_on_accent",
    "border_primary",
    "menu_subtitle",
    "menu_btn_bg",
    "menu_btn_hover",
    "menu_btn_border",
    "menu_footer_text",
    "level_card_bg",
    "level_card_border",
    "level_card_sep",
    "level_card_title",
    "level_card_desc",
    "level_back_btn_bg",
    "level_back_btn_hover",
    "level_back_btn_border",
    "btn_info_bg",
    "btn_info_hover",
    "btn_guide_bg",
    "btn_guide_hover",
    "btn_reset_bg",
    "btn_reset_hover",
    "btn_submit_bg",
    "btn_submit_hover",
    "view_selector_bg",
    "view_selector_hover",
    "view_selector_border",
    "dropdown_bg",
    "dropdown_hover",
    "dropdown_selected",
    "dropdown_btn_bg",
    "scrollbar_bg",
    "scrollbar_thumb",
    "scrollbar_active",
    "preview_valid_bg",
    "preview_valid_border",
    "preview_invalid_bg",
    "preview_invalid_border",
    "selection_outline",
    "tile_group_text",
    "badge_wyklad",
    "badge_cwiczenia",
    "badge_lab",
    "badge_projekt",
    "badge_seminarium",
    "badge_inne",
    "act_konsultacje",
    "act_badania",
    "act_organizacja",
    "act_inne",
]

DOMYSLNY_MOTYW: Dict[str, Any] = {
    "nazwa_motywu": "Domyślny",
    "bg_main": (245, 245, 245),
    "bg_menu": (255, 255, 255),
    "bg_level_select": (247, 248, 250),
    "panel_bg": (255, 255, 255),
    "panel_border": (208, 213, 221),
    "sidebar_bg": (230, 235, 240),
    "days_col_bg": (240, 240, 240),
    "day_cell_bg": (225, 230, 235),
    "grid_bg": (255, 255, 255),
    "grid_line_hour": (120, 120, 120),
    "grid_line_sub": (225, 225, 225),
    "text_primary": (0, 0, 0),
    "text_secondary": (34, 34, 34),
    "text_muted": (107, 114, 128),
    "text_on_accent": (255, 255, 255),
    "border_primary": (0, 0, 0),
    "menu_subtitle": (34, 34, 34),
    "menu_btn_bg": (227, 28, 37),
    "menu_btn_hover": (195, 20, 28),
    "menu_btn_border": (158, 17, 24),
    "menu_footer_text": (227, 28, 37),
    "level_card_bg": (249, 250, 251),
    "level_card_border": (55, 65, 81),
    "level_card_sep": (229, 231, 235),
    "level_card_title": (17, 24, 39),
    "level_card_desc": (55, 65, 81),
    "level_back_btn_bg": (75, 85, 99),
    "level_back_btn_hover": (55, 65, 81),
    "level_back_btn_border": (31, 41, 55),
    "btn_info_bg": (70, 130, 180),
    "btn_info_hover": (50, 100, 150),
    "btn_guide_bg": (46, 139, 87),
    "btn_guide_hover": (34, 107, 66),
    "btn_reset_bg": (220, 80, 80),
    "btn_reset_hover": (200, 50, 50),
    "btn_submit_bg": (33, 150, 83),
    "btn_submit_hover": (24, 115, 62),
    "view_selector_bg": (248, 188, 122),
    "view_selector_hover": (242, 168, 92),
    "view_selector_border": (185, 115, 45),
    "dropdown_bg": (252, 252, 252),
    "dropdown_hover": (210, 230, 255),
    "dropdown_selected": (173, 216, 230),
    "dropdown_btn_bg": (30, 30, 30),
    "scrollbar_bg": (200, 200, 200),
    "scrollbar_thumb": (100, 100, 100),
    "scrollbar_active": (70, 70, 70),
    "preview_valid_bg": (150, 255, 150),
    "preview_valid_border": (0, 200, 0),
    "preview_invalid_bg": (255, 150, 150),
    "preview_invalid_border": (255, 0, 0),
    "selection_outline": (255, 215, 0),
    "tile_group_text": (240, 248, 255),
    "badge_wyklad": (25, 118, 210),
    "badge_cwiczenia": (46, 125, 50),
    "badge_lab": (142, 36, 170),
    "badge_projekt": (230, 81, 0),
    "badge_seminarium": (0, 131, 143),
    "badge_inne": (70, 85, 105),
    "act_konsultacje": (46, 125, 150),
    "act_badania": (110, 85, 155),
    "act_organizacja": (140, 105, 65),
    "act_inne": (95, 115, 165),
}


def parsuj_kolor_motywu(raw_val: str, fallback: Tuple[int, int, int]) -> Tuple[int, int, int]:
    """Parsuje kolor z formatu '#RRGGBB', 'RRGGBB' lub 'R,G,B' do krotki (R, G, B)."""
    if not raw_val:
        return fallback
    val = raw_val.strip()
    if val.startswith("#"):
        val = val[1:]
    if len(val) == 6 and all(c in "0123456789abcdefABCDEF" for c in val):
        return (int(val[0:2], 16), int(val[2:4], 16), int(val[4:6], 16))
    parts = [p.strip() for p in val.split(",")]
    if len(parts) == 3:
        try:
            rgb = tuple(max(0, min(255, int(p))) for p in parts)
            return (rgb[0], rgb[1], rgb[2])
        except ValueError:
            return fallback
    return fallback


# --- FUNKCJE POMOCNICZE ---
def wlacz_swiadomosc_dpi():
    """Ustawia DPI awareness na Windowsie, aby natywny pełny ekran nie był rozmazany przez skalowanie DPI."""
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass


def oblicz_skale_ui(width: int, height: int) -> float:
    """
    Zwraca bezpieczny współczynnik skali dla kafelków i UI:
    - na mniejszych rozdzielczościach nie spada poniżej 1.05,
    - na dużych (np. 1920x1080) rośnie płynnie z limitem górnym 1.55, zapewniając wyraźny tekst.
    """
    raw_scale = min(width / SCREEN_WIDTH, height / SCREEN_HEIGHT)
    return max(1.05, min(1.55, raw_scale))


def generuj_czytelny_kolor():
    h = random.random()
    s = random.uniform(0.5, 0.8)
    v = random.uniform(0.4, 0.7)
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return (int(r * 255), int(g * 255), int(b * 255))


def przelicz_czas_na_sloty(czas_min: int) -> int:
    """Przelicza czas trwania w minutach (wielokrotność 45 min, min 45, max 180) na sloty 15-min."""
    clamped_min = max(MIN_DURATION_MINUTES, min(MAX_DURATION_MINUTES, czas_min))
    multiples_of_45 = max(1, min(4, round(clamped_min / 45)))
    valid_minutes = multiples_of_45 * 45
    return valid_minutes // 15


def godzina_na_slot(godz_str: str) -> int:
    """Zamienia 'HH:MM' na indeks slotu 15-minutowego względem START_HOUR."""
    parts = godz_str.strip().split(":")
    hh = int(parts[0])
    mm = int(parts[1]) if len(parts) > 1 else 0
    total_min = hh * 60 + mm - START_HOUR * 60
    return max(0, min(TOTAL_SLOTS, total_min // 15))


def slot_na_godzine_str(slot_idx: int) -> str:
    total_minutes = START_HOUR * 60 + slot_idx * 15
    hh = total_minutes // 60
    mm = total_minutes % 60
    return f"{hh:02d}:{mm:02d}"


def rysuj_tekst_z_obramowaniem(
    surface: pygame.Surface,
    font: pygame.font.Font,
    text: str,
    text_color: tuple,
    center_pos: Tuple[int, int],
    outline_color: tuple = BLACK,
    outline_px: int = 0,
):
    """Rysuje tekst bez obramowania (domyślnie outline_px=0)."""
    if not text:
        return
    main_surf = font.render(text, True, text_color)
    cx, cy = center_pos
    m_rect = main_surf.get_rect(center=(cx, cy))
    surface.blit(main_surf, m_rect)


def pobierz_czcionke_dla_dlugosci(
    duration_slots: int,
    scale: float,
    role: str = "title",
    max_width: Optional[int] = None,
) -> pygame.font.Font:
    """
    Zwraca czcionkę dopasowaną do długości zajęć (w slotach 15-min) oraz szerokości kafelka/przycisku.
    Krótsze zajęcia (3-4 sloty) dostają mniejszy rozmiar, dłuższe (6-12 slotów) większy.
    """
    duration_factor = 0.80 + 0.045 * max(0, min(12, duration_slots) - 3)

    if role == "title":
        base_pt = 14.5 * scale * duration_factor
        min_pt, max_pt = 11, 24
        bold = True
    elif role == "button":
        base_pt = 12.0 * scale * (0.82 + 0.038 * max(0, min(12, duration_slots) - 3))
        min_pt, max_pt = 10, 19
        bold = True
    else:  # "group" / "info"
        base_pt = 12.5 * scale * duration_factor
        min_pt, max_pt = 10, 20
        bold = True

    pt = max(min_pt, min(max_pt, int(round(base_pt))))
    font = pygame.font.SysFont("Arial", pt, bold=bold)

    if max_width is not None and max_width > 10:
        while pt > min_pt and font.size("Wq")[0] * 4 > max_width:
            pt -= 1
            font = pygame.font.SysFont("Arial", pt, bold=bold)

    return font


def wydziel_forme_zajec(
    nazwa_przedmiotu: str,
    theme: Optional[Dict[str, Any]] = None,
) -> Tuple[str, Optional[str], Tuple[int, int, int]]:
    """
    Rozbija nazwę typu 'Analiza matematyczna - wykład' na:
    (czysta_nazwa, kod_odznaki_np_W_CW_LAB, kolor_tla_odznaki).
    """
    t = theme or DOMYSLNY_MOTYW
    raw = (nazwa_przedmiotu or "").strip()
    low = raw.lower()

    patterns = [
        (r"\s*[-–—]\s*(wykład|wyklad)\s*$", "W", t["badge_wyklad"]),
        (r"\s*[-–—]\s*(ćwiczenia|cwiczenia)\s*$", "ĆW", t["badge_cwiczenia"]),
        (r"\s*[-–—]\s*(laboratorium|laboratoria|lab\.?)\s*$", "LAB", t["badge_lab"]),
        (r"\s*[-–—]\s*(projekt)\s*$", "PROJ", t["badge_projekt"]),
        (r"\s*[-–—]\s*(seminarium)\s*$", "SEM", t["badge_seminarium"]),
    ]

    for pat, badge, badge_color in patterns:
        m = re.search(pat, raw, flags=re.IGNORECASE)
        if m:
            clean_name = raw[: m.start()].strip()
            return clean_name, badge, badge_color

    if "wykład" in low or "wyklad" in low:
        return raw, "W", t["badge_wyklad"]
    if "ćwiczenia" in low or "cwiczenia" in low:
        return raw, "ĆW", t["badge_cwiczenia"]
    if "laborator" in low or re.search(r"\blab\b", low):
        return raw, "LAB", t["badge_lab"]

    return raw, None, t["badge_inne"]


def rysuj_odznake_formy(
    surface: pygame.Surface,
    badge_text: str,
    badge_color: Tuple[int, int, int],
    badge_font: pygame.font.Font,
    right_x: int,
    center_y: int,
) -> pygame.Rect:
    """Rysuje pigułkę/odznakę [W] / [ĆW] / [LAB] wyrównaną do prawej krawędzi i zwraca jej prostokąt."""
    txt_surf = badge_font.render(badge_text, True, WHITE)
    pad_x = max(5, int(round(badge_font.get_height() * 0.42)))
    pad_y = max(2, int(round(badge_font.get_height() * 0.14)))
    w = txt_surf.get_width() + 2 * pad_x
    h = txt_surf.get_height() + 2 * pad_y
    rect = pygame.Rect(right_x - w, center_y - h // 2, w, h)

    pygame.draw.rect(surface, badge_color, rect, border_radius=5)
    pygame.draw.rect(surface, WHITE, rect, 1, border_radius=5)
    txt_rect = txt_surf.get_rect(center=rect.center)
    surface.blit(txt_surf, txt_rect)
    return rect


def przytnij_tekst_do_szerokosci(text: str, font: pygame.font.Font, max_width: int) -> str:
    """Skraca napis wielokropkiem dopiero wtedy, gdy realnie nie mieści się w max_width."""
    if max_width <= 8:
        return "…"
    if font.size(text)[0] <= max_width:
        return text
    ellipsis = "…"
    avail = max(0, max_width - font.size(ellipsis)[0])
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if font.size(text[:mid])[0] <= avail:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo] + ellipsis


def zawin_tekst(text: str, font: pygame.font.Font, max_width: int) -> List[str]:
    """Łamie długi akapit na linie mieszczące się w zadanej szerokości."""
    words = text.split(" ")
    lines: List[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if font.size(candidate)[0] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


@dataclass
class AktywnoscNauczyciela:
    nazwa: str
    dzien: str
    start_slot: int
    duration_slots: int
    kategoria: str = "Aktywność"
    kolor: tuple = (95, 115, 165)

    @property
    def godzina_rozpoczecia(self) -> str:
        return slot_na_godzine_str(self.start_slot)

    @property
    def godzina_zakonczenia(self) -> str:
        return slot_na_godzine_str(self.start_slot + self.duration_slots)


PLAN_JAN_KOWALSKI: List[Dict[str, Any]] = [
    {"nazwa": "Konsultacje", "dzien": "Wtorek", "start_slot": 16, "duration_slots": 6, "kategoria": "Konsultacje", "kolor": (46, 125, 150)},
    {"nazwa": "Badania naukowe - robotyka", "dzien": "Środa", "start_slot": 8, "duration_slots": 8, "kategoria": "Badania", "kolor": (110, 85, 155)},
    {"nazwa": "Prace organizacyjne katedry", "dzien": "Czwartek", "start_slot": 24, "duration_slots": 4, "kategoria": "Organizacja", "kolor": (140, 105, 65)},
    {"nazwa": "Seminarium doktoranckie", "dzien": "Poniedziałek", "start_slot": 28, "duration_slots": 6, "kategoria": "Badania", "kolor": (110, 85, 155)},
    {"nazwa": "Opieka nad kołem naukowym", "dzien": "Piątek", "start_slot": 12, "duration_slots": 6, "kategoria": "Inne", "kolor": (95, 115, 165)},
]

PLAN_ANNA_NOWAK: List[Dict[str, Any]] = [
    {"nazwa": "Konsultacje", "dzien": "Środa", "start_slot": 20, "duration_slots": 6, "kategoria": "Konsultacje", "kolor": (46, 125, 150)},
    {"nazwa": "Badania naukowe - bazy danych", "dzien": "Poniedziałek", "start_slot": 12, "duration_slots": 8, "kategoria": "Badania", "kolor": (110, 85, 155)},
    {"nazwa": "Seminarium naukowe", "dzien": "Piątek", "start_slot": 8, "duration_slots": 6, "kategoria": "Badania", "kolor": (110, 85, 155)},
    {"nazwa": "Przygotowanie materiałów dydaktycznych", "dzien": "Wtorek", "start_slot": 4, "duration_slots": 6, "kategoria": "Inne", "kolor": (95, 115, 165)},
    {"nazwa": "Rada wydziału / komisja", "dzien": "Czwartek", "start_slot": 28, "duration_slots": 4, "kategoria": "Organizacja", "kolor": (140, 105, 65)},
]

PLAN_PIOTR_ZIELINSKI: List[Dict[str, Any]] = [
    {"nazwa": "Konsultacje", "dzien": "Czwartek", "start_slot": 14, "duration_slots": 6, "kategoria": "Konsultacje", "kolor": (46, 125, 150)},
    {"nazwa": "Badania naukowe - systemy wbudowane", "dzien": "Wtorek", "start_slot": 24, "duration_slots": 8, "kategoria": "Badania", "kolor": (110, 85, 155)},
    {"nazwa": "Przygotowanie stanowisk lab.", "dzien": "Środa", "start_slot": 4, "duration_slots": 6, "kategoria": "Inne", "kolor": (95, 115, 165)},
    {"nazwa": "Seminarium katedralne", "dzien": "Poniedziałek", "start_slot": 20, "duration_slots": 6, "kategoria": "Badania", "kolor": (110, 85, 155)},
    {"nazwa": "Recenzje prac dyplomowych", "dzien": "Piątek", "start_slot": 16, "duration_slots": 6, "kategoria": "Organizacja", "kolor": (140, 105, 65)},
]

PLANY_NAUCZYCIELI_ZMIENNE: Dict[str, List[Dict[str, Any]]] = {
    "dr inż. Jan Kowalski": PLAN_JAN_KOWALSKI,
    "mgr Anna Nowak": PLAN_ANNA_NOWAK,
    "dr Piotr Zieliński": PLAN_PIOTR_ZIELINSKI,
}


# --- MODELE DANYCH ---
@dataclass
class Przedmiot:
    nazwa: str
    opis: str = ""
    wymagane_wyposazenie: List[str] = field(default_factory=list)


@dataclass
class Sala:
    numer: str
    pojemnosc: int
    typ: str = "Ogólna"
    wyposazenie: List[str] = field(default_factory=list)
    budynek: str = "Główny"

    def posiada_wyposazenie(self, wymagany_sprzet: str) -> bool:
        return wymagany_sprzet.lower() in [w.lower() for w in self.wyposazenie]


def bazowa_nazwa_przedmiotu(nazwa_przedmiotu: str) -> str:
    """Zwraca nazwę bazową przedmiotu bez sufiksu formy zajęć."""
    czysta_nazwa, _, _ = wydziel_forme_zajec(nazwa_przedmiotu)
    return czysta_nazwa.strip()


@dataclass
class Nauczyciel:
    imie_nazwisko: str
    specjalizacje: List[str] = field(default_factory=list)

    def czy_prowadzi(self, przedmiot: Przedmiot) -> bool:
        baza_przedmiotu = bazowa_nazwa_przedmiotu(przedmiot.nazwa).casefold()
        for spec in self.specjalizacje:
            baza_spec = bazowa_nazwa_przedmiotu(spec).casefold()
            if baza_spec == baza_przedmiotu:
                return True
        return False


@dataclass
class GrupaStudencka:
    nazwa: str
    liczebnosc: int
    specjalizacja: str = ""
    rok: int = 1


@dataclass
class Zajecie:
    przedmiot: Przedmiot
    nauczyciel: Optional[Nauczyciel] = None
    sala: Optional[Sala] = None
    grupy: List[GrupaStudencka] = field(default_factory=list)
    duration_slots: int = DEFAULT_DURATION_SLOTS
    kolor: tuple = TEAL
    wymagania: List[str] = field(default_factory=list)
    dzien: Optional[str] = None
    godzina_rozpoczecia: Optional[str] = None
    godzina_zakonczenia: Optional[str] = None

    @property
    def grupa(self) -> Optional[GrupaStudencka]:
        return self.grupy[0] if self.grupy else None

    @property
    def czy_wspolny_wyklad(self) -> bool:
        nazwa_low = self.przedmiot.nazwa.lower()
        return len(self.grupy) > 1 or "wykład" in nazwa_low or "wyklad" in nazwa_low

    def nazwy_grup(self) -> List[str]:
        return [g.nazwa for g in self.grupy]

    def dotyczy_grupy(self, nazwa_grupy: Optional[str]) -> bool:
        if nazwa_grupy is None:
            return False
        if not self.grupy:
            return True
        return any(g.nazwa == nazwa_grupy for g in self.grupy)


@dataclass
class PozycjaOceny:
    punkty: int
    opis: str


@dataclass
class WynikOcenyPlanu:
    grupa: str
    punkty_bazowe: int
    punkty_koncowe: int
    pozycje: List[PozycjaOceny] = field(default_factory=list)

    @property
    def ocena_studencka(self) -> float:
        if self.punkty_koncowe >= 90:
            return 5.0
        if self.punkty_koncowe >= 80:
            return 4.5
        if self.punkty_koncowe >= 70:
            return 4.0
        if self.punkty_koncowe >= 60:
            return 3.5
        if self.punkty_koncowe >= 50:
            return 3.0
        return 2.0


# --- KLASY INTERFEJSU ---
class DraggableItem:
    def __init__(self, zajecie: Zajecie, home_x: int, home_y: int, width: int, height: int):
        self.zajecie = zajecie
        self.home_rect = pygame.Rect(home_x, home_y, width, height)
        self.rect = self.home_rect.copy()

        self.dragging = False
        self.is_placed = False

        self.placed_col = -1
        self.placed_row = -1

        self.offset_x = 0
        self.offset_y = 0

    def ustaw_na_planie(self, col: int, row: int):
        self.is_placed = True
        self.dragging = False
        self.placed_col = col
        self.placed_row = row
        self.zajecie.dzien = DAYS[row]
        self.zajecie.godzina_rozpoczecia = slot_na_godzine_str(col)
        self.zajecie.godzina_zakonczenia = slot_na_godzine_str(col + self.zajecie.duration_slots)

    def zdejmij_z_planu(self, reset_assignments: bool = True):
        self.is_placed = False
        self.dragging = False
        self.placed_col = -1
        self.placed_row = -1
        self.zajecie.dzien = None
        self.zajecie.godzina_rozpoczecia = None
        self.zajecie.godzina_zakonczenia = None
        if reset_assignments:
            self.zajecie.nauczyciel = None
            self.zajecie.sala = None

    def get_grid_rect(self, scroll_y: int, grid_start_x: int, grid_start_y: int, day_col_w: int, slot_h: int) -> pygame.Rect:
        x = grid_start_x + self.placed_row * day_col_w
        y = grid_start_y + self.placed_col * slot_h - scroll_y
        w = day_col_w
        h = self.zajecie.duration_slots * slot_h
        return pygame.Rect(x, y, w, h)

    def get_selectors_rects(self, grid_rect: pygame.Rect, scale: float = 1.0) -> Tuple[pygame.Rect, pygame.Rect]:
        pad_x = max(4, int(round(5 * scale)))
        pad_bottom = max(3, int(round(4 * scale)))
        gap = max(3, int(round(4 * scale)))

        # W pionowej siatce kolumna dnia jest szeroka (~200-320 px), a wysokość 45-min kafelka to ~45-60 px.
        # Gdy kafelek jest szeroki lub niewysoki, układamy przyciski obok siebie w 1 wierszu na dole.
        side_by_side = (
            grid_rect.width >= int(round(145 * scale))
            and (grid_rect.height < int(round(92 * scale)) or grid_rect.width >= int(round(205 * scale)))
        )

        if side_by_side:
            btn_h = max(16, min(int(round(22 * scale)), max(16, (grid_rect.height - 6) // 2)))
            avail_w = max(40, grid_rect.width - 2 * pad_x - gap)
            teacher_w = int(round(avail_w * 0.62))
            room_w = max(24, avail_w - teacher_w)
            btn_y = grid_rect.bottom - btn_h - pad_bottom
            teacher_rect = pygame.Rect(grid_rect.left + pad_x, btn_y, teacher_w, btn_h)
            room_rect = pygame.Rect(teacher_rect.right + gap, btn_y, room_w, btn_h)
            return teacher_rect, room_rect

        btn_h = max(16, min(max(17, (grid_rect.height - 14) // 3), int(round(21 * scale))))
        btn_w = max(40, grid_rect.width - 2 * pad_x)
        btn_x = grid_rect.left + pad_x
        room_btn_y = grid_rect.bottom - btn_h - pad_bottom
        teacher_btn_y = room_btn_y - btn_h - gap

        teacher_rect = pygame.Rect(btn_x, teacher_btn_y, btn_w, btn_h)
        room_rect = pygame.Rect(btn_x, room_btn_y, btn_w, btn_h)
        return teacher_rect, room_rect

    def draw_item(
        self,
        surface,
        font,
        rect,
        is_selected=False,
        is_dragging=False,
        show_selectors=False,
        small_font=None,
        scale: float = 1.0,
        theme: Optional[Dict[str, Any]] = None,
    ):
        t = theme or DOMYSLNY_MOTYW
        draw_rect = rect.inflate(-4, -3)
        if draw_rect.width < 8 or draw_rect.height < 8:
            draw_rect = rect.copy()
        color = self.zajecie.kolor

        pygame.draw.rect(surface, color, draw_rect, border_radius=5)
        pygame.draw.rect(surface, t["border_primary"], draw_rect, 1, border_radius=5)

        if is_selected:
            pygame.draw.rect(surface, t["selection_outline"], draw_rect, 3, border_radius=5)

        text_color = t["text_on_accent"] if not is_dragging else t["text_primary"]
        dur = self.zajecie.duration_slots

        clean_name, badge_code, badge_color = wydziel_forme_zajec(self.zajecie.przedmiot.nazwa, theme=t)
        side_pad = max(5, int(round(6 * scale)))
        badge_gap = max(4, int(round(5 * scale)))

        if show_selectors:
            teacher_btn, room_btn = self.get_selectors_rects(draw_rect, scale=scale)
            top_area_bottom = teacher_btn.top - max(2, int(round(3 * scale)))
            avail_top_h = max(12, top_area_bottom - draw_rect.top)

            total_avail_w = max(24, draw_rect.width - 2 * side_pad)
            title_font = pobierz_czcionke_dla_dlugosci(dur, scale=scale, role="title", max_width=total_avail_w)
            group_font = pobierz_czcionke_dla_dlugosci(dur, scale=scale, role="group", max_width=total_avail_w)

            # Dopasuj wysokość czcionki tytułu do dostępnej góry kafelka (ważne dla krótkich zajęć 45-min)
            max_title_h = max(12, avail_top_h - 2)
            if title_font.get_height() > max_title_h:
                pt_fit = max(10, int(round(max_title_h * 0.85)))
                title_font = pygame.font.SysFont("Arial", pt_fit, bold=True)

            top_pad = max(2, int(round(3 * scale)))
            title_h = title_font.get_height()
            title_center_y = min(
                draw_rect.top + top_pad + title_h // 2,
                draw_rect.top + avail_top_h // 2,
            )

            if badge_code:
                badge_pt = max(9, int(round(title_font.get_height() * 0.68)))
                badge_font = pygame.font.SysFont("Arial", badge_pt, bold=True)
                badge_rect = rysuj_odznake_formy(
                    surface,
                    badge_code,
                    badge_color,
                    badge_font,
                    right_x=draw_rect.right - side_pad,
                    center_y=title_center_y,
                )
                avail_title_w = max(18, badge_rect.left - badge_gap - (draw_rect.left + side_pad))
                title_area_cx = (draw_rect.left + side_pad + badge_rect.left - badge_gap) // 2
            else:
                avail_title_w = total_avail_w
                title_area_cx = draw_rect.centerx

            text_str = przytnij_tekst_do_szerokosci(clean_name, title_font, avail_title_w)
            rysuj_tekst_z_obramowaniem(surface, title_font, text_str, text_color, (title_area_cx, title_center_y), outline_px=0)

            # Linia grupy tylko wtedy, gdy mieści się bezpiecznie nad przyciskami
            grp_top = draw_rect.top + top_pad + title_h + max(1, int(round(1 * scale)))
            if self.zajecie.grupy and (grp_top + group_font.get_height() <= top_area_bottom):
                if len(self.zajecie.grupy) > 1:
                    grp_raw = "Grupy: " + ", ".join(g.nazwa for g in self.zajecie.grupy)
                else:
                    grp_raw = f"Grupa: {self.zajecie.grupy[0].nazwa}"
                grp_str = przytnij_tekst_do_szerokosci(grp_raw, group_font, total_avail_w)
                grp_y = grp_top + group_font.get_height() // 2
                rysuj_tekst_z_obramowaniem(surface, group_font, grp_str, t["tile_group_text"], (draw_rect.centerx, grp_y), outline_px=0)

            btn_font = pobierz_czcionke_dla_dlugosci(dur, scale=scale, role="button", max_width=max(20, teacher_btn.width - 8))
            if btn_font.get_height() > max(10, teacher_btn.height - 3):
                btn_font = pygame.font.SysFont("Arial", max(9, teacher_btn.height - 4), bold=True)

            t_avail_w = max(14, teacher_btn.width - 6)
            r_avail_w = max(14, room_btn.width - 6)

            if self.zajecie.nauczyciel is not None:
                raw_t = f"{self.zajecie.nauczyciel.imie_nazwisko} ▼"
            else:
                raw_t = "Prowadzący ▼" if teacher_btn.width < int(round(145 * scale)) else "Wybierz prowadzącego ▼"
            t_label = przytnij_tekst_do_szerokosci(raw_t, btn_font, t_avail_w)

            if self.zajecie.sala is not None:
                raw_r = f"{self.zajecie.sala.numer} ▼"
            else:
                raw_r = "Sala ▼" if room_btn.width < int(round(105 * scale)) else "Wybierz salę ▼"
            r_label = przytnij_tekst_do_szerokosci(raw_r, btn_font, r_avail_w)

            pygame.draw.rect(surface, t["dropdown_btn_bg"], teacher_btn, border_radius=4)
            pygame.draw.rect(surface, t["text_on_accent"], teacher_btn, 1, border_radius=4)
            rysuj_tekst_z_obramowaniem(surface, btn_font, t_label, t["text_on_accent"], teacher_btn.center, outline_px=0)

            pygame.draw.rect(surface, t["dropdown_btn_bg"], room_btn, border_radius=4)
            pygame.draw.rect(surface, t["text_on_accent"], room_btn, 1, border_radius=4)
            rysuj_tekst_z_obramowaniem(surface, btn_font, r_label, t["text_on_accent"], room_btn.center, outline_px=0)
        else:
            total_avail_w = max(20, draw_rect.width - 2 * side_pad)
            sidebar_font = pobierz_czcionke_dla_dlugosci(dur, scale=scale, role="title", max_width=total_avail_w)
            time_font = pobierz_czcionke_dla_dlugosci(dur, scale=scale, role="group", max_width=total_avail_w)
            if badge_code:
                badge_pt = max(9, int(round(sidebar_font.get_height() * 0.70)))
                badge_font = pygame.font.SysFont("Arial", badge_pt, bold=True)
                badge_rect = rysuj_odznake_formy(
                    surface,
                    badge_code,
                    badge_color,
                    badge_font,
                    right_x=draw_rect.right - side_pad,
                    center_y=draw_rect.centery,
                )
                avail_w = max(18, badge_rect.left - badge_gap - (draw_rect.left + side_pad))
                text_cx = (draw_rect.left + side_pad + badge_rect.left - badge_gap) // 2
            else:
                avail_w = total_avail_w
                text_cx = draw_rect.centerx

            mins = self.zajecie.duration_slots * (60 // SLOTS_PER_HOUR)
            show_sub = draw_rect.height >= int(round(46 * scale))
            if show_sub:
                title_y = draw_rect.centery - max(6, time_font.get_height() // 2)
                sub_y = draw_rect.centery + max(7, sidebar_font.get_height() // 2)
                text_str = przytnij_tekst_do_szerokosci(clean_name, sidebar_font, avail_w)
                rysuj_tekst_z_obramowaniem(surface, sidebar_font, text_str, text_color, (text_cx, title_y), outline_px=0)
                sub_raw = f"{mins} min"
                if len(self.zajecie.grupy) > 1:
                    sub_raw += f"  •  {', '.join(g.nazwa for g in self.zajecie.grupy)}"
                sub_str = przytnij_tekst_do_szerokosci(sub_raw, time_font, avail_w)
                rysuj_tekst_z_obramowaniem(surface, time_font, sub_str, t["tile_group_text"], (text_cx, sub_y), outline_px=0)
            else:
                text_str = przytnij_tekst_do_szerokosci(clean_name, sidebar_font, avail_w)
                rysuj_tekst_z_obramowaniem(surface, sidebar_font, text_str, text_color, (text_cx, draw_rect.centery), outline_px=0)

    def draw_sidebar(self, surface, font, is_selected, scroll_y, scale: float = 1.0, theme: Optional[Dict[str, Any]] = None):
        if self.is_placed and not self.dragging:
            return
        draw_rect = self.rect.copy()
        draw_rect.y -= scroll_y
        self.draw_item(surface, font, draw_rect, is_selected=is_selected, scale=scale, theme=theme)

    def draw_on_grid(
        self,
        surface,
        font,
        scroll_y,
        grid_start_x: int,
        grid_start_y: int,
        day_col_w: int,
        slot_h: int,
        small_font=None,
        screen_height=SCREEN_HEIGHT,
        scale: float = 1.0,
        theme: Optional[Dict[str, Any]] = None,
    ):
        if not self.is_placed or self.dragging:
            return

        rect = self.get_grid_rect(scroll_y, grid_start_x, grid_start_y, day_col_w, slot_h)
        if rect.bottom > grid_start_y and rect.top < screen_height:
            self.draw_item(
                surface,
                font,
                rect,
                show_selectors=True,
                small_font=small_font,
                scale=scale,
                theme=theme,
            )


# --- GŁÓWNA GRA ---
class PlannerGame:
    def __init__(self):
        wlacz_swiadomosc_dpi()
        pygame.init()
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.width, self.height = self.screen.get_size()
        if self.width <= 0 or self.height <= 0:
            self.width, self.height = SCREEN_WIDTH, SCREEN_HEIGHT
        pygame.display.set_caption("M.I.R. Planner - Sprint 3")
        self.clock = pygame.time.Clock()

        self.ui_scale = 1.0
        self.sidebar_width = BASE_SIDEBAR_WIDTH
        self.days_column_width = BASE_DAYS_COLUMN_WIDTH
        self.grid_start_x = self.sidebar_width + self.days_column_width
        self.grid_start_y = BASE_GRID_START_Y
        self.slot_width = BASE_SLOT_WIDTH
        self.slot_height = BASE_SLOT_HEIGHT
        self.grid_end_padding = BASE_GRID_END_PADDING

        self.font_small = pygame.font.SysFont("Arial", 13)
        self.font_medium = pygame.font.SysFont("Arial", 16, bold=True)
        self.font_large = pygame.font.SysFont("Arial", 24, bold=True)

        self.draggable_items: List[DraggableItem] = []
        self.dragged_item: Optional[DraggableItem] = None
        self.selected_item: Optional[DraggableItem] = None

        self.sale: List[Sala] = []
        self.nauczyciele: List[Nauczyciel] = []
        self.przedmioty_dict: Dict[str, dict] = {}
        self.grupy_dict: Dict[str, GrupaStudencka] = {}
        self.wymagane_po_grupie: Dict[str, Dict[str, Any]] = {}
        self.sylabusy_dict: Dict[str, Dict[str, Any]] = {}
        self.aktywna_grupa: Optional[str] = None

        # Oddzielne i zbiorcze wyniki oceniania dla wszystkich grup w rozgrywce
        self.oceny_planow: Dict[str, WynikOcenyPlanu] = {}
        self.ostatni_wynik_oceny: Optional[WynikOcenyPlanu] = None
        self.ostatnie_wyniki_wszystkich_grup: List[WynikOcenyPlanu] = []
        self.confirm_yes_btn_rect: Optional[pygame.Rect] = None
        self.confirm_no_btn_rect: Optional[pygame.Rect] = None

        self.ucieknij_btn_text = "Powróć do menu"

        self.plany_nauczycieli: Dict[str, List[AktywnoscNauczyciela]] = {}
        self.view_mode: str = "Plan: 1A (Inf. I rok)"
        self.view_options: List[str] = []
        self.view_selector_rect: pygame.Rect = pygame.Rect(0, 0, 220, 40)
        self.view_dropdown_open: bool = False
        self.view_dropdown_rects: List[Tuple[pygame.Rect, str]] = []
        self.view_dropdown_menu_rect: Optional[pygame.Rect] = None
        self.view_dropdown_scroll_offset: int = 0
        self.view_dropdown_max_visible: int = 6

        self.zapamietane_widoki: Dict[str, Dict[str, Any]] = {
            "Plan grupy": {"scroll_y": 0, "sidebar_scroll_y": 0}
        }

        # Stany nakładek ("sale", "nauczyciele", "przedmioty", "sylabusy", "instrukcja", "potwierdz_ocene", "wynik_oceny")
        self.active_overlay: Optional[str] = None
        self.overlay_scroll_y = 0
        self.max_overlay_scroll_y = 0
        self.overlay_close_btn_rect: Optional[pygame.Rect] = None
        self.overlay_box_rect: Optional[pygame.Rect] = None

        self.open_dropdown_item: Optional[DraggableItem] = None
        self.open_dropdown_kind: Optional[str] = None
        self.dropdown_options: List[Any] = []
        self.dropdown_rects: List[Tuple[pygame.Rect, Any]] = []
        self.dropdown_scroll_offset = 0
        self.dropdown_max_visible = 6
        self.dropdown_menu_rect: Optional[pygame.Rect] = None

        self.btn_sale_rect = pygame.Rect(0, 0, 62, 40)
        self.btn_nauczyciele_rect = pygame.Rect(0, 0, 104, 40)
        self.btn_przedmioty_rect = pygame.Rect(0, 0, 96, 40)
        self.btn_sylabusy_rect = pygame.Rect(0, 0, 90, 40)
        self.btn_instrukcja_rect = pygame.Rect(0, 0, 92, 40)
        self.btn_ucieknij_rect = pygame.Rect(0, 0, 160, 40)
        self.reset_btn_rect = pygame.Rect(0, 0, 124, 40)
        self.btn_przeslij_do_oceny_rect = pygame.Rect(0, 0, 180, 38)

        self.scroll_y = 0
        self.max_scroll_y = 0
        self.day_col_width = BASE_SLOT_WIDTH
        self.grid_total_width = BASE_SLOT_WIDTH * len(DAYS)
        self.grid_visible_height = TOTAL_SLOTS * BASE_SLOT_HEIGHT
        self.grid_header_height = 36

        self.sidebar_scroll_y = 0
        self.max_sidebar_scroll_y = 0

        self.dragging_grid_scrollbar = False
        self.dragging_sidebar_scrollbar = False
        self.dragging_overlay_scrollbar = False
        self.scroll_drag_offset = 0
        self.mouse_down_pos = (0, 0)

        self.konami_sequence = [
            pygame.K_UP,
            pygame.K_UP,
            pygame.K_DOWN,
            pygame.K_DOWN,
            pygame.K_LEFT,
            pygame.K_RIGHT,
            pygame.K_LEFT,
            pygame.K_RIGHT,
            pygame.K_b,
            pygame.K_a,
            pygame.K_RETURN,
        ]
        self.konami_index = 0
        self.easter_egg_until_ms: int = 0
        self.easter_egg_image: Optional[pygame.Surface] = self._wczytaj_obraz_easter_egg()

        self.screen_state: str = "menu"  # "menu", "level_select", "game"
        self.current_level_dir: Optional[str] = None
        self.current_level_name: str = ""
        self.levels_list: List[Dict[str, str]] = []
        self.level_status_message: str = ""
        self.level_scroll_x: int = 0
        self.max_level_scroll_x: int = 0
        self.dragging_level_scrollbar: bool = False
        self.level_card_buttons: List[Tuple[pygame.Rect, Dict[str, str]]] = []
        self.level_back_btn_rect: Optional[pygame.Rect] = None
        self.menu_start_btn_rect: Optional[pygame.Rect] = None
        self.menu_exit_btn_rect: Optional[pygame.Rect] = None
        self.menu_confirm_yes_btn_rect: Optional[pygame.Rect] = None
        self.menu_confirm_no_btn_rect: Optional[pygame.Rect] = None

        self.logo_gif_frames: List[Tuple[pygame.Surface, int]] = self._wczytaj_animowany_gif_tytulu()
        self.logo_gif_index: int = 0
        self.logo_gif_last_tick: int = pygame.time.get_ticks()

        # System motywów kolorystycznych (domyślnie wbudowany motyw bez potrzeby pliku CSV)
        self.available_themes: List[Dict[str, Any]] = []
        self.current_theme: Dict[str, Any] = dict(DOMYSLNY_MOTYW)
        self.theme_selector_rect: pygame.Rect = pygame.Rect(0, 0, 220, 40)
        self.theme_dropdown_open: bool = False
        self.theme_dropdown_rects: List[Tuple[pygame.Rect, Dict[str, Any]]] = []
        self.theme_dropdown_menu_rect: Optional[pygame.Rect] = None
        self.theme_dropdown_scroll_offset: int = 0
        self.theme_dropdown_max_visible: int = 7
        self._wczytaj_motywy_z_folderu()

        self._aktualizuj_skale_i_fonty()
        self._aktualizuj_wymiary_ekranu()

    def _aktualizuj_skale_i_fonty(self):
        self.ui_scale = oblicz_skale_ui(self.width, self.height)

        small_sz = max(14, int(round(14.5 * self.ui_scale)))
        med_sz = max(18, int(round(17.5 * self.ui_scale)))
        large_sz = max(26, int(round(26.0 * self.ui_scale)))

        small_bold = self.ui_scale >= 1.15
        self.font_small = pygame.font.SysFont("Arial", small_sz, bold=small_bold)
        self.font_medium = pygame.font.SysFont("Arial", med_sz, bold=True)
        self.font_large = pygame.font.SysFont("Arial", large_sz, bold=True)

        # Lewy panel musi zmieścić tytuł "M.I.R. Planner" + selektor widoku grupy/nauczyciela
        title_w = self.font_large.size("M.I.R. Planner")[0]
        min_sidebar_for_header = 20 + title_w + max(145, int(round(165 * self.ui_scale)))
        self.sidebar_width = max(int(round(BASE_SIDEBAR_WIDTH * self.ui_scale)), min_sidebar_for_header)

        # Oś godzin po lewej stronie siatki (zamiast kolumny dni)
        self.days_column_width = max(58, int(round(BASE_DAYS_COLUMN_WIDTH * self.ui_scale)))
        self.grid_start_x = self.sidebar_width + self.days_column_width

        self.grid_header_height = max(32, int(round(36 * self.ui_scale)))
        self.grid_start_y = max(96, int(round(BASE_GRID_START_Y * self.ui_scale)))
        self.grid_end_padding = int(round(BASE_GRID_END_PADDING * self.ui_scale))

        right_margin = max(14, int(round(18 * self.ui_scale)))
        submit_h = max(32, int(round(36 * self.ui_scale)))
        bottom_margin = max(10, int(round(12 * self.ui_scale)))
        bottom_reserved = submit_h + bottom_margin * 2

        avail_grid_w = max(350, self.width - self.grid_start_x - right_margin)
        self.day_col_width = max(70, avail_grid_w // len(DAYS))
        self.grid_total_width = self.day_col_width * len(DAYS)
        self.slot_width = self.day_col_width

        avail_grid_h = max(280, self.height - self.grid_start_y - bottom_reserved)
        min_slot_h = max(12, int(round(13.0 * self.ui_scale)))
        self.slot_height = max(min_slot_h, avail_grid_h // TOTAL_SLOTS)

        total_slots_px = TOTAL_SLOTS * self.slot_height
        if total_slots_px <= avail_grid_h:
            self.grid_visible_height = total_slots_px
        else:
            self.grid_visible_height = avail_grid_h

    def _przelicz_pozycje_kafelkow_w_panelu(self):
        gap_y = max(10, int(round(11 * self.ui_scale)))
        start_y = max(102, int(round(104 * self.ui_scale)))
        margin_x = max(12, int(round(14 * self.ui_scale)))
        scrollbar_reserve = max(18, int(round(20 * self.ui_scale)))
        card_w = max(120, self.sidebar_width - margin_x - scrollbar_reserve)

        active_group_name = self._pobierz_aktywna_grupe_widoku()
        curr_y = start_y
        unplaced_bottoms = []
        sorted_items = sorted(
            self.draggable_items,
            key=lambda it: (
                it.zajecie.przedmiot.nazwa.casefold(),
                ",".join(it.zajecie.nazwy_grup()).casefold(),
            ),
        )
        for item in sorted_items:
            unit_h = max(10, int(round(11.5 * self.ui_scale)))
            item_h = max(int(round(46 * self.ui_scale)), item.zajecie.duration_slots * unit_h)
            item_w = card_w
            item_x = margin_x

            if item.is_placed:
                continue

            if not self._czy_kafelek_widoczny_w_panelu(item, active_group_name):
                continue

            y_pos = curr_y
            curr_y += item_h + gap_y

            item.home_rect = pygame.Rect(item_x, y_pos, item_w, item_h)
            unplaced_bottoms.append(item.home_rect.bottom)
            if not item.dragging:
                item.rect = item.home_rect.copy()

        if hasattr(self, "height"):
            if unplaced_bottoms:
                self.max_sidebar_scroll_y = max(0, max(unplaced_bottoms) - self.height + 50)
            else:
                self.max_sidebar_scroll_y = 0
            self.sidebar_scroll_y = max(0, min(self.sidebar_scroll_y, self.max_sidebar_scroll_y))

    def _aktualizuj_wymiary_ekranu(self):
        w, h = self.screen.get_size()
        if w > 0 and h > 0:
            self.width, self.height = w, h

        self._aktualizuj_skale_i_fonty()
        if self.grupy_dict and not self.aktywna_grupa:
            self.aktywna_grupa = next(iter(self.grupy_dict.keys()))
        self._przelicz_pozycje_kafelkow_w_panelu()

        btn_y = max(14, int(round(18 * self.ui_scale)))
        btn_h = max(34, int(round(38 * self.ui_scale)))

        title_w = self.font_large.size("M.I.R. Planner")[0]
        view_x = 20 + title_w + max(10, int(round(12 * self.ui_scale)))
        view_right_limit = self.sidebar_width - max(10, int(round(12 * self.ui_scale)))
        view_w = max(120, view_right_limit - view_x)
        self.view_selector_rect = pygame.Rect(view_x, btn_y, view_w, btn_h)

        top_btn_start_x = self.sidebar_width + max(12, int(round(16 * self.ui_scale)))
        right_margin = max(14, int(round(18 * self.ui_scale)))
        avail_bar_w = max(420, self.width - top_btn_start_x - right_margin)
        gap = max(5, int(round(6 * self.ui_scale)))

        base_widths = [64, 108, 100, 92, 96, 122, 162]
        total_gaps = gap * 6 + gap
        scale_fit = min(self.ui_scale, (avail_bar_w - total_gaps) / sum(base_widths))
        scale_fit = max(0.68, scale_fit)

        w_sale, w_naucz, w_przedm, w_syl, w_inst, w_reset, w_ucieknij = [
            max(46, int(round(bw * scale_fit))) for bw in base_widths
        ]

        self.btn_sale_rect = pygame.Rect(top_btn_start_x, btn_y, w_sale, btn_h)
        self.btn_nauczyciele_rect = pygame.Rect(self.btn_sale_rect.right + gap, btn_y, w_naucz, btn_h)
        self.btn_przedmioty_rect = pygame.Rect(self.btn_nauczyciele_rect.right + gap, btn_y, w_przedm, btn_h)
        self.btn_sylabusy_rect = pygame.Rect(self.btn_przedmioty_rect.right + gap, btn_y, w_syl, btn_h)
        self.btn_instrukcja_rect = pygame.Rect(self.btn_sylabusy_rect.right + gap, btn_y, w_inst, btn_h)

        self.btn_ucieknij_rect = pygame.Rect(self.width - w_ucieknij - right_margin, btn_y, w_ucieknij, btn_h)
        self.reset_btn_rect = pygame.Rect(self.btn_ucieknij_rect.left - w_reset - gap, btn_y, w_reset, btn_h)

        # Przycisk "Prześlij do oceny" pod obszarem planu, po prawej stronie
        submit_w = max(165, int(round(185 * self.ui_scale)))
        submit_h = max(32, int(round(36 * self.ui_scale)))
        grid_bottom_y = self.grid_start_y + self.grid_visible_height
        submit_y = min(self.height - submit_h - 8, grid_bottom_y + max(8, int(round(10 * self.ui_scale))))
        submit_x = max(self.grid_start_x + 12, self.grid_start_x + self.grid_total_width - submit_w)
        self.btn_przeslij_do_oceny_rect = pygame.Rect(submit_x, submit_y, submit_w, submit_h)

        self.max_scroll_y = max(0, (TOTAL_SLOTS * self.slot_height) - self.grid_visible_height)
        self.scroll_y = max(0, min(self.scroll_y, self.max_scroll_y))

        active_group_name = self._pobierz_aktywna_grupe_widoku()
        visible_unplaced = [
            item.home_rect.bottom
            for item in self.draggable_items
            if not item.is_placed and self._czy_kafelek_widoczny_w_panelu(item, active_group_name)
        ]
        if visible_unplaced:
            max_y = max(visible_unplaced)
            self.max_sidebar_scroll_y = max(0, max_y - self.height + 50)
        else:
            self.max_sidebar_scroll_y = 0
        self.sidebar_scroll_y = max(0, min(self.sidebar_scroll_y, self.max_sidebar_scroll_y))

    def _sciezka_pliku(self, nazwa_pliku: str) -> str:
        if getattr(self, "current_level_dir", None):
            lvl_candidate = os.path.join(self.current_level_dir, nazwa_pliku)
            if os.path.exists(lvl_candidate):
                return lvl_candidate
        if os.path.exists(nazwa_pliku):
            return nazwa_pliku
        base_dir = os.path.dirname(os.path.abspath(__file__))
        candidate = os.path.join(base_dir, nazwa_pliku)
        return candidate if os.path.exists(candidate) else nazwa_pliku

    def _split_list_field(self, raw_val: Optional[str]) -> List[str]:
        if not raw_val:
            return []
        sep = "|" if "|" in raw_val else ","
        return [part.strip() for part in raw_val.split(sep) if part.strip()]

    def wczytaj_dane_csv(self):
        sciezka_sale = self._sciezka_pliku("sale.csv")
        if os.path.exists(sciezka_sale):
            with open(sciezka_sale, mode="r", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f, delimiter=";"):
                    pojemnosc = int(row.get("pojemnosc", 30) or 30)
                    typ = (row.get("typ") or "Ogólna").strip()
                    wyposazenie = self._split_list_field(row.get("wyposazenie"))
                    budynek = (row.get("budynek") or "Główny").strip()
                    self.sale.append(
                        Sala(
                            numer=row["numer"].strip(),
                            pojemnosc=pojemnosc,
                            typ=typ,
                            wyposazenie=wyposazenie,
                            budynek=budynek,
                        )
                    )

        sciezka_nauczyciele = self._sciezka_pliku("nauczyciele.csv")
        if os.path.exists(sciezka_nauczyciele):
            with open(sciezka_nauczyciele, mode="r", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f, delimiter=";"):
                    raw_specs = self._split_list_field(row.get("specjalizacje"))
                    specs: List[str] = []
                    for s in raw_specs:
                        baza_s = bazowa_nazwa_przedmiotu(s)
                        if baza_s and all(baza_s.casefold() != existing.casefold() for existing in specs):
                            specs.append(baza_s)
                    self.nauczyciele.append(
                        Nauczyciel(imie_nazwisko=row["imie_nazwisko"].strip(), specjalizacje=specs)
                    )

        sciezka_wymaganezajeciadlagrupy = self._sciezka_pliku("wymaganezajeciadlagrupy.csv")
        if os.path.exists(sciezka_wymaganezajeciadlagrupy):
            with open(sciezka_wymaganezajeciadlagrupy, mode="r", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f, delimiter=";"):
                    grupa = (row.get("grupa") or "").strip()
                    specjalizacja = (row.get("specjalizacja") or "").strip()
                    try:
                        rok = int(row.get("rok", 1) or 1)
                    except ValueError:
                        rok = 1
                    try:
                        liczebnosc = int(row.get("liczebnosc", 20) or 20)
                    except ValueError:
                        liczebnosc = 20
                    wymagane = self._split_list_field(row.get("wymagane_przedmioty"))
                    if grupa:
                        self.grupy_dict[grupa] = GrupaStudencka(
                            nazwa=grupa,
                            liczebnosc=liczebnosc,
                            specjalizacja=specjalizacja,
                            rok=rok,
                        )
                        self.wymagane_po_grupie[grupa] = {
                            "specjalizacja": specjalizacja,
                            "rok": rok,
                            "liczebnosc": liczebnosc,
                            "przedmioty": wymagane,
                        }

        sciezka_sylabusy = self._sciezka_pliku("sylabusy.csv")
        if os.path.exists(sciezka_sylabusy):
            with open(sciezka_sylabusy, mode="r", encoding="utf-8-sig") as f:
                for row in csv.DictReader(f, delimiter=";"):
                    nazwa_p = (row.get("przedmiot") or "").strip()
                    opis = (row.get("opis") or "").strip()
                    wypos = self._split_list_field(row.get("wymagane_wyposazenie"))
                    if nazwa_p:
                        self.sylabusy_dict[nazwa_p] = {
                            "opis": opis,
                            "wymagane_wyposazenie": wypos,
                        }

        sciezka_zajecia = self._sciezka_pliku("zajecia.csv")
        if os.path.exists(sciezka_zajecia):
            wspolne_wyklady_by_key: Dict[Tuple[str, int], Zajecie] = {}

            with open(sciezka_zajecia, mode="r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f, delimiter=";")

                for row in reader:
                    nazwa_przedmiotu = row["przedmiot"].strip()
                    sylabus_info = self.sylabusy_dict.get(nazwa_przedmiotu, {})
                    if nazwa_przedmiotu not in self.przedmioty_dict:
                        self.przedmioty_dict[nazwa_przedmiotu] = {
                            "obj": Przedmiot(
                                nazwa=nazwa_przedmiotu,
                                opis=sylabus_info.get("opis", ""),
                                wymagane_wyposazenie=list(sylabus_info.get("wymagane_wyposazenie", [])),
                            ),
                            "kolor": generuj_czytelny_kolor(),
                        }
                    przedmiot_obj = self.przedmioty_dict[nazwa_przedmiotu]["obj"]
                    kolor_obj = self.przedmioty_dict[nazwa_przedmiotu]["kolor"]

                    nazwa_nauczyciela = row["nauczyciel"].strip()
                    nauczyciel_obj = next(
                        (n for n in self.nauczyciele if n.imie_nazwisko == nazwa_nauczyciela), None
                    )
                    baza_przedm = bazowa_nazwa_przedmiotu(nazwa_przedmiotu)
                    if not nauczyciel_obj:
                        nauczyciel_obj = Nauczyciel(nazwa_nauczyciela, [baza_przedm])
                        self.nauczyciele.append(nauczyciel_obj)
                    elif not nauczyciel_obj.czy_prowadzi(przedmiot_obj):
                        nauczyciel_obj.specjalizacje.append(baza_przedm)

                    numer_sali = row["sala"].strip()
                    sala_obj = next((s for s in self.sale if s.numer == numer_sali), None)
                    if not sala_obj:
                        sala_obj = Sala(numer_sali, 30)
                        self.sale.append(sala_obj)

                    raw_czas = row.get("czas_trwania_min") or str(DEFAULT_DURATION_MINUTES)
                    try:
                        czas_min = int(raw_czas)
                    except ValueError:
                        czas_min = DEFAULT_DURATION_MINUTES
                    duration_slots = przelicz_czas_na_sloty(czas_min)

                    wymagania = self._split_list_field(row.get("wymagania"))
                    if not wymagania and przedmiot_obj.wymagane_wyposazenie:
                        wymagania = list(przedmiot_obj.wymagane_wyposazenie)

                    nazwy_grup_row = self._split_list_field(row.get("grupa"))
                    docelowe_grupy: List[GrupaStudencka] = []
                    if nazwy_grup_row:
                        for g_name in nazwy_grup_row:
                            if g_name not in self.grupy_dict:
                                self.grupy_dict[g_name] = GrupaStudencka(nazwa=g_name, liczebnosc=24)
                            docelowe_grupy.append(self.grupy_dict[g_name])
                    elif self.wymagane_po_grupie:
                        for g_name, g_data in self.wymagane_po_grupie.items():
                            if nazwa_przedmiotu in g_data.get("przedmioty", []):
                                docelowe_grupy.append(self.grupy_dict[g_name])
                        if not docelowe_grupy and self.grupy_dict:
                            docelowe_grupy = [next(iter(self.grupy_dict.values()))]

                    czy_wyklad = ("wykład" in nazwa_przedmiotu.lower()) or ("wyklad" in nazwa_przedmiotu.lower())

                    if czy_wyklad and docelowe_grupy:
                        grupy_wg_roku: Dict[int, List[GrupaStudencka]] = {}
                        for g_obj in docelowe_grupy:
                            grupy_wg_roku.setdefault(g_obj.rok, []).append(g_obj)

                        for rok_val, g_list in grupy_wg_roku.items():
                            for g_name, g_data in self.wymagane_po_grupie.items():
                                g_cand = self.grupy_dict.get(g_name)
                                if (
                                    g_cand is not None
                                    and g_cand.rok == rok_val
                                    and nazwa_przedmiotu in g_data.get("przedmioty", [])
                                    and g_cand not in g_list
                                ):
                                    g_list.append(g_cand)

                            key = (nazwa_przedmiotu, rok_val)
                            if key in wspolne_wyklady_by_key:
                                istniejace_z = wspolne_wyklady_by_key[key]
                                for g_obj in g_list:
                                    if g_obj not in istniejace_z.grupy:
                                        istniejace_z.grupy.append(g_obj)
                            else:
                                zajecie = Zajecie(
                                    przedmiot=przedmiot_obj,
                                    nauczyciel=None,
                                    sala=None,
                                    grupy=list(g_list),
                                    duration_slots=duration_slots,
                                    kolor=kolor_obj,
                                    wymagania=list(wymagania),
                                )
                                wspolne_wyklady_by_key[key] = zajecie
                                item_w = duration_slots * self.slot_width
                                item_x = max(10, (self.sidebar_width - item_w) // 2)
                                item = DraggableItem(zajecie, item_x, 100, item_w, self.slot_height)
                                self.draggable_items.append(item)
                    else:
                        grupy_iter: List[Optional[GrupaStudencka]] = list(docelowe_grupy) if docelowe_grupy else [None]
                        for grupa_obj in grupy_iter:
                            zajecie = Zajecie(
                                przedmiot=przedmiot_obj,
                                nauczyciel=None,
                                sala=None,
                                grupy=[grupa_obj] if grupa_obj is not None else [],
                                duration_slots=duration_slots,
                                kolor=kolor_obj,
                                wymagania=list(wymagania),
                            )
                            item_w = duration_slots * self.slot_width
                            item_x = max(10, (self.sidebar_width - item_w) // 2)
                            item = DraggableItem(zajecie, item_x, 100, item_w, self.slot_height)
                            self.draggable_items.append(item)

        self.draggable_items.sort(
            key=lambda it: (
                it.zajecie.przedmiot.nazwa.casefold(),
                ",".join(it.zajecie.nazwy_grup()).casefold(),
            )
        )

        self._inicjalizuj_plany_nauczycieli()
        self._przelicz_pozycje_kafelkow_w_panelu()

    def _pobierz_uprawnionych_nauczycieli(self, przedmiot: Przedmiot) -> List[Nauczyciel]:
        return [n for n in self.nauczyciele if n.czy_prowadzi(przedmiot)]

    def _otworz_dropdown(self, item: DraggableItem, kind: str):
        if kind == "teacher":
            options = list(self.nauczyciele)
        else:
            options = list(self.sale)

        self.open_dropdown_item = item
        self.open_dropdown_kind = kind
        self.dropdown_options = options
        self.dropdown_rects = []
        self.dropdown_scroll_offset = 0
        self.dropdown_menu_rect = None

    def _zamknij_dropdown(self):
        self.open_dropdown_item = None
        self.open_dropdown_kind = None
        self.dropdown_options = []
        self.dropdown_rects = []
        self.dropdown_scroll_offset = 0
        self.dropdown_menu_rect = None

    @staticmethod
    def _losuj_tekst_ucieczki() -> str:
        return "Idź na piwo" if random.random() < 0.4 else "Ucieknij z wykładu"

    @staticmethod
    def _normalizuj_dzien(dzien_raw: str) -> str:
        clean = (dzien_raw or "").strip().lower()
        mapa = {
            "poniedzialek": "Poniedziałek",
            "poniedziałek": "Poniedziałek",
            "pon": "Poniedziałek",
            "wtorek": "Wtorek",
            "wt": "Wtorek",
            "sroda": "Środa",
            "środa": "Środa",
            "sr": "Środa",
            "śr": "Środa",
            "czwartek": "Czwartek",
            "czw": "Czwartek",
            "piatek": "Piątek",
            "piątek": "Piątek",
            "pt": "Piątek",
        }
        return mapa.get(clean, (dzien_raw or "").strip().capitalize())

    def _wczytaj_plany_nauczycieli_z_csv(self) -> Dict[str, List[AktywnoscNauczyciela]]:
        wynik: Dict[str, List[AktywnoscNauczyciela]] = {}
        t = getattr(self, "current_theme", DOMYSLNY_MOTYW)
        kategoria_kolor = {
            "konsultacje": t["act_konsultacje"],
            "badania": t["act_badania"],
            "organizacja": t["act_organizacja"],
            "inne": t["act_inne"],
        }
        sciezka_plany = self._sciezka_pliku("planynauczycieli.csv")
        if not os.path.exists(sciezka_plany):
            return wynik
        with open(sciezka_plany, mode="r", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f, delimiter=";"):
                imie = (row.get("imie_nazwisko") or "").strip()
                raw_acts = (row.get("aktywnosci") or "").strip()
                if not imie:
                    continue
                lista: List[AktywnoscNauczyciela] = wynik.setdefault(imie, [])
                for entry in raw_acts.split(";"):
                    entry = entry.strip()
                    if not entry:
                        continue
                    parts = [p.strip() for p in entry.split("|")]
                    if len(parts) >= 3:
                        nazwa = parts[0]
                        dzien = self._normalizuj_dzien(parts[1])
                        godz_zakres = parts[2]
                        kategoria = parts[3] if len(parts) >= 4 else "Aktywność"
                        if "-" in godz_zakres:
                            g_od, g_do = godz_zakres.split("-", 1)
                            s_slot = godzina_na_slot(g_od)
                            e_slot = godzina_na_slot(g_do)
                            dur = max(1, e_slot - s_slot)
                        else:
                            s_slot = godzina_na_slot(godz_zakres)
                            dur = 6
                        kolor = kategoria_kolor.get(kategoria.strip().lower(), t["act_inne"])
                        lista.append(
                            AktywnoscNauczyciela(
                                nazwa=nazwa,
                                dzien=dzien,
                                start_slot=s_slot,
                                duration_slots=dur,
                                kategoria=kategoria,
                                kolor=kolor,
                            )
                        )
        return wynik

    def _pobierz_nazwy_grup(self) -> List[str]:
        if self.wymagane_po_grupie:
            return list(self.wymagane_po_grupie.keys())
        return list(self.grupy_dict.keys())

    def _pobierz_aktywna_grupe_widoku(self) -> Optional[str]:
        if self.view_mode.startswith("Plan grupy: "):
            return self.view_mode[len("Plan grupy: "):]
        if self.view_mode == "Plan grupy":
            grupy = self._pobierz_nazwy_grup()
            return grupy[0] if grupy else None
        return None

    def _pobierz_aktywnego_nauczyciela_widoku(self) -> Optional[str]:
        if self.view_mode.startswith("Plan nauczyciela: "):
            return self.view_mode[len("Plan nauczyciela: "):]
        if self.view_mode.startswith("Plan: "):
            return self.view_mode[len("Plan: "):]
        if self._pobierz_aktywna_grupe_widoku() is None and self.view_mode in self.plany_nauczycieli:
            return self.view_mode
        return None

    def _czy_kafelek_widoczny_w_panelu(self, item: DraggableItem, active_group_name: Optional[str]) -> bool:
        if active_group_name is None:
            return False
        return item.zajecie.dotyczy_grupy(active_group_name)

    def _czy_kafelek_widoczny_na_siatce(self, item: DraggableItem) -> bool:
        if not item.is_placed:
            return False
        active_group = self._pobierz_aktywna_grupe_widoku()
        if active_group is not None:
            return item.zajecie.dotyczy_grupy(active_group)
        active_teacher = self._pobierz_aktywnego_nauczyciela_widoku()
        if active_teacher is not None:
            return item.zajecie.nauczyciel is not None and item.zajecie.nauczyciel.imie_nazwisko == active_teacher
        return False

    def _inicjalizuj_plany_nauczycieli(self):
        self.plany_nauczycieli = self._wczytaj_plany_nauczycieli_z_csv()
        self.view_options = []

        nazwy_grup = self._pobierz_nazwy_grup()
        for g_name in nazwy_grup:
            g_label = f"Plan grupy: {g_name}"
            if g_label not in self.view_options:
                self.view_options.append(g_label)
            if g_label not in self.zapamietane_widoki:
                self.zapamietane_widoki[g_label] = {"scroll_y": 0, "sidebar_scroll_y": 0}

        if not self.view_options:
            self.view_options.append("Plan grupy")

        fallback_templates = [
            [
                {"nazwa": "Konsultacje", "dzien": "Wtorek", "start_slot": 16, "duration_slots": 6, "kategoria": "Konsultacje", "kolor": (46, 125, 150)},
                {"nazwa": "Badania naukowe", "dzien": "Czwartek", "start_slot": 12, "duration_slots": 8, "kategoria": "Badania", "kolor": (110, 85, 155)},
            ],
        ]

        wszyscy_nauczyciele = [n.imie_nazwisko for n in self.nauczyciele]
        for imie_csv in self.plany_nauczycieli.keys():
            if imie_csv not in wszyscy_nauczyciele:
                wszyscy_nauczyciele.append(imie_csv)

        for idx, imie_n in enumerate(wszyscy_nauczyciele):
            if imie_n not in self.plany_nauczycieli:
                raw_acts = PLANY_NAUCZYCIELI_ZMIENNE.get(imie_n, fallback_templates[idx % len(fallback_templates)])
                self.plany_nauczycieli[imie_n] = [
                    AktywnoscNauczyciela(
                        nazwa=a["nazwa"],
                        dzien=a["dzien"],
                        start_slot=int(a["start_slot"]),
                        duration_slots=int(a["duration_slots"]),
                        kategoria=a.get("kategoria", "Aktywność"),
                        kolor=tuple(a.get("kolor", (95, 115, 165))),
                    )
                    for a in raw_acts
                ]
            view_label = imie_n
            if view_label not in self.view_options:
                self.view_options.append(view_label)
            if view_label not in self.zapamietane_widoki:
                self.zapamietane_widoki[view_label] = {"scroll_y": 0, "sidebar_scroll_y": 0}

        if self.view_mode not in self.view_options:
            self.view_mode = self.view_options[0]

    def _zapamietaj_obecny_widok(self):
        self.zapamietane_widoki[self.view_mode] = {
            "scroll_y": self.scroll_y,
            "sidebar_scroll_y": self.sidebar_scroll_y,
        }

    def przelacz_widok(self, nowy_widok: str):
        self._inicjalizuj_plany_nauczycieli()
        if nowy_widok not in self.view_options:
            return
        self._zapamietaj_obecny_widok()
        self._zamknij_dropdown()
        self.view_mode = nowy_widok
        self.selected_item = None
        self.dragged_item = None
        self._przelicz_pozycje_kafelkow_w_panelu()
        stan = self.zapamietane_widoki.get(nowy_widok, {"scroll_y": 0, "sidebar_scroll_y": 0})
        self.scroll_y = max(0, min(stan.get("scroll_y", 0), self.max_scroll_y))
        self.sidebar_scroll_y = max(0, min(stan.get("sidebar_scroll_y", 0), self.max_sidebar_scroll_y))

    def nauczyciel_ma_aktywnosc_w_czasie(self, nauczyciel: Optional[Nauczyciel], row_idx: int, start_slot: int, duration_slots: int) -> bool:
        if nauczyciel is None or row_idx < 0 or row_idx >= len(DAYS):
            return False
        dzien = DAYS[row_idx]
        aktywnosci = self.plany_nauczycieli.get(nauczyciel.imie_nazwisko, [])
        end_slot = start_slot + duration_slots
        for akt in aktywnosci:
            if akt.dzien == dzien:
                akt_start = akt.start_slot
                akt_end = akt.start_slot + akt.duration_slots
                if max(akt_start, start_slot) < min(akt_end, end_slot):
                    return True
        return False

    # --- SYSTEM OCENIANIA PLANU (ZASADY Z ZASADY_OCENIANIA_TEKST) ---
    def ocen_plan_grupy(self, nazwa_grupy: str) -> WynikOcenyPlanu:
        """
        Ocenia plan dla wskazanej grupy według zasad z ZASADY_OCENIANIA_TEKST.
        Ocena jest w pełni deterministyczna (dla identycznego planu zawsze taka sama).
        """
        punkty_bazowe = 100
        punkty = punkty_bazowe
        pozycje: List[PozycjaOceny] = []

        # Zajęcia umieszczone w planie dotyczącym danej grupy, posortowane deterministycznie
        placed_group_items = [
            it for it in self.draggable_items
            if it.is_placed and it.zajecie.dotyczy_grupy(nazwa_grupy)
        ]
        placed_group_items.sort(
            key=lambda it: (
                it.placed_row,
                it.placed_col,
                it.zajecie.przedmiot.nazwa,
                ",".join(it.zajecie.nazwy_grup()),
            )
        )

        # Wszystkie umieszczone zajęcia w systemie (do sprawdzania kolizji nauczyciela)
        all_placed_items = [it for it in self.draggable_items if it.is_placed]
        all_placed_items.sort(
            key=lambda it: (
                it.placed_row,
                it.placed_col,
                it.zajecie.przedmiot.nazwa,
                ",".join(it.zajecie.nazwy_grup()),
            )
        )

        # 1. Zajęcia w poniedziałki w godz. 8:00 - 8:30 (slot 0..2): -2 pkt za każde takie zajęcie
        slot_8_00 = godzina_na_slot("08:00")
        slot_8_30 = godzina_na_slot("08:30")
        slot_16_00 = godzina_na_slot("16:00")
        slot_18_00 = godzina_na_slot("18:00")

        for it in placed_group_items:
            if it.placed_row == 0 and it.placed_col < slot_8_30 and (it.placed_col + it.zajecie.duration_slots) > slot_8_00:
                punkty -= 2
                pozycje.append(
                    PozycjaOceny(
                        -2,
                        f"Poniedziałek 8:00-8:30 ({it.zajecie.przedmiot.nazwa}, {slot_na_godzine_str(it.placed_col)}-{slot_na_godzine_str(it.placed_col + it.zajecie.duration_slots)})",
                    )
                )

        # 2. Zajęcia w piątki kończące się po godz. 16:00: -4 pkt za każde takie zajęcie
        for it in placed_group_items:
            end_slot = it.placed_col + it.zajecie.duration_slots
            if it.placed_row == 4 and end_slot > slot_16_00:
                punkty -= 4
                pozycje.append(
                    PozycjaOceny(
                        -4,
                        f"Piątek po 16:00 ({it.zajecie.przedmiot.nazwa}, koniec {slot_na_godzine_str(end_slot)})",
                    )
                )

        # Grupowanie zajęć grupy po dniach
        items_by_day: Dict[int, List[DraggableItem]] = {r: [] for r in range(len(DAYS))}
        for it in placed_group_items:
            if 0 <= it.placed_row < len(DAYS):
                items_by_day[it.placed_row].append(it)

        day_ended_after_18: Dict[int, bool] = {r: False for r in range(len(DAYS))}

        for r in range(len(DAYS)):
            dzien = DAYS[r]
            day_items = sorted(items_by_day[r], key=lambda x: (x.placed_col, x.placed_col + x.zajecie.duration_slots))

            if not day_items:
                # Dzień bez zajęć: +5 pkt
                punkty += 5
                pozycje.append(PozycjaOceny(+5, f"Dzień bez zajęć ({dzien})"))
                continue

            # Sprawdzenie czy jakiekolwiek zajęcia tego dnia kończą się po 18:00
            max_end = max(it.placed_col + it.zajecie.duration_slots for it in day_items)
            min_start = min(it.placed_col for it in day_items)
            if max_end > slot_18_00:
                day_ended_after_18[r] = True

            # Tylko jedne zajęcia danego dnia i kończą się po 18:00: -5 pkt
            if len(day_items) == 1 and max_end > slot_18_00:
                punkty -= 5
                pozycje.append(
                    PozycjaOceny(
                        -5,
                        f"Tylko jedne zajęcia w dn. {dzien} i kończą się po 18:00 ({day_items[0].zajecie.przedmiot.nazwa})",
                    )
                )

            # Dwa lub więcej zajęć w tym samym momencie (dla grupy): -100 pkt
            overlap_pairs = 0
            for i in range(len(day_items)):
                s1 = day_items[i].placed_col
                e1 = s1 + day_items[i].zajecie.duration_slots
                for j in range(i + 1, len(day_items)):
                    s2 = day_items[j].placed_col
                    e2 = s2 + day_items[j].zajecie.duration_slots
                    if max(s1, s2) < min(e1, e2):
                        overlap_pairs += 1
            if overlap_pairs > 0:
                kara = -100 * overlap_pairs
                punkty += kara
                pozycje.append(
                    PozycjaOceny(
                        kara,
                        f"Nakładające się zajęcia w dn. {dzien} ({overlap_pairs} kolizji)",
                    )
                )

            # Przerwy między kolejnymi zajęciami w danym dniu
            max_gap_slots = 0
            for i in range(len(day_items) - 1):
                curr_end = day_items[i].placed_col + day_items[i].zajecie.duration_slots
                next_start = day_items[i + 1].placed_col
                gap_slots = next_start - curr_end
                if gap_slots > max_gap_slots:
                    max_gap_slots = gap_slots

                if gap_slots < 0:
                    continue
                elif gap_slots < 1:
                    # Przerwa między zajęciami < 15 min: -3 pkt
                    punkty -= 3
                    pozycje.append(
                        PozycjaOceny(
                            -3,
                            f"Przerwa < 15 min w dn. {dzien} między {day_items[i].zajecie.przedmiot.nazwa} a {day_items[i+1].zajecie.przedmiot.nazwa}",
                        )
                    )
                elif gap_slots > 4:
                    # Przerwa dłuższa niż 1 godz. (4 sloty po 15 min): -1 pkt za każde 30 min (2 sloty)
                    nadwyzka_sloty = gap_slots - 4
                    krok_30m = (nadwyzka_sloty + 1) // 2
                    kara_przerwa = -1 * krok_30m
                    punkty += kara_przerwa
                    pozycje.append(
                        PozycjaOceny(
                            kara_przerwa,
                            f"Przerwa > 1 godz. w dn. {dzien} ({gap_slots * 15} min, {krok_30m}x30 min ponad 1h)",
                        )
                    )

            # Dzień od rozpoczęcia do zakończenia zajęć > 8 godz. (32 sloty po 15 min): -4 pkt
            span_slots = max_end - min_start
            if span_slots > 32:
                punkty -= 4
                pozycje.append(
                    PozycjaOceny(
                        -4,
                        f"Dzień {dzien} trwa > 8 godz. ({span_slots * 15 / 60:.1f} godz.)",
                    )
                )
                # Brak przerwy >= 30 min (2 sloty) przy dniu trwającym > 8 godz.: -5 pkt
                if max_gap_slots < 2:
                    punkty -= 5
                    pozycje.append(
                        PozycjaOceny(
                            -5,
                            f"Brak przerwy >= 30 min w dn. {dzien} trwającym > 8 godz.",
                        )
                    )

        # 3. Zajęcia 8:00-8:30, gdy poprzedniego dnia kończyły się po 18:00: -5 pkt
        for r in range(1, len(DAYS)):
            if day_ended_after_18[r - 1]:
                dzien = DAYS[r]
                for it in items_by_day[r]:
                    if it.placed_col < slot_8_30 and (it.placed_col + it.zajecie.duration_slots) > slot_8_00:
                        punkty -= 5
                        pozycje.append(
                            PozycjaOceny(
                                -5,
                                f"Zajęcia 8:00-8:30 w dn. {dzien} po dniu kończącym się po 18:00 ({DAYS[r-1]})",
                            )
                        )

        # 4. Brak wymaganego przedmiotu grupy w planie: -100 pkt
        wymagane_lista = self.wymagane_po_grupie.get(nazwa_grupy, {}).get("przedmioty", [])
        umieszczone_nazwy = {it.zajecie.przedmiot.nazwa for it in placed_group_items}
        for req_p in wymagane_lista:
            if req_p not in umieszczone_nazwy:
                punkty -= 100
                pozycje.append(PozycjaOceny(-100, f"Brak wymaganego przedmiotu: {req_p}"))

        # 5. Przypisanie zajęć do sali w której nie ma wymaganego sprzętu: -5 pkt
        for it in placed_group_items:
            wymagany_sprzet = list(it.zajecie.wymagania or it.zajecie.przedmiot.wymagane_wyposazenie or [])
            if wymagany_sprzet:
                if it.zajecie.sala is None:
                    punkty -= 5
                    pozycje.append(
                        PozycjaOceny(
                            -5,
                            f"Brak przypisanej sali (wymagany sprzęt: {', '.join(wymagany_sprzet)}) dla {it.zajecie.przedmiot.nazwa}",
                        )
                    )
                else:
                    brakujacy = [w for w in wymagany_sprzet if not it.zajecie.sala.posiada_wyposazenie(w)]
                    if brakujacy:
                        punkty -= 5
                        pozycje.append(
                            PozycjaOceny(
                                -5,
                                f"Sala {it.zajecie.sala.numer} bez sprzętu ({', '.join(brakujacy)}) dla {it.zajecie.przedmiot.nazwa}",
                            )
                        )

        # 6. Przypisanie zajęć w trakcie, gdy nauczyciel ma w swoim planie inne aktywności: -10 pkt
        for it in placed_group_items:
            if it.zajecie.nauczyciel is not None:
                if self.nauczyciel_ma_aktywnosc_w_czasie(
                    it.zajecie.nauczyciel,
                    it.placed_row,
                    it.placed_col,
                    it.zajecie.duration_slots,
                ):
                    punkty -= 10
                    pozycje.append(
                        PozycjaOceny(
                            -10,
                            f"Kolizja z aktywnością nauczyciela ({it.zajecie.nauczyciel.imie_nazwisko}, {DAYS[it.placed_row]} {slot_na_godzine_str(it.placed_col)})",
                        )
                    )

        # 7. Nauczyciel ma w jednym momencie >= 2 zajęcia oraz przerwa < 15 min między zajęciami nauczyciela: -100 pkt / -3 pkt
        by_teacher: Dict[str, List[DraggableItem]] = {}
        for it in all_placed_items:
            if it.zajecie.nauczyciel is not None:
                by_teacher.setdefault(it.zajecie.nauczyciel.imie_nazwisko, []).append(it)

        for t_name, t_items in by_teacher.items():
            # Sprawdzamy tylko zajęcia dotykające ocenianej grupy, aby ocena była powiązana z planem grupy
            t_day_groups: Dict[int, List[DraggableItem]] = {r: [] for r in range(len(DAYS))}
            for ti in t_items:
                if 0 <= ti.placed_row < len(DAYS):
                    t_day_groups[ti.placed_row].append(ti)

            for r in range(len(DAYS)):
                row_t_items = sorted(t_day_groups[r], key=lambda x: (x.placed_col, x.placed_col + x.zajecie.duration_slots))
                for i in range(len(row_t_items)):
                    a = row_t_items[i]
                    a_start = a.placed_col
                    a_end = a_start + a.zajecie.duration_slots
                    for j in range(i + 1, len(row_t_items)):
                        b = row_t_items[j]
                        b_start = b.placed_col
                        b_end = b_start + b.zajecie.duration_slots

                        a_in_group = a.zajecie.dotyczy_grupy(nazwa_grupy)
                        b_in_group = b.zajecie.dotyczy_grupy(nazwa_grupy)
                        if not (a_in_group or b_in_group):
                            continue

                        if max(a_start, b_start) < min(a_end, b_end):
                            punkty -= 100
                            pozycje.append(
                                PozycjaOceny(
                                    -100,
                                    f"Nauczyciel {t_name} ma >= 2 zajęcia w tym samym czasie ({DAYS[r]})",
                                )
                            )
                        else:
                            gap = max(a_start, b_start) - min(a_end, b_end)
                            if gap < 1:
                                punkty -= 3
                                pozycje.append(
                                    PozycjaOceny(
                                        -3,
                                        f"Nauczyciel {t_name} ma przerwę < 15 min między zajęciami ({DAYS[r]})",
                                    )
                                )

        punkty_koncowe = max(0, min(100, punkty))
        return WynikOcenyPlanu(
            grupa=nazwa_grupy,
            punkty_bazowe=punkty_bazowe,
            punkty_koncowe=punkty_koncowe,
            pozycje=pozycje,
        )

    def otworz_potwierdzenie_oceny(self):
        """Otwiera okienko potwierdzenia przesłania planu dla wszystkich grup jednocześnie."""
        self.confirm_yes_btn_rect = None
        self.confirm_no_btn_rect = None
        self._otworz_overlay("potwierdz_ocene")

    def przeslij_plan_do_oceny(self):
        """Ocenia jednocześnie plany wszystkich grup dostępnych w rozgrywce i otwiera podsumowanie."""
        wszystkie_grupy = self._pobierz_nazwy_grup()
        if not wszystkie_grupy:
            grupy_z_kafelkow = sorted(
                {g.nazwa for it in self.draggable_items for g in it.zajecie.grupy},
                key=str.casefold,
            )
            wszystkie_grupy = grupy_z_kafelkow

        if not wszystkie_grupy:
            return

        self.oceny_planow.clear()
        wyniki_zbiorcze: List[WynikOcenyPlanu] = []
        for grupa in wszystkie_grupy:
            wynik_grupy = self.ocen_plan_grupy(grupa)
            self.oceny_planow[grupa] = wynik_grupy
            wyniki_zbiorcze.append(wynik_grupy)

        self.ostatnie_wyniki_wszystkich_grup = wyniki_zbiorcze
        aktywna = self._pobierz_aktywna_grupe_widoku()
        if aktywna and aktywna in self.oceny_planow:
            self.ostatni_wynik_oceny = self.oceny_planow[aktywna]
        else:
            self.ostatni_wynik_oceny = wyniki_zbiorcze[0]

        self._otworz_overlay("wynik_oceny")

    def reset_plan(self):
        self._zamknij_dropdown()
        for item in self.draggable_items:
            item.zdejmij_z_planu()
        self._przelicz_pozycje_kafelkow_w_panelu()
        self.ucieknij_btn_text = "Powróć do menu"

        self.selected_item = None
        self.dragged_item = None

    def _znajdz_kolidujace_zajecia_dla_wykladu(
        self,
        lecture_item: DraggableItem,
        target_col: int,
        target_row: int,
    ) -> List[DraggableItem]:
        kolidujace: List[DraggableItem] = []
        target_start = target_col
        target_end = target_col + lecture_item.zajecie.duration_slots
        lecture_groups = set(lecture_item.zajecie.nazwy_grup())
        lecture_teacher = (
            lecture_item.zajecie.nauczyciel.imie_nazwisko
            if lecture_item.zajecie.nauczyciel is not None
            else None
        )
        lecture_room = (
            lecture_item.zajecie.sala.numer
            if lecture_item.zajecie.sala is not None
            else None
        )

        for other in self.draggable_items:
            if not other.is_placed or other == lecture_item:
                continue
            if other.placed_row != target_row:
                continue
            other_start = other.placed_col
            other_end = other.placed_col + other.zajecie.duration_slots
            if max(other_start, target_start) >= min(other_end, target_end):
                continue

            other_groups = set(other.zajecie.nazwy_grup())
            wspolna_grupa = bool(lecture_groups & other_groups) or (not lecture_groups) or (not other_groups)
            ten_sam_nauczyciel = (
                lecture_teacher is not None
                and other.zajecie.nauczyciel is not None
                and other.zajecie.nauczyciel.imie_nazwisko == lecture_teacher
            )
            ta_sama_sala = (
                lecture_room is not None
                and other.zajecie.sala is not None
                and other.zajecie.sala.numer == lecture_room
            )
            if wspolna_grupa or ten_sam_nauczyciel or ta_sama_sala:
                kolidujace.append(other)

        return kolidujace

    def _umiesc_kafelek_z_obsluga_kolizji(
        self,
        item: DraggableItem,
        target_col: int,
        target_row: int,
    ):
        if item.zajecie.czy_wspolny_wyklad:
            kolidujace = self._znajdz_kolidujace_zajecia_dla_wykladu(item, target_col, target_row)
            for kol in kolidujace:
                kol.zdejmij_z_planu(reset_assignments=False)
                kol.rect = kol.home_rect.copy()
        item.ustaw_na_planie(target_col, target_row)
        self._przelicz_pozycje_kafelkow_w_panelu()

    def can_place(
        self,
        target_col: int,
        target_row: int,
        duration: int,
        ignore_item: Optional[DraggableItem] = None,
        teacher_plan_name: Optional[str] = None,
        moving_item: Optional[DraggableItem] = None,
    ) -> bool:
        if target_row < 0 or target_row >= len(DAYS):
            return False
        if target_col < 0 or target_col + duration > TOTAL_SLOTS:
            return False

        target_start = target_col
        target_end = target_col + duration
        ref_item = moving_item or ignore_item

        if ref_item is not None and ref_item.zajecie.czy_wspolny_wyklad:
            return True

        if ref_item is not None and ref_item.zajecie.grupy:
            target_groups = set(ref_item.zajecie.nazwy_grup())
        else:
            ag = self._pobierz_aktywna_grupe_widoku()
            target_groups = {ag} if ag else set()

        target_teacher = ref_item.zajecie.nauczyciel.imie_nazwisko if (ref_item and ref_item.zajecie.nauczyciel) else teacher_plan_name
        target_room = ref_item.zajecie.sala.numer if (ref_item and ref_item.zajecie.sala) else None

        for item in self.draggable_items:
            if item.is_placed and item != ignore_item:
                if item.placed_row == target_row:
                    item_start = item.placed_col
                    item_end = item.placed_col + item.zajecie.duration_slots

                    if max(item_start, target_start) < min(item_end, target_end):
                        item_groups = set(item.zajecie.nazwy_grup())
                        same_group = (not target_groups) or (not item_groups) or bool(target_groups & item_groups)
                        same_teacher = (
                            target_teacher is not None
                            and item.zajecie.nauczyciel is not None
                            and item.zajecie.nauczyciel.imie_nazwisko == target_teacher
                        )
                        same_room = (
                            target_room is not None
                            and item.zajecie.sala is not None
                            and item.zajecie.sala.numer == target_room
                        )
                        if same_group or same_teacher or same_room:
                            return False

        if teacher_plan_name:
            dzien = DAYS[target_row]
            for akt in self.plany_nauczycieli.get(teacher_plan_name, []):
                if akt.dzien == dzien:
                    akt_start = akt.start_slot
                    akt_end = akt.start_slot + akt.duration_slots
                    if max(akt_start, target_start) < min(akt_end, target_end):
                        return False
        return True

    @staticmethod
    def _wczytaj_obraz_easter_egg() -> Optional[pygame.Surface]:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base_dir, "obraz.png")
        if os.path.exists(path):
            try:
                return pygame.image.load(path).convert_alpha()
            except Exception:
                pass
        return None

    def get_overlay_scrollbar_rect(self) -> Optional[pygame.Rect]:
        if self.max_overlay_scroll_y <= 0:
            return None
        box_width = 780
        box_height = 540
        box_x = (self.width - box_width) // 2
        box_y = (self.height - box_height) // 2
        visible_height = box_height - 110
        sb_x = box_x + box_width - 18
        sb_y = box_y + 68
        sb_h = visible_height
        handle_h = max(25, int(sb_h * (sb_h / (sb_h + self.max_overlay_scroll_y))))
        handle_y = sb_y + int((self.overlay_scroll_y / self.max_overlay_scroll_y) * (sb_h - handle_h))
        return pygame.Rect(sb_x, handle_y, 8, handle_h)

    def get_grid_scrollbar_rect(self):
        if self.max_scroll_y <= 0:
            return None
        bar_x = self.grid_start_x + self.grid_total_width + 4
        bar_y = self.grid_start_y
        bar_height = self.grid_visible_height
        handle_height = max(30, int(bar_height * (bar_height / (bar_height + self.max_scroll_y))))
        handle_y = bar_y + int((self.scroll_y / self.max_scroll_y) * (bar_height - handle_height))
        return pygame.Rect(bar_x, handle_y, 10, handle_height)

    def get_sidebar_scrollbar_rect(self):
        if self.max_sidebar_scroll_y <= 0:
            return None
        bar_x = self.sidebar_width - 15
        bar_height = self.height - 100
        bar_y = 80
        handle_height = max(30, bar_height * (bar_height / (bar_height + self.max_sidebar_scroll_y)))
        handle_y = bar_y + (self.sidebar_scroll_y / self.max_sidebar_scroll_y) * (bar_height - handle_height)
        return pygame.Rect(bar_x, handle_y, 10, handle_height)

    def _otworz_overlay(self, nazwa: str):
        self._zamknij_dropdown()
        self.active_overlay = nazwa
        self.overlay_scroll_y = 0


    # --- MENU GŁÓWNE I WYBÓR POZIOMU ---
    @staticmethod
    def _wczytaj_animowany_gif_tytulu() -> List[Tuple[pygame.Surface, int]]:
        """Wczytuje wszystkie klatki animowanego pliku cooltext520747871428669.gif."""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        cwd_dir = os.getcwd()
        candidates = [
            os.path.join(base_dir, "cooltext520747871428669.gif"),
            os.path.join(cwd_dir, "cooltext520747871428669.gif"),
            "cooltext520747871428669.gif",
        ]
        for root_dir in (base_dir, cwd_dir):
            if os.path.isdir(root_dir):
                for fname in os.listdir(root_dir):
                    if fname.lower().endswith(".gif") and "cooltext" in fname.lower():
                        candidates.append(os.path.join(root_dir, fname))

        gif_path = next((p for p in candidates if os.path.isfile(p)), None)
        if not gif_path:
            return []

        frames: List[Tuple[pygame.Surface, int]] = []
        try:
            from PIL import Image, ImageSequence
            with Image.open(gif_path) as im:
                canvas = Image.new("RGBA", im.size, (255, 255, 255, 0))
                for frame in ImageSequence.Iterator(im):
                    dur = int(frame.info.get("duration", im.info.get("duration", 70)) or 70)
                    frame_rgba = frame.convert("RGBA")
                    composed = Image.alpha_composite(canvas.copy(), frame_rgba)
                    surf = pygame.image.fromstring(composed.tobytes(), composed.size, "RGBA").convert_alpha()
                    frames.append((surf, max(25, dur)))
                    disposal = frame.info.get("disposal", 0)
                    if disposal == 2:
                        canvas = Image.new("RGBA", im.size, (255, 255, 255, 0))
                    elif disposal != 3:
                        canvas = composed
            if frames:
                return frames
        except Exception:
            pass

        try:
            surf = pygame.image.load(gif_path).convert_alpha()
            return [(surf, 100)]
        except Exception:
            return []

    def _pobierz_aktualna_klatke_logo(self) -> Optional[pygame.Surface]:
        if not self.logo_gif_frames:
            return None
        if len(self.logo_gif_frames) > 1:
            now = pygame.time.get_ticks()
            _, dur = self.logo_gif_frames[self.logo_gif_index]
            if now - self.logo_gif_last_tick >= dur:
                self.logo_gif_index = (self.logo_gif_index + 1) % len(self.logo_gif_frames)
                self.logo_gif_last_tick = now
        return self.logo_gif_frames[self.logo_gif_index][0]

    def _skanuj_poziomy(self) -> List[Dict[str, str]]:
        """Skanuje folder ./poziomy/ obok main.py i wczytuje poprawne poziomy."""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        poziomy_dir = os.path.join(base_dir, "poziomy")
        if not os.path.isdir(poziomy_dir):
            if os.path.isdir("poziomy"):
                poziomy_dir = os.path.abspath("poziomy")
            else:
                return []

        wyniki: List[Dict[str, str]] = []
        for entry in sorted(os.listdir(poziomy_dir), key=str.casefold):
            # Tylko foldery o nazwie złożonej wyłącznie z małych liter a-z (bez spacji, cyfr i polskich znaków)
            if not re.fullmatch(r"[a-z]+", entry):
                continue
            full_path = os.path.join(poziomy_dir, entry)
            if not os.path.isdir(full_path):
                continue

            nazwa_file = os.path.join(full_path, "nazwapoziomu.txt")
            if not os.path.isfile(nazwa_file):
                continue

            try:
                with open(nazwa_file, mode="r", encoding="utf-8-sig") as f:
                    first_line = f.readline().strip()
            except Exception:
                continue

            if not first_line:
                continue

            level_title = first_line[:100]

            opis_file = os.path.join(full_path, "opis.txt")
            opis_text = "Nie dostarczono opisu"
            if os.path.isfile(opis_file):
                try:
                    with open(opis_file, mode="r", encoding="utf-8-sig") as f:
                        raw_opis = f.read().strip()
                    if raw_opis:
                        opis_text = raw_opis[:400]
                except Exception:
                    opis_text = "Nie dostarczono opisu"

            wyniki.append(
                {
                    "folder_name": entry,
                    "path": full_path,
                    "title": level_title,
                    "opis": opis_text,
                }
            )
        return wyniki

    def przejdz_do_wyboru_poziomu(self, komunikat: str = ""):
        self.levels_list = self._skanuj_poziomy()
        self.level_status_message = komunikat
        self.level_scroll_x = 0
        self.max_level_scroll_x = 0
        self.dragging_level_scrollbar = False
        self.screen_state = "level_select"

    def wroc_do_menu_glownego(self):
        self._zamknij_dropdown()
        self.view_dropdown_open = False
        self.active_overlay = None
        self.overlay_scroll_y = 0
        self.selected_item = None
        self.dragged_item = None
        self.current_level_dir = None
        self.current_level_name = ""
        self.level_status_message = ""
        self.screen_state = "menu"

    def uruchom_poziom(self, level_info: Dict[str, str]):
        """Sprawdza wymagane pliki w folderze poziomu i uruchamia układanie planu."""
        level_dir = level_info["path"]
        wymagane_pliki = [
            "nazwapoziomu.txt",
            "nauczyciele.csv",
            "planynauczycieli.csv",
            "sale.csv",
            "sylabusy.csv",
            "wymaganezajeciadlagrupy.csv",
            "zajecia.csv",
        ]

        brakujace = [
            fn for fn in wymagane_pliki
            if not os.path.isfile(os.path.join(level_dir, fn))
        ]
        if brakujace:
            self.przejdz_do_wyboru_poziomu(
                f"Brak wymaganych plików w poziomie '{level_info['title']}': {', '.join(brakujace)}"
            )
            return

        # Sprawdzenie niepustości nazwapoziomu.txt
        try:
            with open(os.path.join(level_dir, "nazwapoziomu.txt"), mode="r", encoding="utf-8-sig") as f:
                first_line = f.readline().strip()
        except Exception:
            first_line = ""
        if not first_line:
            self.przejdz_do_wyboru_poziomu(
                f"Plik nazwapoziomu.txt w folderze '{level_info['folder_name']}' jest pusty."
            )
            return

        # Reset stanu rozgrywki przed załadowaniem wybranego poziomu
        self._zamknij_dropdown()
        self.view_dropdown_open = False
        self.active_overlay = None
        self.overlay_scroll_y = 0
        self.selected_item = None
        self.dragged_item = None
        self.scroll_y = 0
        self.sidebar_scroll_y = 0

        self.draggable_items.clear()
        self.sale.clear()
        self.nauczyciele.clear()
        self.przedmioty_dict.clear()
        self.grupy_dict.clear()
        self.wymagane_po_grupie.clear()
        self.sylabusy_dict.clear()
        self.plany_nauczycieli.clear()
        self.oceny_planow.clear()
        self.ostatni_wynik_oceny = None
        self.ostatnie_wyniki_wszystkich_grup = []
        self.aktywna_grupa = None
        self.view_options = []
        self.zapamietane_widoki = {"Plan grupy": {"scroll_y": 0, "sidebar_scroll_y": 0}}

        self.current_level_dir = level_dir
        self.current_level_name = first_line[:100]
        self.ucieknij_btn_text = "Powróć do menu"

        try:
            self.wczytaj_dane_csv()
        except Exception as exc:
            self.current_level_dir = None
            self.przejdz_do_wyboru_poziomu(
                f"Błąd wczytywania plików CSV dla poziomu '{level_info['title']}': {exc}"
            )
            return

        self.screen_state = "game"
        self._aktualizuj_wymiary_ekranu()

    def otworz_potwierdzenie_powrotu_do_menu(self):
        self.menu_confirm_yes_btn_rect = None
        self.menu_confirm_no_btn_rect = None
        self._otworz_overlay("potwierdz_powrot_menu")

    def draw_confirm_return_to_menu_modal(self):
        """Okienko potwierdzenia powrotu do menu głównego z widoku układania planu."""
        overlay_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay_surface.fill((0, 0, 0, 155))
        self.screen.blit(overlay_surface, (0, 0))

        max_allowed_w = max(280, self.width - 40)
        box_width = min(max_allowed_w, max(380, int(round(560 * self.ui_scale))))

        pad_x = max(18, int(round(24 * self.ui_scale)))
        pad_top = max(18, int(round(24 * self.ui_scale)))
        pad_bottom = max(16, int(round(20 * self.ui_scale)))
        btn_gap = max(12, int(round(18 * self.ui_scale)))
        section_gap = max(18, int(round(24 * self.ui_scale)))

        avail_text_w = max(180, box_width - 2 * pad_x)
        question_text = "Czy chcesz wrócić do menu? Zmiany nie zostaną zapisane"

        font_pt = max(14, int(round(18 * self.ui_scale)))
        q_font = pygame.font.SysFont("Arial", font_pt, bold=True)
        lines = zawin_tekst(question_text, q_font, avail_text_w)
        while len(lines) > 4 and font_pt > 12:
            font_pt -= 1
            q_font = pygame.font.SysFont("Arial", font_pt, bold=True)
            lines = zawin_tekst(question_text, q_font, avail_text_w)

        line_h = q_font.get_height() + max(4, int(round(5 * self.ui_scale)))
        text_block_h = len(lines) * line_h

        btn_h = max(38, int(round(44 * self.ui_scale)))
        box_height = min(
            max(175, self.height - 40),
            pad_top + text_block_h + section_gap + btn_h + pad_bottom,
        )

        box_x = (self.width - box_width) // 2
        box_y = (self.height - box_height) // 2
        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        self.overlay_box_rect = box_rect

        t = self.current_theme
        pygame.draw.rect(self.screen, t["panel_bg"], box_rect, border_radius=12)
        pygame.draw.rect(self.screen, t["border_primary"], box_rect, 2, border_radius=12)

        curr_y = box_y + pad_top
        for line in lines:
            fitted_line = przytnij_tekst_do_szerokosci(line, q_font, avail_text_w)
            surf = q_font.render(fitted_line, True, t["text_primary"])
            self.screen.blit(surf, surf.get_rect(centerx=box_rect.centerx, top=curr_y))
            curr_y += line_h

        total_btns_w = box_width - 2 * pad_x
        single_btn_w = max(100, (total_btns_w - btn_gap) // 2)
        btns_row_w = single_btn_w * 2 + btn_gap
        btns_start_x = box_rect.centerx - btns_row_w // 2
        btn_y = box_rect.bottom - pad_bottom - btn_h

        yes_rect = pygame.Rect(btns_start_x, btn_y, single_btn_w, btn_h)
        no_rect = pygame.Rect(yes_rect.right + btn_gap, btn_y, single_btn_w, btn_h)
        self.menu_confirm_yes_btn_rect = yes_rect
        self.menu_confirm_no_btn_rect = no_rect

        mouse_pos = pygame.mouse.get_pos()
        btn_font_pt = max(13, int(round(15.5 * self.ui_scale)))
        btn_font = pygame.font.SysFont("Arial", btn_font_pt, bold=True)

        yes_bg = t["btn_reset_hover"] if yes_rect.collidepoint(mouse_pos) else t["btn_reset_bg"]
        pygame.draw.rect(self.screen, yes_bg, yes_rect, border_radius=7)
        pygame.draw.rect(self.screen, t["border_primary"], yes_rect, 1, border_radius=7)
        yes_lbl = przytnij_tekst_do_szerokosci("Tak, poproszę", btn_font, max(20, yes_rect.width - 12))
        yes_surf = btn_font.render(yes_lbl, True, t["text_on_accent"])
        self.screen.blit(yes_surf, yes_surf.get_rect(center=yes_rect.center))

        no_bg = t["btn_submit_hover"] if no_rect.collidepoint(mouse_pos) else t["btn_submit_bg"]
        pygame.draw.rect(self.screen, no_bg, no_rect, border_radius=7)
        pygame.draw.rect(self.screen, t["border_primary"], no_rect, 1, border_radius=7)
        no_lbl = przytnij_tekst_do_szerokosci("Nie, dalej robię plan", btn_font, max(20, no_rect.width - 12))
        no_surf = btn_font.render(no_lbl, True, t["text_on_accent"])
        self.screen.blit(no_surf, no_surf.get_rect(center=no_rect.center))


    def _wczytaj_motywy_z_folderu(self):
        """
        Wczytuje wszystkie pliki CSV z folderu ./motywy (pomijając wzor.csv)
        i sprawdza, czy mają dokładnie takie same kolumny jak wzor.csv / KOLUMNY_MOTYWU.
        Domyślny motyw z pamięci jest zawsze pierwszy na liście.
        """
        self.available_themes = [dict(DOMYSLNY_MOTYW)]

        base_dir = os.path.dirname(os.path.abspath(__file__))
        motywy_dir = os.path.join(base_dir, "motywy")
        if not os.path.isdir(motywy_dir):
            if os.path.isdir("motywy"):
                motywy_dir = os.path.abspath("motywy")
            else:
                return

        expected_cols = list(KOLUMNY_MOTYWU)
        wzor_path = os.path.join(motywy_dir, "wzor.csv")
        if not os.path.isfile(wzor_path):
            alt_wzor = os.path.join(base_dir, "wzor.csv")
            if os.path.isfile(alt_wzor):
                wzor_path = alt_wzor
        if os.path.isfile(wzor_path):
            try:
                with open(wzor_path, mode="r", encoding="utf-8-sig", newline="") as wf:
                    w_reader = csv.reader(wf, delimiter=";")
                    w_header = next(w_reader, None)
                    if w_header:
                        cleaned_header = [c.strip() for c in w_header if c is not None]
                        if cleaned_header:
                            expected_cols = cleaned_header
            except Exception:
                expected_cols = list(KOLUMNY_MOTYWU)

        for fname in sorted(os.listdir(motywy_dir), key=str.casefold):
            if not fname.lower().endswith(".csv"):
                continue
            if fname.lower() == "wzor.csv":
                continue
            full_path = os.path.join(motywy_dir, fname)
            if not os.path.isfile(full_path):
                continue

            try:
                with open(full_path, mode="r", encoding="utf-8-sig", newline="") as f:
                    reader = csv.DictReader(f, delimiter=";")
                    fieldnames = [c.strip() for c in (reader.fieldnames or [])]
                    if fieldnames != expected_cols:
                        continue
                    row = next(reader, None)
                    if not row:
                        continue
                    nazwa = (row.get("nazwa_motywu") or "").strip()
                    if not nazwa:
                        continue

                    parsed_theme: Dict[str, Any] = dict(DOMYSLNY_MOTYW)
                    parsed_theme["nazwa_motywu"] = nazwa
                    for key in KOLUMNY_MOTYWU:
                        if key == "nazwa_motywu":
                            continue
                        default_col = DOMYSLNY_MOTYW.get(key, (120, 120, 120))
                        parsed_theme[key] = parsuj_kolor_motywu(row.get(key, ""), default_col)

                    if any(t["nazwa_motywu"].casefold() == nazwa.casefold() for t in self.available_themes):
                        continue
                    self.available_themes.append(parsed_theme)
            except Exception:
                continue

        curr_name = self.current_theme.get("nazwa_motywu", DOMYSLNY_MOTYW["nazwa_motywu"])
        matched = next(
            (t for t in self.available_themes if t["nazwa_motywu"] == curr_name),
            self.available_themes[0],
        )
        self.current_theme = dict(matched)

    def wybierz_motyw(self, theme_dict: Dict[str, Any]):
        self.current_theme = dict(theme_dict)
        self.theme_dropdown_open = False
        kategoria_kolor = {
            "konsultacje": self.current_theme["act_konsultacje"],
            "badania": self.current_theme["act_badania"],
            "organizacja": self.current_theme["act_organizacja"],
            "inne": self.current_theme["act_inne"],
        }
        for aktywnosci in self.plany_nauczycieli.values():
            for akt in aktywnosci:
                akt.kolor = kategoria_kolor.get(akt.kategoria.strip().lower(), self.current_theme["act_inne"])

    def draw_theme_selector_in_menu(self):
        """Rysuje po lewej stronie na górze ekranu menu przycisk wyboru motywu oraz rozwijaną listę."""
        t = self.current_theme
        margin_x = max(18, int(round(24 * self.ui_scale)))
        margin_y = max(16, int(round(20 * self.ui_scale)))
        btn_h = max(36, int(round(42 * self.ui_scale)))

        btn_font = pygame.font.SysFont("Arial", max(14, int(round(16 * self.ui_scale))), bold=True)
        curr_name = str(t.get("nazwa_motywu", "Domyślny"))
        label_full = f"{curr_name} ▼"

        min_w = max(190, int(round(220 * self.ui_scale)))
        max_w = max(min_w, int(round(self.width * 0.34)))
        desired_w = btn_font.size(label_full)[0] + max(28, int(round(34 * self.ui_scale)))
        btn_w = max(min_w, min(max_w, desired_w))

        sel_rect = pygame.Rect(margin_x, margin_y, btn_w, btn_h)
        self.theme_selector_rect = sel_rect

        mouse_pos = pygame.mouse.get_pos()
        is_hover = sel_rect.collidepoint(mouse_pos)
        bg_col = t["view_selector_hover"] if is_hover else t["view_selector_bg"]
        border_col = t["view_selector_border"]
        txt_col = t["text_primary"]

        pygame.draw.rect(self.screen, bg_col, sel_rect, border_radius=6)
        pygame.draw.rect(self.screen, border_col, sel_rect, 2, border_radius=6)

        fitted_lbl = przytnij_tekst_do_szerokosci(label_full, btn_font, max(40, sel_rect.width - 16))
        lbl_surf = btn_font.render(fitted_lbl, True, txt_col)
        self.screen.blit(lbl_surf, lbl_surf.get_rect(center=sel_rect.center))

        if not self.theme_dropdown_open:
            self.theme_dropdown_menu_rect = None
            self.theme_dropdown_rects = []
            return

        total_opts = len(self.available_themes)
        if total_opts == 0:
            return

        visible_count = min(total_opts, self.theme_dropdown_max_visible)
        max_offset = max(0, total_opts - visible_count)
        self.theme_dropdown_scroll_offset = max(0, min(self.theme_dropdown_scroll_offset, max_offset))

        row_h = max(30, int(round(32 * self.ui_scale)))
        has_scrollbar = total_opts > visible_count
        menu_w = max(sel_rect.width, int(round(240 * self.ui_scale)))
        menu_h = visible_count * row_h
        menu_x = sel_rect.x
        menu_y = sel_rect.bottom + 4

        menu_rect = pygame.Rect(menu_x, menu_y, menu_w, menu_h)
        self.theme_dropdown_menu_rect = menu_rect

        pygame.draw.rect(self.screen, t["dropdown_bg"], menu_rect, border_radius=6)
        pygame.draw.rect(self.screen, t["border_primary"], menu_rect, 2, border_radius=6)

        self.theme_dropdown_rects = []
        content_w = menu_w - (12 if has_scrollbar else 0)
        visible_slice = self.available_themes[
            self.theme_dropdown_scroll_offset : self.theme_dropdown_scroll_offset + visible_count
        ]

        opt_font = pygame.font.SysFont("Arial", max(13, int(round(15 * self.ui_scale))), bold=True)
        for idx, theme_opt in enumerate(visible_slice):
            opt_rect = pygame.Rect(menu_x, menu_y + idx * row_h, content_w, row_h)
            self.theme_dropdown_rects.append((opt_rect, theme_opt))

            is_current = theme_opt.get("nazwa_motywu") == curr_name
            if opt_rect.collidepoint(mouse_pos):
                pygame.draw.rect(self.screen, t["dropdown_hover"], opt_rect)
            elif is_current:
                pygame.draw.rect(self.screen, t["dropdown_selected"], opt_rect)

            if idx > 0:
                pygame.draw.line(
                    self.screen,
                    t["grid_line_sub"],
                    (menu_x + 6, opt_rect.top),
                    (menu_x + content_w - 6, opt_rect.top),
                    1,
                )

            prefix = "✓ " if is_current else "  "
            opt_lbl = przytnij_tekst_do_szerokosci(
                f"{prefix}{theme_opt.get('nazwa_motywu', '')}",
                opt_font,
                max(24, content_w - 14),
            )
            opt_surf = opt_font.render(opt_lbl, True, t["text_primary"])
            self.screen.blit(opt_surf, opt_surf.get_rect(midleft=(opt_rect.x + 10, opt_rect.centery)))

        if has_scrollbar:
            sb_x = menu_x + menu_w - 10
            sb_y = menu_y + 4
            sb_h = menu_h - 8
            pygame.draw.rect(self.screen, t["scrollbar_bg"], (sb_x, sb_y, 6, sb_h), border_radius=3)
            handle_h = max(16, int(sb_h * (visible_count / total_opts)))
            handle_y = sb_y + int((self.theme_dropdown_scroll_offset / max_offset) * (sb_h - handle_h))
            pygame.draw.rect(self.screen, t["scrollbar_thumb"], (sb_x, handle_y, 6, handle_h), border_radius=3)

    def draw_main_menu(self):
        """Rysuje Menu Główne z animowanym GIF-em, wyborem motywu, dwoma przyciskami i stopką."""
        t = self.current_theme
        self.screen.fill(t["bg_menu"])

        cx = self.width // 2
        if not self.logo_gif_frames:
            self.logo_gif_frames = self._wczytaj_animowany_gif_tytulu()
            self.logo_gif_index = 0
            self.logo_gif_last_tick = pygame.time.get_ticks()
        logo_surf = self._pobierz_aktualna_klatke_logo()
        title_bottom_y = int(round(self.height * 0.22))

        if logo_surf is not None:
            lw, lh = logo_surf.get_size()
            max_logo_w = int(round(self.width * 0.72))
            max_logo_h = int(round(self.height * 0.24))
            desired_w = int(round(lw * min(1.35, self.ui_scale)))
            scale_ratio = min(
                max_logo_w / max(1, lw),
                max_logo_h / max(1, lh),
                desired_w / max(1, lw),
            )
            target_w = max(80, int(round(lw * scale_ratio)))
            target_h = max(32, int(round(lh * scale_ratio)))
            scaled_logo = pygame.transform.smoothscale(logo_surf, (target_w, target_h))
            logo_y = max(24, int(round(self.height * 0.07)))
            logo_rect = scaled_logo.get_rect(centerx=cx, top=logo_y)
            self.screen.blit(scaled_logo, logo_rect)
            title_bottom_y = logo_rect.bottom + max(8, int(round(12 * self.ui_scale)))
        else:
            fallback_font = pygame.font.SysFont("Arial", max(36, int(round(48 * self.ui_scale))), bold=True)
            t_surf = fallback_font.render("M. I. R. Planner", True, t["text_primary"])
            t_rect = t_surf.get_rect(centerx=cx, top=max(40, int(round(self.height * 0.10))))
            self.screen.blit(t_surf, t_rect)
            title_bottom_y = t_rect.bottom + max(10, int(round(14 * self.ui_scale)))

        sub_font = pygame.font.SysFont("Arial", max(20, int(round(26 * self.ui_scale))), bold=True)
        goty_font = pygame.font.SysFont("Arial", max(20, int(round(26 * self.ui_scale))), bold=True)

        sub_surf = sub_font.render("The game", True, t["menu_subtitle"])
        sub_rect = sub_surf.get_rect(centerx=cx, top=title_bottom_y)
        self.screen.blit(sub_surf, sub_rect)

        goty_surf = goty_font.render("GOTY EDITION", True, t["menu_subtitle"])
        goty_rect = goty_surf.get_rect(centerx=cx, top=sub_rect.bottom + max(4, int(round(6 * self.ui_scale))))
        self.screen.blit(goty_surf, goty_rect)

        # Dwa główne przyciski o identycznych wymiarach
        btn_w = max(260, min(int(round(self.width * 0.36)), int(round(390 * self.ui_scale))))
        btn_h = max(54, int(round(68 * self.ui_scale)))
        btn_gap = max(24, int(round(36 * self.ui_scale)))

        first_btn_y = max(goty_rect.bottom + max(30, int(round(44 * self.ui_scale))), int(round(self.height * 0.45)))
        second_btn_y = first_btn_y + btn_h + btn_gap

        start_rect = pygame.Rect(cx - btn_w // 2, first_btn_y, btn_w, btn_h)
        exit_rect = pygame.Rect(cx - btn_w // 2, second_btn_y, btn_w, btn_h)
        self.menu_start_btn_rect = start_rect
        self.menu_exit_btn_rect = exit_rect

        mouse_pos = pygame.mouse.get_pos()
        btn_base = t["menu_btn_bg"]
        btn_hover = t["menu_btn_hover"]
        btn_border = t["menu_btn_border"]

        btn_font = pygame.font.SysFont("Arial", max(18, int(round(23 * self.ui_scale))), bold=True)

        is_start_hover = (not self.theme_dropdown_open) and start_rect.collidepoint(mouse_pos)
        pygame.draw.rect(self.screen, btn_hover if is_start_hover else btn_base, start_rect)
        pygame.draw.rect(self.screen, btn_border, start_rect, 2)
        s_txt = btn_font.render("Zacznij układać plan", True, t["text_on_accent"])
        self.screen.blit(s_txt, s_txt.get_rect(center=start_rect.center))

        is_exit_hover = (not self.theme_dropdown_open) and exit_rect.collidepoint(mouse_pos)
        pygame.draw.rect(self.screen, btn_hover if is_exit_hover else btn_base, exit_rect)
        pygame.draw.rect(self.screen, btn_border, exit_rect, 2)
        e_txt = btn_font.render("Idź na piwo", True, t["text_on_accent"])
        self.screen.blit(e_txt, e_txt.get_rect(center=exit_rect.center))

        # Stopka na dole ekranu
        footer_font = pygame.font.SysFont("Arial", max(13, int(round(16 * self.ui_scale))), bold=True)
        footer_lines = [
            "Inżynieria Oprogramowania WMiI, UWM w Olsztynie. Twórcy: Wojciech",
            "Buzanowski, Mikołaj Brzozowski, Kamila Ignatowska, Grzegorz Cichecki",
            "M.I.R Planner © 2026",
        ]
        line_h = footer_font.get_height() + max(3, int(round(4 * self.ui_scale)))
        footer_start_y = self.height - max(18, int(round(24 * self.ui_scale))) - len(footer_lines) * line_h
        for idx, line in enumerate(footer_lines):
            f_surf = footer_font.render(line, True, t["menu_footer_text"])
            self.screen.blit(f_surf, f_surf.get_rect(centerx=cx, top=footer_start_y + idx * line_h))

        # Przycisk wyboru motywu kolorystycznego po lewej stronie na górze (rysowany na wierzchu)
        self.draw_theme_selector_in_menu()

    def _get_level_scrollbar_rect(self, bar_x: int, bar_y: int, bar_w: int, bar_h: int) -> Optional[pygame.Rect]:
        if self.max_level_scroll_x <= 0:
            return None
        handle_w = max(48, int(bar_w * (bar_w / (bar_w + self.max_level_scroll_x))))
        handle_x = bar_x + int((self.level_scroll_x / self.max_level_scroll_x) * (bar_w - handle_w))
        return pygame.Rect(handle_x, bar_y, handle_w, bar_h)

    @staticmethod
    def _dopasuj_opis_do_karty(
        opis: str,
        max_w: int,
        max_h: int,
        start_pt: int,
        min_pt: int = 9,
    ) -> Tuple[pygame.font.Font, List[str]]:
        """Dobiera rozmiar czcionki opisu tak, aby cały tekst zmieścił się w szerokości i wysokości karty."""
        for pt in range(start_pt, min_pt - 1, -1):
            font = pygame.font.SysFont("Arial", pt, bold=False)
            raw_paragraphs = opis.splitlines() or [opis]
            lines: List[str] = []
            for para in raw_paragraphs:
                if not para.strip():
                    lines.append("")
                else:
                    lines.extend(zawin_tekst(para.strip(), font, max_w))
            line_h = font.get_height() + max(2, int(round(pt * 0.22)))
            total_h = len(lines) * line_h
            if total_h <= max_h:
                return font, lines

        font = pygame.font.SysFont("Arial", min_pt, bold=False)
        raw_paragraphs = opis.splitlines() or [opis]
        lines = []
        for para in raw_paragraphs:
            if not para.strip():
                lines.append("")
            else:
                lines.extend(zawin_tekst(para.strip(), font, max_w))
        return font, lines

    def draw_level_select(self):
        """Rysuje ekran wyboru poziomu z poziomym wierszem kart (wyższych niż szerszych) i scrollbarem."""
        t = self.current_theme
        self.screen.fill(t["bg_level_select"])

        margin_outer = max(24, int(round(32 * self.ui_scale)))
        panel_rect = pygame.Rect(
            margin_outer,
            margin_outer,
            self.width - 2 * margin_outer,
            self.height - 2 * margin_outer,
        )
        pygame.draw.rect(self.screen, t["panel_bg"], panel_rect, border_radius=14)

        cx = self.width // 2
        header_font = pygame.font.SysFont("Arial", max(26, int(round(32 * self.ui_scale))), bold=True)
        sub_font = pygame.font.SysFont("Arial", max(13, int(round(15 * self.ui_scale))), bold=False)

        h_surf = header_font.render("Wybór poziomu", True, t["level_card_title"])
        h_rect = h_surf.get_rect(centerx=cx, top=panel_rect.top + max(18, int(round(24 * self.ui_scale))))
        self.screen.blit(h_surf, h_rect)

        sub_txt = "kółko myszy lub pasek na dole przewija w poziomie"
        s_surf = sub_font.render(sub_txt, True, t["text_muted"])
        s_rect = s_surf.get_rect(centerx=cx, top=h_rect.bottom + max(4, int(round(6 * self.ui_scale))))
        self.screen.blit(s_surf, s_rect)

        # Komunikat błędu (np. gdy brakowało wymaganych plików)
        msg_bottom = s_rect.bottom
        if self.level_status_message:
            err_font = pygame.font.SysFont("Arial", max(13, int(round(15 * self.ui_scale))), bold=True)
            err_fitted = przytnij_tekst_do_szerokosci(self.level_status_message, err_font, panel_rect.width - 60)
            err_surf = err_font.render(err_fitted, True, t["btn_reset_bg"])
            err_rect = err_surf.get_rect(centerx=cx, top=s_rect.bottom + max(6, int(round(8 * self.ui_scale))))
            self.screen.blit(err_surf, err_rect)
            msg_bottom = err_rect.bottom

        # Przycisk powrotu do menu głównego na dole
        back_w = max(210, int(round(240 * self.ui_scale)))
        back_h = max(40, int(round(46 * self.ui_scale)))
        back_rect = pygame.Rect(
            cx - back_w // 2,
            panel_rect.bottom - back_h - max(18, int(round(22 * self.ui_scale))),
            back_w,
            back_h,
        )
        self.level_back_btn_rect = back_rect

        mouse_pos = pygame.mouse.get_pos()
        back_bg = t["level_back_btn_hover"] if back_rect.collidepoint(mouse_pos) else t["level_back_btn_bg"]
        pygame.draw.rect(self.screen, back_bg, back_rect, border_radius=8)
        pygame.draw.rect(self.screen, t["level_back_btn_border"], back_rect, 1, border_radius=8)
        back_font = pygame.font.SysFont("Arial", max(14, int(round(16 * self.ui_scale))), bold=True)
        b_surf = back_font.render("← Wróć do menu", True, t["text_on_accent"])
        self.screen.blit(b_surf, b_surf.get_rect(center=back_rect.center))

        # Obszar poziomego wiersza kart poziomów
        sb_h = max(12, int(round(14 * self.ui_scale)))
        sb_gap = max(10, int(round(14 * self.ui_scale)))
        cards_top = msg_bottom + max(14, int(round(18 * self.ui_scale)))
        cards_bottom = back_rect.top - sb_h - sb_gap - max(8, int(round(12 * self.ui_scale)))
        card_h = max(240, cards_bottom - cards_top)
        # Prostokąt wyższy niż szerszy (proporcja szerokości do wysokości ok. 0.54)
        card_w = max(195, min(int(round(card_h * 0.56)), int(round(290 * self.ui_scale))))
        card_gap = max(18, int(round(24 * self.ui_scale)))

        viewport_pad = max(24, int(round(32 * self.ui_scale)))
        viewport_rect = pygame.Rect(
            panel_rect.left + viewport_pad,
            cards_top,
            panel_rect.width - 2 * viewport_pad,
            card_h,
        )

        self.level_card_buttons = []

        if not self.levels_list:
            self.max_level_scroll_x = 0
            self.level_scroll_x = 0
            empty_font = pygame.font.SysFont("Arial", max(16, int(round(19 * self.ui_scale))), bold=True)
            e_surf = empty_font.render(
                "Brak poprawnych poziomów w folderze ./poziomy/ - wymagany folder a-z i plik nazwapoziomu.txt",
                True,
                t["text_muted"],
            )
            self.screen.blit(e_surf, e_surf.get_rect(center=viewport_rect.center))
            pygame.draw.rect(self.screen, t["panel_border"], panel_rect, 2, border_radius=14)
            return

        total_row_w = len(self.levels_list) * card_w + max(0, len(self.levels_list) - 1) * card_gap
        self.max_level_scroll_x = max(0, total_row_w - viewport_rect.width)
        self.level_scroll_x = max(0, min(self.level_scroll_x, self.max_level_scroll_x))

        if total_row_w <= viewport_rect.width:
            start_x = viewport_rect.centerx - total_row_w // 2
        else:
            start_x = viewport_rect.left - self.level_scroll_x

        self.screen.set_clip(viewport_rect)

        btn_base = t["menu_btn_bg"]
        btn_hover = t["menu_btn_hover"]
        btn_border = t["menu_btn_border"]

        card_title_font = pygame.font.SysFont("Arial", max(14, int(round(17 * self.ui_scale))), bold=True)
        select_btn_font = pygame.font.SysFont("Arial", max(13, int(round(15 * self.ui_scale))), bold=True)

        for idx, lvl in enumerate(self.levels_list):
            cx_card = start_x + idx * (card_w + card_gap)
            card_rect = pygame.Rect(cx_card, cards_top, card_w, card_h)

            if card_rect.right < viewport_rect.left or card_rect.left > viewport_rect.right:
                continue

            # Najpierw wypełnienie tła karty; ramka rysowana jest na wierzchu po treści karty
            pygame.draw.rect(self.screen, t["level_card_bg"], card_rect, border_radius=12)

            inner_pad_x = max(14, int(round(16 * self.ui_scale)))
            avail_inner_w = max(40, card_w - 2 * inner_pad_x)
            card_inner_clip = card_rect.inflate(-6, -6).clip(viewport_rect)
            self.screen.set_clip(card_inner_clip)

            # Nagłówek (nazwa poziomu — zawijana max do 2 linii, aby zawsze mieściła się w karcie)
            title_lines = zawin_tekst(lvl["title"], card_title_font, avail_inner_w)
            if len(title_lines) > 2:
                title_lines = [
                    title_lines[0],
                    przytnij_tekst_do_szerokosci(" ".join(title_lines[1:]), card_title_font, avail_inner_w),
                ]
            t_line_h = card_title_font.get_height() + 2
            t_curr_y = card_rect.top + max(12, int(round(14 * self.ui_scale)))
            for t_ln in title_lines:
                t_surf = card_title_font.render(t_ln, True, t["level_card_title"])
                self.screen.blit(t_surf, t_surf.get_rect(centerx=card_rect.centerx, top=t_curr_y))
                t_curr_y += t_line_h

            sep_y = t_curr_y + max(6, int(round(8 * self.ui_scale)))
            pygame.draw.line(
                self.screen,
                t["level_card_sep"],
                (card_rect.left + inner_pad_x, sep_y),
                (card_rect.right - inner_pad_x, sep_y),
                1,
            )

            # Przycisk "Wybierz poziom" na dole karty
            sel_btn_h = max(36, int(round(42 * self.ui_scale)))
            sel_btn_w = max(60, card_w - 2 * inner_pad_x)
            sel_btn_rect = pygame.Rect(
                card_rect.centerx - sel_btn_w // 2,
                card_rect.bottom - sel_btn_h - max(12, int(round(14 * self.ui_scale))),
                sel_btn_w,
                sel_btn_h,
            )

            # Opis poziomu dopasowany rozmiarem czcionki tak, aby cały zmieścił się w karcie
            desc_top = sep_y + max(8, int(round(10 * self.ui_scale)))
            desc_bottom = sel_btn_rect.top - max(10, int(round(12 * self.ui_scale)))
            avail_desc_h = max(24, desc_bottom - desc_top)

            desc_font, desc_lines = self._dopasuj_opis_do_karty(
                lvl["opis"],
                max_w=avail_inner_w,
                max_h=avail_desc_h,
                start_pt=max(12, int(round(14 * self.ui_scale))),
                min_pt=8,
            )
            d_line_h = desc_font.get_height() + max(2, int(round(desc_font.get_height() * 0.22)))
            desc_clip = pygame.Rect(card_rect.left + inner_pad_x, desc_top, avail_inner_w, avail_desc_h).clip(card_inner_clip)
            self.screen.set_clip(desc_clip)
            d_curr_y = desc_top
            for d_ln in desc_lines:
                if d_curr_y + desc_font.get_height() > desc_clip.bottom + 2:
                    break
                if d_ln:
                    d_surf = desc_font.render(d_ln, True, t["level_card_desc"])
                    self.screen.blit(d_surf, d_surf.get_rect(centerx=card_rect.centerx, top=d_curr_y))
                d_curr_y += d_line_h
            self.screen.set_clip(card_inner_clip)

            # Rysowanie przycisku "Wybierz poziom"
            is_btn_hover = sel_btn_rect.collidepoint(mouse_pos) and viewport_rect.collidepoint(mouse_pos)
            pygame.draw.rect(self.screen, btn_hover if is_btn_hover else btn_base, sel_btn_rect, border_radius=8)
            pygame.draw.rect(self.screen, btn_border, sel_btn_rect, 1, border_radius=8)
            sb_lbl = przytnij_tekst_do_szerokosci("Wybierz poziom", select_btn_font, sel_btn_w - 10)
            sb_surf = select_btn_font.render(sb_lbl, True, t["text_on_accent"])
            self.screen.blit(sb_surf, sb_surf.get_rect(center=sel_btn_rect.center))

            # Ramka karty rysowana po treści, aby wyraźnie zamykała kartę i przykrywała brzeg pod treścią
            self.screen.set_clip(viewport_rect)
            pygame.draw.rect(self.screen, t["level_card_border"], card_rect, 3, border_radius=12)

            # Przycięcie klikalnego obszaru przycisku do widocznego viewportu
            clipped_btn = sel_btn_rect.clip(viewport_rect)
            if clipped_btn.width > 0 and clipped_btn.height > 0:
                self.level_card_buttons.append((clipped_btn, lvl))

        self.screen.set_clip(None)

        # Poziomy scrollbar pod wierszem kart (przesuwany LPM oraz kółkiem myszy)
        if self.max_level_scroll_x > 0:
            sb_x = viewport_rect.left
            sb_y = viewport_rect.bottom + max(8, int(round(10 * self.ui_scale)))
            sb_w = viewport_rect.width
            pygame.draw.rect(self.screen, t["scrollbar_bg"], (sb_x, sb_y, sb_w, sb_h), border_radius=sb_h // 2)
            handle = self._get_level_scrollbar_rect(sb_x, sb_y, sb_w, sb_h)
            if handle:
                col = t["scrollbar_active"] if self.dragging_level_scrollbar else t["scrollbar_thumb"]
                pygame.draw.rect(self.screen, col, handle, border_radius=sb_h // 2)

        # Ramka panelu rysowana na wierzchu całej zawartości
        pygame.draw.rect(self.screen, t["panel_border"], panel_rect, 2, border_radius=14)

    def handle_menu_and_level_events(self, event: pygame.event.Event) -> bool:
        """Obsługuje zdarzenia dla ekranu menu głównego i wyboru poziomu. Zwraca True, jeśli zdarzenie obsłużono."""
        if self.screen_state == "menu":
            if event.type == pygame.MOUSEWHEEL:
                if self.theme_dropdown_open and len(self.available_themes) > self.theme_dropdown_max_visible:
                    max_offset = max(0, len(self.available_themes) - self.theme_dropdown_max_visible)
                    self.theme_dropdown_scroll_offset -= event.y
                    self.theme_dropdown_scroll_offset = max(0, min(self.theme_dropdown_scroll_offset, max_offset))
                return True

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.theme_dropdown_open:
                    self.theme_dropdown_open = False
                return True

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()

                if self.theme_dropdown_open:
                    clicked_theme = False
                    for opt_rect, theme_opt in self.theme_dropdown_rects:
                        if opt_rect.collidepoint(mouse_pos):
                            self.wybierz_motyw(theme_opt)
                            clicked_theme = True
                            break
                    if not clicked_theme and self.theme_dropdown_menu_rect and self.theme_dropdown_menu_rect.collidepoint(mouse_pos):
                        return True
                    self.theme_dropdown_open = False
                    if clicked_theme or self.theme_selector_rect.collidepoint(mouse_pos):
                        return True

                if self.theme_selector_rect.collidepoint(mouse_pos):
                    self._wczytaj_motywy_z_folderu()
                    self.theme_dropdown_open = not self.theme_dropdown_open
                    return True

                if self.menu_start_btn_rect and self.menu_start_btn_rect.collidepoint(mouse_pos):
                    self.theme_dropdown_open = False
                    self.przejdz_do_wyboru_poziomu()
                    return True
                if self.menu_exit_btn_rect and self.menu_exit_btn_rect.collidepoint(mouse_pos):
                    pygame.quit()
                    sys.exit()
            return True

        if self.screen_state == "level_select":
            margin_outer = max(24, int(round(32 * self.ui_scale)))
            viewport_pad = max(24, int(round(32 * self.ui_scale)))
            sb_x = margin_outer + viewport_pad
            sb_w = self.width - 2 * sb_x
            back_h = max(40, int(round(46 * self.ui_scale)))
            back_top = self.height - margin_outer - back_h - max(18, int(round(22 * self.ui_scale)))
            sb_h = max(12, int(round(14 * self.ui_scale)))
            sb_y = back_top - sb_h - max(10, int(round(14 * self.ui_scale))) + max(8, int(round(10 * self.ui_scale))) - max(8, int(round(12 * self.ui_scale)))

            if event.type == pygame.MOUSEWHEEL:
                if self.max_level_scroll_x > 0:
                    delta = event.y if event.y != 0 else -event.x
                    self.level_scroll_x -= delta * max(60, int(round(80 * self.ui_scale)))
                    self.level_scroll_x = max(0, min(self.level_scroll_x, self.max_level_scroll_x))
                return True

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = pygame.mouse.get_pos()
                if self.level_back_btn_rect and self.level_back_btn_rect.collidepoint(mouse_pos):
                    self.wroc_do_menu_glownego()
                    return True

                if self.max_level_scroll_x > 0:
                    handle = self._get_level_scrollbar_rect(sb_x, sb_y, sb_w, sb_h)
                    if handle and handle.inflate(6, 8).collidepoint(mouse_pos):
                        self.dragging_level_scrollbar = True
                        self.scroll_drag_offset = mouse_pos[0] - handle.x
                        return True
                    track_rect = pygame.Rect(sb_x, sb_y - 4, sb_w, sb_h + 8)
                    if track_rect.collidepoint(mouse_pos) and handle:
                        max_handle_x = max(1, sb_w - handle.width)
                        new_x = max(0, min(max_handle_x, mouse_pos[0] - sb_x - handle.width // 2))
                        self.level_scroll_x = int((new_x / max_handle_x) * self.max_level_scroll_x)
                        self.dragging_level_scrollbar = True
                        self.scroll_drag_offset = handle.width // 2
                        return True

                for btn_rect, lvl_info in self.level_card_buttons:
                    if btn_rect.collidepoint(mouse_pos):
                        self.uruchom_poziom(lvl_info)
                        return True
                return True

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_level_scrollbar = False
                return True

            if event.type == pygame.MOUSEMOTION:
                if self.dragging_level_scrollbar and self.max_level_scroll_x > 0:
                    handle = self._get_level_scrollbar_rect(sb_x, sb_y, sb_w, sb_h)
                    if handle:
                        mouse_x = pygame.mouse.get_pos()[0]
                        new_x = mouse_x - self.scroll_drag_offset - sb_x
                        max_handle_x = max(1, sb_w - handle.width)
                        ratio = max(0.0, min(1.0, new_x / max_handle_x))
                        self.level_scroll_x = int(ratio * self.max_level_scroll_x)
                return True

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.wroc_do_menu_glownego()
                return True

            return True

        return False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.VIDEORESIZE:
                self._aktualizuj_wymiary_ekranu()
                continue

            if self.screen_state != "game":
                self.handle_menu_and_level_events(event)
                continue

            elif event.type == pygame.MOUSEWHEEL:
                if self.active_overlay in ("potwierdz_ocene", "potwierdz_powrot_menu"):
                    continue
                if self.active_overlay is not None:
                    self.overlay_scroll_y -= event.y * 35
                    self.overlay_scroll_y = max(0, min(self.overlay_scroll_y, self.max_overlay_scroll_y))
                elif (
                    self.view_dropdown_open
                    and len(self.view_options) > self.view_dropdown_max_visible
                ):
                    max_offset = max(0, len(self.view_options) - self.view_dropdown_max_visible)
                    self.view_dropdown_scroll_offset -= event.y
                    self.view_dropdown_scroll_offset = max(0, min(self.view_dropdown_scroll_offset, max_offset))
                elif (
                    self.open_dropdown_item is not None
                    and len(self.dropdown_options) > self.dropdown_max_visible
                ):
                    max_offset = max(0, len(self.dropdown_options) - self.dropdown_max_visible)
                    self.dropdown_scroll_offset -= event.y
                    self.dropdown_scroll_offset = max(0, min(self.dropdown_scroll_offset, max_offset))
                else:
                    mouse_x, _ = pygame.mouse.get_pos()
                    if mouse_x < self.sidebar_width:
                        self.sidebar_scroll_y -= event.y * 40
                        self.sidebar_scroll_y = max(0, min(self.sidebar_scroll_y, self.max_sidebar_scroll_y))
                    else:
                        self._zamknij_dropdown()
                        self.scroll_y -= event.y * 45
                        self.scroll_y = max(0, min(self.scroll_y, self.max_scroll_y))

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()

                    if self.active_overlay == "potwierdz_powrot_menu":
                        if self.menu_confirm_yes_btn_rect and self.menu_confirm_yes_btn_rect.collidepoint(mouse_pos):
                            self.menu_confirm_yes_btn_rect = None
                            self.menu_confirm_no_btn_rect = None
                            self.overlay_box_rect = None
                            self.active_overlay = None
                            self.wroc_do_menu_glownego()
                            continue
                        clicked_no = self.menu_confirm_no_btn_rect and self.menu_confirm_no_btn_rect.collidepoint(mouse_pos)
                        clicked_outside = self.overlay_box_rect and not self.overlay_box_rect.collidepoint(mouse_pos)
                        if clicked_no or clicked_outside:
                            self.active_overlay = None
                            self.overlay_scroll_y = 0
                            self.menu_confirm_yes_btn_rect = None
                            self.menu_confirm_no_btn_rect = None
                            self.overlay_box_rect = None
                        continue

                    if self.active_overlay == "potwierdz_ocene":
                        if self.confirm_yes_btn_rect and self.confirm_yes_btn_rect.collidepoint(mouse_pos):
                            self.confirm_yes_btn_rect = None
                            self.confirm_no_btn_rect = None
                            self.overlay_box_rect = None
                            self.przeslij_plan_do_oceny()
                            continue
                        clicked_no = self.confirm_no_btn_rect and self.confirm_no_btn_rect.collidepoint(mouse_pos)
                        clicked_outside = self.overlay_box_rect and not self.overlay_box_rect.collidepoint(mouse_pos)
                        if clicked_no or clicked_outside:
                            self.active_overlay = None
                            self.overlay_scroll_y = 0
                            self.confirm_yes_btn_rect = None
                            self.confirm_no_btn_rect = None
                            self.overlay_box_rect = None
                        continue

                    if self.active_overlay is not None:
                        overlay_handle = self.get_overlay_scrollbar_rect()
                        if overlay_handle and overlay_handle.inflate(8, 4).collidepoint(mouse_pos):
                            self.dragging_overlay_scrollbar = True
                            self.scroll_drag_offset = mouse_pos[1] - overlay_handle.y
                            continue
                        clicked_close = self.overlay_close_btn_rect and self.overlay_close_btn_rect.collidepoint(mouse_pos)
                        clicked_outside = self.overlay_box_rect and not self.overlay_box_rect.collidepoint(mouse_pos)
                        if clicked_close or clicked_outside:
                            self.active_overlay = None
                            self.overlay_scroll_y = 0
                            self.overlay_close_btn_rect = None
                            self.overlay_box_rect = None
                            self.dragging_overlay_scrollbar = False
                        continue

                    if self.open_dropdown_item is not None:
                        clicked_option = False
                        for opt_rect, opt_val in self.dropdown_rects:
                            if opt_rect.collidepoint(mouse_pos):
                                if self.open_dropdown_kind == "teacher":
                                    self.open_dropdown_item.zajecie.nauczyciel = opt_val
                                elif self.open_dropdown_kind == "room":
                                    self.open_dropdown_item.zajecie.sala = opt_val
                                clicked_option = True
                                break
                        if not clicked_option and self.dropdown_menu_rect and self.dropdown_menu_rect.collidepoint(mouse_pos):
                            continue
                        self._zamknij_dropdown()
                        continue

                    if self.view_dropdown_open:
                        clicked_v = False
                        for opt_rect, opt_val in self.view_dropdown_rects:
                            if opt_rect.collidepoint(mouse_pos):
                                self.przelacz_widok(opt_val)
                                self.view_dropdown_open = False
                                clicked_v = True
                                break
                        if not clicked_v and self.view_dropdown_menu_rect and self.view_dropdown_menu_rect.collidepoint(mouse_pos):
                            continue
                        self.view_dropdown_open = False
                        if not self.view_selector_rect.collidepoint(mouse_pos):
                            continue

                    if self.view_selector_rect.collidepoint(mouse_pos):
                        self._zamknij_dropdown()
                        self.view_dropdown_open = not self.view_dropdown_open
                        continue

                    if self._pobierz_aktywna_grupe_widoku() is not None and self.btn_przeslij_do_oceny_rect.collidepoint(mouse_pos):
                        self.otworz_potwierdzenie_oceny()
                        continue

                    if self.reset_btn_rect.collidepoint(mouse_pos):
                        self.reset_plan()
                        continue
                    if self.btn_ucieknij_rect.collidepoint(mouse_pos):
                        self.otworz_potwierdzenie_powrotu_do_menu()
                        continue
                    if self.btn_sale_rect.collidepoint(mouse_pos):
                        self._otworz_overlay("sale")
                        continue
                    if self.btn_nauczyciele_rect.collidepoint(mouse_pos):
                        self._otworz_overlay("nauczyciele")
                        continue
                    if self.btn_przedmioty_rect.collidepoint(mouse_pos):
                        self._otworz_overlay("przedmioty")
                        continue
                    if self.btn_sylabusy_rect.collidepoint(mouse_pos):
                        self._otworz_overlay("sylabusy")
                        continue
                    if self.btn_instrukcja_rect.collidepoint(mouse_pos):
                        self._otworz_overlay("instrukcja")
                        continue

                    grid_handle = self.get_grid_scrollbar_rect()
                    if grid_handle and grid_handle.collidepoint(mouse_pos):
                        self.dragging_grid_scrollbar = True
                        self.scroll_drag_offset = mouse_pos[1] - grid_handle.y
                        continue

                    side_handle = self.get_sidebar_scrollbar_rect()
                    if side_handle and side_handle.collidepoint(mouse_pos):
                        self.dragging_sidebar_scrollbar = True
                        self.scroll_drag_offset = mouse_pos[1] - side_handle.y
                        continue

                    if mouse_pos[0] < self.sidebar_width:
                        active_group_name = self._pobierz_aktywna_grupe_widoku()
                        for item in reversed(self.draggable_items):
                            if item.is_placed or not self._czy_kafelek_widoczny_w_panelu(item, active_group_name):
                                continue
                            test_rect = item.rect.copy()
                            test_rect.y -= self.sidebar_scroll_y

                            if test_rect.collidepoint(mouse_pos):
                                self.selected_item = None
                                self.dragged_item = item
                                item.dragging = False
                                self.mouse_down_pos = mouse_pos
                                item.offset_x = test_rect.x - mouse_pos[0]
                                item.offset_y = test_rect.y - mouse_pos[1]
                                break

                    elif (
                        self.grid_start_x <= mouse_pos[0] < self.grid_start_x + self.grid_total_width
                        and self.grid_start_y <= mouse_pos[1] < self.grid_start_y + self.grid_visible_height
                    ):
                        for item in reversed(self.draggable_items):
                            if not self._czy_kafelek_widoczny_na_siatce(item):
                                continue
                            rect = item.get_grid_rect(
                                self.scroll_y,
                                self.grid_start_x,
                                self.grid_start_y,
                                self.day_col_width,
                                self.slot_height,
                            )
                            if rect.collidepoint(mouse_pos):
                                draw_rect = rect.inflate(-4, -3)
                                teacher_btn, room_btn = item.get_selectors_rects(draw_rect, scale=self.ui_scale)
                                if teacher_btn.collidepoint(mouse_pos):
                                    self._otworz_dropdown(item, "teacher")
                                    break
                                if room_btn.collidepoint(mouse_pos):
                                    self._otworz_dropdown(item, "room")
                                    break

                                self.selected_item = None
                                self.dragged_item = item
                                item.dragging = False
                                self.mouse_down_pos = mouse_pos
                                item.rect.width = rect.width
                                item.rect.height = rect.height
                                item.rect.x = rect.x
                                item.rect.y = rect.y
                                item.offset_x = item.rect.x - mouse_pos[0]
                                item.offset_y = item.rect.y - mouse_pos[1]
                                break

                elif event.button == 3:
                    if self.active_overlay is not None:
                        continue
                    self._zamknij_dropdown()
                    mouse_pos = pygame.mouse.get_pos()

                    if mouse_pos[0] < self.sidebar_width:
                        active_group_name = self._pobierz_aktywna_grupe_widoku()
                        clicked_any = False
                        for item in reversed(self.draggable_items):
                            if item.is_placed or not self._czy_kafelek_widoczny_w_panelu(item, active_group_name):
                                continue
                            test_rect = item.rect.copy()
                            test_rect.y -= self.sidebar_scroll_y
                            if test_rect.collidepoint(mouse_pos):
                                if self.selected_item == item:
                                    self.selected_item = None
                                else:
                                    self.selected_item = item
                                clicked_any = True
                                break
                        if not clicked_any:
                            self.selected_item = None

                    elif (
                        self.grid_start_x <= mouse_pos[0] < self.grid_start_x + self.grid_total_width
                        and self.grid_start_y <= mouse_pos[1] < self.grid_start_y + self.grid_visible_height
                    ):
                        active_group_name = self._pobierz_aktywna_grupe_widoku()
                        if active_group_name is not None and self.selected_item and not self.selected_item.is_placed:
                            target_row = int((mouse_pos[0] - self.grid_start_x) // self.day_col_width)
                            target_col = int((mouse_pos[1] - self.grid_start_y + self.scroll_y) // self.slot_height)

                            if self.can_place(target_col, target_row, self.selected_item.zajecie.duration_slots, moving_item=self.selected_item):
                                self._umiesc_kafelek_z_obsluga_kolizji(self.selected_item, target_col, target_row)
                                self.selected_item.rect = self.selected_item.home_rect.copy()
                                self.selected_item = None
                                self.dragged_item = None
                        else:
                            for item in reversed(self.draggable_items):
                                if not self._czy_kafelek_widoczny_na_siatce(item):
                                    continue
                                rect = item.get_grid_rect(
                                    self.scroll_y,
                                    self.grid_start_x,
                                    self.grid_start_y,
                                    self.day_col_width,
                                    self.slot_height,
                                )
                                if rect.collidepoint(mouse_pos):
                                    item.zdejmij_z_planu()
                                    self._przelicz_pozycje_kafelkow_w_panelu()
                                    if self.selected_item == item:
                                        self.selected_item = None
                                    if self.dragged_item == item:
                                        self.dragged_item = None
                                    break

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.dragging_grid_scrollbar = False
                    self.dragging_sidebar_scrollbar = False
                    self.dragging_overlay_scrollbar = False

                    if self.dragged_item:
                        if self.dragged_item.dragging:
                            mouse_pos = pygame.mouse.get_pos()
                            self.dragged_item.dragging = False

                            if mouse_pos[0] < self.sidebar_width:
                                self.dragged_item.zdejmij_z_planu(reset_assignments=True)
                                self._przelicz_pozycje_kafelkow_w_panelu()
                                self.dragged_item.rect = self.dragged_item.home_rect.copy()
                                self.selected_item = None
                            elif (
                                self.grid_start_x <= mouse_pos[0] < self.grid_start_x + self.grid_total_width
                                and self.grid_start_y <= mouse_pos[1] < self.grid_start_y + self.grid_visible_height
                            ):
                                active_teacher_view = self._pobierz_aktywnego_nauczyciela_widoku()
                                target_row = int((mouse_pos[0] - self.grid_start_x) // self.day_col_width)
                                target_col = round((self.dragged_item.rect.y - self.grid_start_y + self.scroll_y) / self.slot_height)

                                if self.can_place(
                                    target_col,
                                    target_row,
                                    self.dragged_item.zajecie.duration_slots,
                                    ignore_item=self.dragged_item,
                                    teacher_plan_name=active_teacher_view,
                                    moving_item=self.dragged_item,
                                ):
                                    if active_teacher_view is not None and not self.dragged_item.is_placed:
                                        n_obj = next((n for n in self.nauczyciele if n.imie_nazwisko == active_teacher_view), None)
                                        if n_obj is not None:
                                            self.dragged_item.zajecie.nauczyciel = n_obj
                                    self._umiesc_kafelek_z_obsluga_kolizji(self.dragged_item, target_col, target_row)
                                    self.selected_item = None
                                elif not self.dragged_item.is_placed:
                                    self.dragged_item.zdejmij_z_planu(reset_assignments=True)
                                    self._przelicz_pozycje_kafelkow_w_panelu()
                                    self.dragged_item.rect = self.dragged_item.home_rect.copy()
                                    self.selected_item = None
                            elif not self.dragged_item.is_placed:
                                self.dragged_item.zdejmij_z_planu(reset_assignments=True)
                                self._przelicz_pozycje_kafelkow_w_panelu()
                                self.dragged_item.rect = self.dragged_item.home_rect.copy()
                                self.selected_item = None
                        else:
                            if not self.dragged_item.is_placed:
                                self.dragged_item.rect = self.dragged_item.home_rect.copy()

                        self.dragged_item = None

            elif event.type == pygame.MOUSEMOTION:
                mouse_pos = pygame.mouse.get_pos()

                if self.dragging_overlay_scrollbar:
                    box_height = 540
                    box_y = (self.height - box_height) // 2
                    sb_y = box_y + 68
                    sb_h = box_height - 110
                    handle = self.get_overlay_scrollbar_rect()
                    if handle and self.max_overlay_scroll_y > 0:
                        new_y = mouse_pos[1] - self.scroll_drag_offset - sb_y
                        max_handle_y = sb_h - handle.height
                        if max_handle_y > 0:
                            ratio = max(0, min(1, new_y / max_handle_y))
                            self.overlay_scroll_y = ratio * self.max_overlay_scroll_y

                elif self.dragging_grid_scrollbar:
                    bar_height = self.grid_visible_height
                    handle = self.get_grid_scrollbar_rect()
                    if handle:
                        new_y = mouse_pos[1] - self.scroll_drag_offset - self.grid_start_y
                        max_handle_y = bar_height - handle.height
                        if max_handle_y > 0:
                            ratio = max(0, min(1, new_y / max_handle_y))
                            self.scroll_y = ratio * self.max_scroll_y

                elif self.dragging_sidebar_scrollbar:
                    bar_height = self.height - 100
                    handle = self.get_sidebar_scrollbar_rect()
                    if handle:
                        new_y = mouse_pos[1] - self.scroll_drag_offset - 80
                        max_handle_y = bar_height - handle.height
                        if max_handle_y > 0:
                            ratio = max(0, min(1, new_y / max_handle_y))
                            self.sidebar_scroll_y = ratio * self.max_sidebar_scroll_y

                elif self.dragged_item and self.open_dropdown_item is None:
                    if not self.dragged_item.dragging:
                        dx = abs(mouse_pos[0] - self.mouse_down_pos[0])
                        dy = abs(mouse_pos[1] - self.mouse_down_pos[1])
                        if dx > 5 or dy > 5:
                            self.dragged_item.dragging = True
                            # Dopasuj rozmiar przeciąganego kafelka do wymiarów komórki na siatce
                            new_w = self.day_col_width
                            new_h = self.dragged_item.zajecie.duration_slots * self.slot_height
                            old_w = max(1, self.dragged_item.rect.width)
                            old_h = max(1, self.dragged_item.rect.height)
                            rel_x = max(0.1, min(0.9, -self.dragged_item.offset_x / old_w))
                            rel_y = max(0.1, min(0.9, -self.dragged_item.offset_y / old_h))
                            self.dragged_item.rect.width = new_w
                            self.dragged_item.rect.height = new_h
                            self.dragged_item.offset_x = -int(round(rel_x * new_w))
                            self.dragged_item.offset_y = -int(round(rel_y * new_h))
                            if self.dragged_item in self.draggable_items:
                                self.draggable_items.remove(self.dragged_item)
                                self.draggable_items.append(self.dragged_item)

                    if self.dragged_item.dragging:
                        self.dragged_item.rect.x = mouse_pos[0] + self.dragged_item.offset_x
                        self.dragged_item.rect.y = mouse_pos[1] + self.dragged_item.offset_y

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.konami_index = 0
                    if self.view_dropdown_open:
                        self.view_dropdown_open = False
                    elif self.open_dropdown_item is not None:
                        self._zamknij_dropdown()
                    elif self.active_overlay is not None:
                        self.active_overlay = None
                        self.overlay_scroll_y = 0
                        self.confirm_yes_btn_rect = None
                        self.confirm_no_btn_rect = None
                        self.menu_confirm_yes_btn_rect = None
                        self.menu_confirm_no_btn_rect = None
                        self.overlay_box_rect = None
                    elif self.selected_item:
                        if not self.selected_item.is_placed:
                            self.selected_item.rect = self.selected_item.home_rect.copy()
                        self.selected_item = None
                        self.dragged_item = None
                elif self.active_overlay is None and self.open_dropdown_item is None:
                    expected_key = self.konami_sequence[self.konami_index]
                    if event.key == expected_key:
                        self.konami_index += 1
                        if self.konami_index >= len(self.konami_sequence):
                            self.konami_index = 0
                            self.easter_egg_until_ms = pygame.time.get_ticks() + 2000
                    else:
                        self.konami_index = 1 if event.key == self.konami_sequence[0] else 0

    def draw_sidebar_scrollbar(self):
        t = self.current_theme
        if self.max_sidebar_scroll_y > 0:
            bar_x = self.sidebar_width - 15
            bar_height = self.height - 100
            bar_y = 80

            pygame.draw.rect(self.screen, t["scrollbar_bg"], (bar_x, bar_y, 10, bar_height), border_radius=5)

            handle = self.get_sidebar_scrollbar_rect()
            if handle:
                color = t["scrollbar_active"] if self.dragging_sidebar_scrollbar else t["scrollbar_thumb"]
                pygame.draw.rect(self.screen, color, handle, border_radius=5)

    def draw_grid_scrollbar(self):
        t = self.current_theme
        if self.max_scroll_y > 0:
            bar_x = self.grid_start_x + self.grid_total_width + 4
            bar_y = self.grid_start_y
            bar_height = self.grid_visible_height

            pygame.draw.rect(self.screen, t["scrollbar_bg"], (bar_x, bar_y, 10, bar_height), border_radius=5)

            handle = self.get_grid_scrollbar_rect()
            if handle:
                color = t["scrollbar_active"] if self.dragging_grid_scrollbar else t["scrollbar_thumb"]
                pygame.draw.rect(self.screen, color, handle, border_radius=5)

    def draw_grid(self):
        t = self.current_theme
        grid_rect = pygame.Rect(
            self.grid_start_x,
            self.grid_start_y,
            self.grid_total_width,
            self.grid_visible_height,
        )
        pygame.draw.rect(self.screen, t["grid_bg"], grid_rect)

        grid_bottom = self.grid_start_y + self.grid_visible_height

        # Poziome linie slotów i godzin (08:00 .. 20:00)
        for i in range(TOTAL_SLOTS + 1):
            y = self.grid_start_y + i * self.slot_height - self.scroll_y
            if self.grid_start_y - 1 <= y <= grid_bottom + 1:
                if i % SLOTS_PER_HOUR == 0:
                    pygame.draw.line(
                        self.screen,
                        t["grid_line_hour"],
                        (self.grid_start_x, y),
                        (self.grid_start_x + self.grid_total_width, y),
                        2,
                    )
                else:
                    pygame.draw.line(
                        self.screen,
                        t["grid_line_sub"],
                        (self.grid_start_x, y),
                        (self.grid_start_x + self.grid_total_width, y),
                        1,
                    )

        # Pionowe linie rozdzielające kolumny dni tygodnia
        for col_idx in range(len(DAYS) + 1):
            x = self.grid_start_x + col_idx * self.day_col_width
            pygame.draw.line(
                self.screen,
                t["grid_line_hour"],
                (x, self.grid_start_y),
                (x, grid_bottom),
                2,
            )

    def _draw_top_button(self, rect: pygame.Rect, label: str, bg_color: tuple, hover_color: tuple, mouse_pos: tuple):
        t = self.current_theme
        color = hover_color if rect.collidepoint(mouse_pos) else bg_color
        pygame.draw.rect(self.screen, color, rect, border_radius=5)
        pygame.draw.rect(self.screen, t["border_primary"], rect, 1, border_radius=5)
        avail_w = max(20, rect.width - 8)
        font_use = self.font_medium if self.font_medium.size(label)[0] <= avail_w else self.font_small
        fitted = przytnij_tekst_do_szerokosci(label, font_use, avail_w)
        txt = font_use.render(fitted, True, t["text_on_accent"])
        self.screen.blit(txt, txt.get_rect(center=rect.center))

    def draw_submit_button(self):
        """Rysuje przycisk 'Prześlij do oceny' pod obszarem planu, po prawej stronie (tylko dla planu grupy)."""
        if self._pobierz_aktywna_grupe_widoku() is None:
            return
        t = self.current_theme
        mouse_pos = pygame.mouse.get_pos()
        rect = self.btn_przeslij_do_oceny_rect
        bg = t["btn_submit_hover"] if rect.collidepoint(mouse_pos) else t["btn_submit_bg"]
        pygame.draw.rect(self.screen, bg, rect, border_radius=6)
        pygame.draw.rect(self.screen, t["border_primary"], rect, 1, border_radius=6)
        label = przytnij_tekst_do_szerokosci("Prześlij do oceny", self.font_medium, max(24, rect.width - 12))
        txt = self.font_medium.render(label, True, t["text_on_accent"])
        self.screen.blit(txt, txt.get_rect(center=rect.center))

    def draw_top_bar(self):
        t = self.current_theme
        mouse_pos = pygame.mouse.get_pos()

        self._draw_top_button(self.btn_sale_rect, "Sale", t["btn_info_bg"], t["btn_info_hover"], mouse_pos)
        self._draw_top_button(self.btn_nauczyciele_rect, "Nauczyciele", t["btn_info_bg"], t["btn_info_hover"], mouse_pos)
        self._draw_top_button(self.btn_przedmioty_rect, "Przedmioty", t["btn_info_bg"], t["btn_info_hover"], mouse_pos)
        self._draw_top_button(self.btn_sylabusy_rect, "Sylabusy", t["btn_info_bg"], t["btn_info_hover"], mouse_pos)
        self._draw_top_button(self.btn_instrukcja_rect, "Instrukcja", t["btn_guide_bg"], t["btn_guide_hover"], mouse_pos)
        self._draw_top_button(self.reset_btn_rect, "Resetuj plan", t["btn_reset_bg"], t["btn_reset_hover"], mouse_pos)
        self._draw_top_button(self.btn_ucieknij_rect, self.ucieknij_btn_text, t["btn_reset_bg"], t["btn_reset_hover"], mouse_pos)

        v_hover = self.view_selector_rect.collidepoint(mouse_pos)
        v_bg = t["view_selector_hover"] if v_hover else t["view_selector_bg"]
        pygame.draw.rect(self.screen, v_bg, self.view_selector_rect, border_radius=6)
        pygame.draw.rect(self.screen, t["view_selector_border"], self.view_selector_rect, 1, border_radius=6)
        v_label = przytnij_tekst_do_szerokosci(f"{self.view_mode} ▼", self.font_small, max(24, self.view_selector_rect.width - 14))
        v_txt = self.font_small.render(v_label, True, t["text_primary"])
        self.screen.blit(v_txt, v_txt.get_rect(center=self.view_selector_rect.center))

    def draw_dropdown_menu(self):
        if self.open_dropdown_item is None or not self.open_dropdown_item.is_placed:
            self.dropdown_menu_rect = None
            return

        grid_rect = self.open_dropdown_item.get_grid_rect(
            self.scroll_y,
            self.grid_start_x,
            self.grid_start_y,
            self.day_col_width,
            self.slot_height,
        ).inflate(-4, -3)
        teacher_btn, room_btn = self.open_dropdown_item.get_selectors_rects(grid_rect, scale=self.ui_scale)
        anchor_btn = teacher_btn if self.open_dropdown_kind == "teacher" else room_btn

        total_opts = len(self.dropdown_options)
        visible_count = min(total_opts, self.dropdown_max_visible)
        max_offset = max(0, total_opts - visible_count)
        self.dropdown_scroll_offset = max(0, min(self.dropdown_scroll_offset, max_offset))

        row_h = max(26, int(round(26 * self.ui_scale)))
        has_scrollbar = total_opts > visible_count
        menu_w = max(anchor_btn.width, int(round((265 if has_scrollbar else 250) * self.ui_scale)))
        menu_h = visible_count * row_h
        menu_x = max(self.grid_start_x, min(anchor_btn.x, self.width - menu_w - 10))
        menu_y = anchor_btn.bottom + 2
        if menu_y + menu_h > self.height - 10:
            menu_y = max(self.grid_start_y, anchor_btn.top - menu_h - 2)

        t = self.current_theme
        menu_rect = pygame.Rect(menu_x, menu_y, menu_w, menu_h)
        self.dropdown_menu_rect = menu_rect
        pygame.draw.rect(self.screen, t["dropdown_bg"], menu_rect, border_radius=4)
        pygame.draw.rect(self.screen, t["border_primary"], menu_rect, 2, border_radius=4)

        mouse_pos = pygame.mouse.get_pos()
        self.dropdown_rects = []
        content_w = menu_w - (12 if has_scrollbar else 0)

        visible_slice = self.dropdown_options[
            self.dropdown_scroll_offset : self.dropdown_scroll_offset + visible_count
        ]

        for idx, opt in enumerate(visible_slice):
            opt_rect = pygame.Rect(menu_x, menu_y + idx * row_h, content_w, row_h)
            self.dropdown_rects.append((opt_rect, opt))

            if self.open_dropdown_kind == "teacher":
                is_current = (opt == self.open_dropdown_item.zajecie.nauczyciel)
                text_val = opt.imie_nazwisko
            else:
                is_current = (opt == self.open_dropdown_item.zajecie.sala)
                text_val = opt.numer

            is_hovered = opt_rect.collidepoint(mouse_pos)
            if is_hovered:
                pygame.draw.rect(self.screen, t["dropdown_hover"], opt_rect)
            elif is_current:
                pygame.draw.rect(self.screen, t["dropdown_selected"], opt_rect)

            if idx > 0:
                pygame.draw.line(
                    self.screen, t["grid_line_sub"], (menu_x + 4, opt_rect.top), (menu_x + content_w - 4, opt_rect.top), 1
                )

            prefix = "✓ " if is_current else "  "
            label = f"{prefix}{text_val}"
            max_lbl = max(24, int(38 * self.ui_scale))
            if len(label) > max_lbl:
                label = label[: max(1, max_lbl - 3)] + "..."
            txt = self.font_small.render(label, True, t["text_primary"])
            self.screen.blit(txt, txt.get_rect(midleft=(opt_rect.x + 8, opt_rect.centery)))

        if has_scrollbar:
            sb_x = menu_x + menu_w - 10
            sb_y = menu_y + 4
            sb_h = menu_h - 8
            pygame.draw.rect(self.screen, t["scrollbar_bg"], (sb_x, sb_y, 6, sb_h), border_radius=3)
            handle_h = max(16, int(sb_h * (visible_count / total_opts)))
            handle_y = sb_y + int((self.dropdown_scroll_offset / max_offset) * (sb_h - handle_h))
            pygame.draw.rect(self.screen, t["scrollbar_thumb"], (sb_x, handle_y, 6, handle_h), border_radius=3)

    def _zawin_do_okienka(
        self,
        raw_lines: List[Tuple[str, bool]],
        header_font: pygame.font.Font,
        body_font: pygame.font.Font,
        max_text_width: int,
    ) -> List[Tuple[str, bool]]:
        wrapped_out: List[Tuple[str, bool]] = []
        for text, is_header in raw_lines:
            if not text:
                wrapped_out.append(("", False))
                continue
            font_use = header_font if is_header else body_font
            leading_spaces = len(text) - len(text.lstrip(" "))
            indent = " " * min(leading_spaces + 2, 8) if leading_spaces > 0 else "  "
            parts = zawin_tekst(text, font_use, max(60, max_text_width))
            for idx, part in enumerate(parts):
                line_val = part if idx == 0 else f"{indent}{part.lstrip()}"
                wrapped_out.append((line_val, is_header))
        return wrapped_out

    def _build_overlay_content(self) -> Tuple[str, List[Tuple[str, bool]]]:
        box_width = 780
        max_text_w = box_width - 68

        med_sz = max(18, int(round(17.5 * self.ui_scale)))
        small_sz = max(14, int(round(14.5 * self.ui_scale)))
        header_font = pygame.font.SysFont("Arial", max(11, med_sz - 2), bold=False)
        body_font = pygame.font.SysFont("Arial", max(10, small_sz - 2), bold=False)

        if self.active_overlay == "wynik_oceny":
            wyniki = self.ostatnie_wyniki_wszystkich_grup
            if not wyniki:
                return "Wynik oceny planu", [("Brak obliczonego wyniku.", False)]

            srednia_pkt = sum(w.punkty_koncowe for w in wyniki) / len(wyniki)
            min_pkt = min(w.punkty_koncowe for w in wyniki)
            raw_lines: List[Tuple[str, bool]] = [
                (f"Oceniono jednocześnie wszystkie grupy ({len(wyniki)}):", True),
                (f"Średni wynik wszystkich grup: {srednia_pkt:.1f} / 100 pkt  |  Najniższy wynik: {min_pkt} / 100 pkt", True),
                ("", False),
            ]

            for idx, wynik in enumerate(wyniki):
                if idx > 0:
                    raw_lines.append(("------------------------------------------------------------", False))
                raw_lines.append(
                    (f"Grupa: {wynik.grupa} — {wynik.punkty_koncowe} / 100 pkt (ocena: {wynik.ocena_studencka:.1f})", True)
                )
                if wynik.pozycje:
                    for poz in wynik.pozycje:
                        znak = "+" if poz.punkty > 0 else ""
                        raw_lines.append((f"  [{znak}{poz.punkty} pkt] {poz.opis}", False))
                else:
                    raw_lines.append(("  Brak uchybień i dodatkowych pozycji — plan zachował 100 pkt!", False))
                raw_lines.append(("", False))

            return "Wynik oceny planu (wszystkie grupy)", self._zawin_do_okienka(
                raw_lines, header_font, body_font, max_text_w
            )

        if self.active_overlay == "sale":
            raw_lines = []
            for s in self.sale:
                wypos = ", ".join(s.wyposazenie) if s.wyposazenie else "brak"
                raw_lines.append((f"• Sala {s.numer} ({s.budynek}) — {s.typ}, pojemność: {s.pojemnosc} os.", True))
                raw_lines.append((f"  Wyposażenie: {wypos}", False))
                raw_lines.append(("", False))
            return "Lista Sal (S1)", self._zawin_do_okienka(
                raw_lines or [("Brak wczytanych sal.", False)], header_font, body_font, max_text_w
            )

        if self.active_overlay == "nauczyciele":
            raw_lines = []
            for n in self.nauczyciele:
                specs = ", ".join(n.specjalizacje) if n.specjalizacje else "brak"
                raw_lines.append((f"• {n.imie_nazwisko}", True))
                raw_lines.append((f"  Specjalizacje: {specs}", False))
                raw_lines.append(("", False))
            return "Lista Nauczycieli (S2)", self._zawin_do_okienka(
                raw_lines or [("Brak wczytanych nauczycieli.", False)], header_font, body_font, max_text_w
            )

        if self.active_overlay == "przedmioty":
            raw_lines = []
            if self.wymagane_po_grupie:
                for grupa, dane in self.wymagane_po_grupie.items():
                    liczebnosc = dane.get("liczebnosc", "?")
                    spec = dane.get("specjalizacja", "")
                    rok = dane.get("rok", "?")
                    wymagane = dane.get("przedmioty", [])
                    spec_txt = f", spec.: {spec}" if spec else ""
                    raw_lines.append((f"Grupa: {grupa} (rok {rok}{spec_txt}, liczba osób: {liczebnosc})", True))
                    for nazwa_p in sorted(wymagane, key=str.casefold):
                        raw_lines.append((f"  - {nazwa_p}", False))
                    raw_lines.append(("", False))
            else:
                for nazwa_p in self.przedmioty_dict.keys():
                    raw_lines.append((f"• {nazwa_p}", False))
            return "Wymagane Przedmioty dla Grup (S3)", self._zawin_do_okienka(
                raw_lines or [("Brak przedmiotów.", False)], header_font, body_font, max_text_w
            )

        if self.active_overlay == "sylabusy":
            raw_lines = []
            nazwy_przedmiotow = sorted(
                set(self.przedmioty_dict.keys()) | set(self.sylabusy_dict.keys()),
                key=str.casefold,
            )

            for nazwa_p in nazwy_przedmiotow:
                syl = self.sylabusy_dict.get(nazwa_p, {})
                opis = syl.get("opis") or "Brak opisu przedmiotu w sylabusy.csv."
                wypos_list = (
                    syl.get("wymagane_wyposazenie")
                    or self.przedmioty_dict.get(nazwa_p, {}).get("obj", Przedmiot(nazwa_p)).wymagane_wyposazenie
                )
                wypos_str = ", ".join(wypos_list) if wypos_list else "brak szczególnych wymagań"

                raw_lines.append((f"• {nazwa_p}", True))
                raw_lines.append((f"  {opis}", False))
                raw_lines.append((f"  Wymagane wyposażenie sali: {wypos_str}", True))
                raw_lines.append(("", False))

            return "Sylabusy Przedmiotów", self._zawin_do_okienka(
                raw_lines or [("Brak przedmiotów w zajecia.csv.", False)], header_font, body_font, max_text_w
            )

        if self.active_overlay == "instrukcja":
            raw_lines = [
                (line, line.startswith("===") or line.endswith(":"))
                for line in ZASADY_OCENIANIA_TEKST
            ]
            return "Instrukcja i Zasady Gry (S7)", self._zawin_do_okienka(
                raw_lines, header_font, body_font, max_text_w
            )

        return "", []

    def draw_teacher_plan_activities_on_grid(self):
        teacher_name = self._pobierz_aktywnego_nauczyciela_widoku()
        if teacher_name is None:
            return
        aktywnosci = self.plany_nauczycieli.get(teacher_name, [])
        grid_bottom = self.grid_start_y + self.grid_visible_height
        for akt in aktywnosci:
            if akt.dzien not in DAYS:
                continue
            row_idx = DAYS.index(akt.dzien)
            x = self.grid_start_x + row_idx * self.day_col_width
            y = self.grid_start_y + akt.start_slot * self.slot_height - self.scroll_y
            w = self.day_col_width
            h = akt.duration_slots * self.slot_height
            rect = pygame.Rect(x, y, w, h).inflate(-4, -3)
            if rect.bottom <= self.grid_start_y or rect.top >= grid_bottom:
                continue
            pygame.draw.rect(self.screen, akt.kolor, rect, border_radius=5)
            pygame.draw.rect(self.screen, BLACK, rect, 2, border_radius=5)

            avail_w = max(24, rect.width - 14)
            title_font = pobierz_czcionke_dla_dlugosci(akt.duration_slots, scale=self.ui_scale, role="title", max_width=avail_w)
            lines = zawin_tekst(akt.nazwa, title_font, avail_w)
            if len(lines) > 2:
                lines = [lines[0], przytnij_tekst_do_szerokosci(" ".join(lines[1:]), title_font, avail_w)]
            lines = [przytnij_tekst_do_szerokosci(ln, title_font, avail_w) for ln in lines]

            line_h = title_font.get_height()
            gap = max(2, int(round(3 * self.ui_scale)))
            total_h = len(lines) * line_h + (len(lines) - 1) * gap
            start_y = rect.centery - total_h // 2 + line_h // 2

            for idx, ln in enumerate(lines):
                cy = start_y + idx * (line_h + gap)
                rysuj_tekst_z_obramowaniem(self.screen, title_font, ln, WHITE, (rect.centerx, cy), outline_px=0)

    def draw_view_dropdown_menu(self):
        if not self.view_dropdown_open:
            self.view_dropdown_menu_rect = None
            self.view_dropdown_rects = []
            return

        total_opts = len(self.view_options)
        if total_opts == 0:
            return
        visible_count = min(total_opts, self.view_dropdown_max_visible)
        max_offset = max(0, total_opts - visible_count)
        self.view_dropdown_scroll_offset = max(0, min(self.view_dropdown_scroll_offset, max_offset))

        row_h = max(28, int(round(28 * self.ui_scale)))
        has_scrollbar = total_opts > visible_count
        menu_w = max(self.view_selector_rect.width, int(round(270 * self.ui_scale)))
        menu_h = visible_count * row_h
        menu_x = max(10, min(self.view_selector_rect.x, self.width - menu_w - 10))
        menu_y = self.view_selector_rect.bottom + 2

        t = self.current_theme
        menu_rect = pygame.Rect(menu_x, menu_y, menu_w, menu_h)
        self.view_dropdown_menu_rect = menu_rect
        pygame.draw.rect(self.screen, t["dropdown_bg"], menu_rect, border_radius=4)
        pygame.draw.rect(self.screen, t["border_primary"], menu_rect, 2, border_radius=4)

        mouse_pos = pygame.mouse.get_pos()
        self.view_dropdown_rects = []
        content_w = menu_w - (12 if has_scrollbar else 0)
        visible_slice = self.view_options[
            self.view_dropdown_scroll_offset : self.view_dropdown_scroll_offset + visible_count
        ]

        for idx, opt in enumerate(visible_slice):
            opt_rect = pygame.Rect(menu_x, menu_y + idx * row_h, content_w, row_h)
            self.view_dropdown_rects.append((opt_rect, opt))

            is_current = (opt == self.view_mode)
            if opt_rect.collidepoint(mouse_pos):
                pygame.draw.rect(self.screen, t["dropdown_hover"], opt_rect)
            elif is_current:
                pygame.draw.rect(self.screen, t["dropdown_selected"], opt_rect)

            if idx > 0:
                pygame.draw.line(self.screen, t["grid_line_sub"], (menu_x + 4, opt_rect.top), (menu_x + content_w - 4, opt_rect.top), 1)

            prefix = "✓ " if is_current else "  "
            label = przytnij_tekst_do_szerokosci(f"{prefix}{opt}", self.font_small, max(24, content_w - 14))
            txt = self.font_small.render(label, True, t["text_primary"])
            self.screen.blit(txt, txt.get_rect(midleft=(opt_rect.x + 8, opt_rect.centery)))

        if has_scrollbar:
            sb_x = menu_x + menu_w - 10
            sb_y = menu_y + 4
            sb_h = menu_h - 8
            pygame.draw.rect(self.screen, t["scrollbar_bg"], (sb_x, sb_y, 6, sb_h), border_radius=3)
            handle_h = max(16, int(sb_h * (visible_count / total_opts)))
            handle_y = sb_y + int((self.view_dropdown_scroll_offset / max_offset) * (sb_h - handle_h))
            pygame.draw.rect(self.screen, t["scrollbar_thumb"], (sb_x, handle_y, 6, handle_h), border_radius=3)

    def draw_confirm_submit_modal(self):
        """Rysuje okienko potwierdzenia przesłania planu z automatycznym dopasowaniem do rozmiaru okna."""
        overlay_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay_surface.fill((0, 0, 0, 155))
        self.screen.blit(overlay_surface, (0, 0))

        # Dopasowanie szerokości i wysokości modala do ekranu, aby nic nie wychodziło poza okno
        max_allowed_w = max(280, self.width - 40)
        box_width = min(max_allowed_w, max(360, int(round(560 * self.ui_scale))))

        pad_x = max(18, int(round(24 * self.ui_scale)))
        pad_top = max(18, int(round(22 * self.ui_scale)))
        pad_bottom = max(16, int(round(20 * self.ui_scale)))
        btn_gap = max(12, int(round(18 * self.ui_scale)))
        section_gap = max(16, int(round(22 * self.ui_scale)))

        avail_text_w = max(180, box_width - 2 * pad_x)
        question_text = (
            "Czy na pewno chcesz przesłać plan do oceny? "
            "Plan przesyłany jest jednocześnie dla wszystkich grup."
        )

        # Dobór czcionki tak, by tekst pytania mieścił się w max 4 liniach i w wysokości okna
        font_pt = max(14, int(round(18 * self.ui_scale)))
        q_font = pygame.font.SysFont("Arial", font_pt, bold=True)
        lines = zawin_tekst(question_text, q_font, avail_text_w)
        while len(lines) > 4 and font_pt > 12:
            font_pt -= 1
            q_font = pygame.font.SysFont("Arial", font_pt, bold=True)
            lines = zawin_tekst(question_text, q_font, avail_text_w)

        line_h = q_font.get_height() + max(4, int(round(5 * self.ui_scale)))
        text_block_h = len(lines) * line_h

        btn_h = max(36, int(round(42 * self.ui_scale)))
        box_height = min(
            max(170, self.height - 40),
            pad_top + text_block_h + section_gap + btn_h + pad_bottom,
        )

        box_x = (self.width - box_width) // 2
        box_y = (self.height - box_height) // 2
        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        self.overlay_box_rect = box_rect

        t = self.current_theme
        pygame.draw.rect(self.screen, t["panel_bg"], box_rect, border_radius=12)
        pygame.draw.rect(self.screen, t["border_primary"], box_rect, 2, border_radius=12)

        # Rysowanie wyśrodkowanego tekstu pytania wewnątrz bezpiecznego obszaru modala
        text_clip = pygame.Rect(
            box_x + pad_x,
            box_y + pad_top,
            avail_text_w,
            max(20, box_height - pad_top - btn_h - pad_bottom - 8),
        )
        self.screen.set_clip(text_clip)
        curr_y = box_y + pad_top
        for line in lines:
            fitted_line = przytnij_tekst_do_szerokosci(line, q_font, avail_text_w)
            surf = q_font.render(fitted_line, True, t["text_primary"])
            self.screen.blit(surf, surf.get_rect(centerx=box_rect.centerx, top=curr_y))
            curr_y += line_h
        self.screen.set_clip(None)

        # Dwa równe przyciski "Jasne" i "Jeszcze nie" mieszczące się wewnątrz modala
        total_btns_w = box_width - 2 * pad_x
        single_btn_w = max(90, (total_btns_w - btn_gap) // 2)
        btns_row_w = single_btn_w * 2 + btn_gap
        btns_start_x = box_rect.centerx - btns_row_w // 2
        btn_y = box_rect.bottom - pad_bottom - btn_h

        yes_rect = pygame.Rect(btns_start_x, btn_y, single_btn_w, btn_h)
        no_rect = pygame.Rect(yes_rect.right + btn_gap, btn_y, single_btn_w, btn_h)
        self.confirm_yes_btn_rect = yes_rect
        self.confirm_no_btn_rect = no_rect

        mouse_pos = pygame.mouse.get_pos()
        btn_font_pt = max(13, int(round(16 * self.ui_scale)))
        btn_font = pygame.font.SysFont("Arial", btn_font_pt, bold=True)

        # Przycisk "Jasne"
        yes_bg = t["btn_submit_hover"] if yes_rect.collidepoint(mouse_pos) else t["btn_submit_bg"]
        pygame.draw.rect(self.screen, yes_bg, yes_rect, border_radius=7)
        pygame.draw.rect(self.screen, t["border_primary"], yes_rect, 1, border_radius=7)
        yes_lbl = przytnij_tekst_do_szerokosci("Jasne", btn_font, max(20, yes_rect.width - 12))
        yes_surf = btn_font.render(yes_lbl, True, t["text_on_accent"])
        self.screen.blit(yes_surf, yes_surf.get_rect(center=yes_rect.center))

        # Przycisk "Jeszcze nie"
        no_bg = t["btn_reset_hover"] if no_rect.collidepoint(mouse_pos) else t["btn_reset_bg"]
        pygame.draw.rect(self.screen, no_bg, no_rect, border_radius=7)
        pygame.draw.rect(self.screen, t["border_primary"], no_rect, 1, border_radius=7)
        no_lbl = przytnij_tekst_do_szerokosci("Jeszcze nie", btn_font, max(20, no_rect.width - 12))
        no_surf = btn_font.render(no_lbl, True, t["text_on_accent"])
        self.screen.blit(no_surf, no_surf.get_rect(center=no_rect.center))

    def draw_overlay(self):
        if self.active_overlay == "potwierdz_ocene":
            self.draw_confirm_submit_modal()
            return
        if self.active_overlay == "potwierdz_powrot_menu":
            self.draw_confirm_return_to_menu_modal()
            return

        title, lines = self._build_overlay_content()
        if not title:
            return

        overlay_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay_surface.fill((0, 0, 0, 150))
        self.screen.blit(overlay_surface, (0, 0))

        box_width = 780
        box_height = 540
        box_x = (self.width - box_width) // 2
        box_y = (self.height - box_height) // 2
        box_rect = pygame.Rect(box_x, box_y, box_width, box_height)
        self.overlay_box_rect = box_rect

        t = self.current_theme
        pygame.draw.rect(self.screen, t["panel_bg"], box_rect, border_radius=10)
        pygame.draw.rect(self.screen, t["border_primary"], box_rect, 2, border_radius=10)

        large_sz = max(26, int(round(26.0 * self.ui_scale)))
        med_sz = max(18, int(round(17.5 * self.ui_scale)))
        small_sz = max(14, int(round(14.5 * self.ui_scale)))

        overlay_title_font = pygame.font.SysFont("Arial", max(12, large_sz - 2), bold=True)
        overlay_header_font = pygame.font.SysFont("Arial", max(11, med_sz - 2), bold=False)
        overlay_body_font = pygame.font.SysFont("Arial", max(10, small_sz - 2), bold=False)

        title_surf = overlay_title_font.render(przytnij_tekst_do_szerokosci(title, overlay_title_font, box_width - 50), True, t["text_primary"])
        self.screen.blit(title_surf, (box_x + 24, box_y + 18))
        pygame.draw.line(self.screen, t["grid_line_sub"], (box_x + 15, box_y + 58), (box_x + box_width - 15, box_y + 58), 2)

        line_height = max(22, int(round(22 * self.ui_scale)))
        content_height = len(lines) * line_height
        visible_height = box_height - 110
        self.max_overlay_scroll_y = max(0, content_height - visible_height)
        self.overlay_scroll_y = max(0, min(self.overlay_scroll_y, self.max_overlay_scroll_y))

        content_clip = pygame.Rect(box_x + 20, box_y + 66, box_width - 40, visible_height)
        self.screen.set_clip(content_clip)

        y_offset = box_y + 70 - self.overlay_scroll_y
        for line_text, is_header in lines:
            if y_offset + line_height >= content_clip.top and y_offset <= content_clip.bottom:
                font_to_use = overlay_header_font if is_header else overlay_body_font
                text_surf = font_to_use.render(line_text, True, t["text_primary"])
                self.screen.blit(text_surf, (box_x + 24, y_offset))
            y_offset += line_height

        self.screen.set_clip(None)

        if self.max_overlay_scroll_y > 0:
            sb_x = box_x + box_width - 18
            sb_y = box_y + 68
            sb_h = visible_height
            pygame.draw.rect(self.screen, t["scrollbar_bg"], (sb_x, sb_y, 8, sb_h), border_radius=4)
            handle = self.get_overlay_scrollbar_rect()
            if handle:
                sb_col = t["scrollbar_active"] if self.dragging_overlay_scrollbar else t["scrollbar_thumb"]
                pygame.draw.rect(self.screen, sb_col, handle, border_radius=4)

        btn_w, btn_h = 100, 32
        close_btn_rect = pygame.Rect(
            box_x + box_width - btn_w - 20,
            box_y + box_height - btn_h - 14,
            btn_w,
            btn_h,
        )
        self.overlay_close_btn_rect = close_btn_rect
        mouse_pos = pygame.mouse.get_pos()
        btn_bg = t["btn_reset_hover"] if close_btn_rect.collidepoint(mouse_pos) else t["btn_reset_bg"]
        pygame.draw.rect(self.screen, btn_bg, close_btn_rect, border_radius=5)
        pygame.draw.rect(self.screen, t["border_primary"], close_btn_rect, 1, border_radius=5)
        btn_txt = self.font_small.render("Zamknij", True, t["text_on_accent"])
        self.screen.blit(btn_txt, btn_txt.get_rect(center=close_btn_rect.center))

        hint = "Kółko myszy: przewijaj  |  Kliknij poza oknem, 'Zamknij' lub ESC aby zamknąć"
        small_sz_hint = max(14, int(round(14.5 * self.ui_scale)))
        overlay_hint_font = pygame.font.SysFont("Arial", max(10, small_sz_hint - 2), bold=False)
        close_surf = overlay_hint_font.render(hint, True, t["text_muted"])
        self.screen.blit(close_surf, (box_x + 24, box_y + box_height - 28))

    def draw_ui(self):
        if self.screen_state == "menu":
            self.draw_main_menu()
            return
        if self.screen_state == "level_select":
            self.draw_level_select()
            return

        t = self.current_theme
        self.screen.fill(t["bg_main"])

        pygame.draw.rect(self.screen, t["sidebar_bg"], (0, 0, self.sidebar_width, self.height))
        pygame.draw.line(self.screen, t["grid_line_hour"], (self.sidebar_width, 0), (self.sidebar_width, self.height), 2)

        title = self.font_large.render("M.I.R. Planner", True, t["text_primary"])
        self.screen.blit(title, (20, 20))
        active_grp_title = self._pobierz_aktywna_grupe_widoku()
        panel_lbl = f"Dostępne zajęcia ({active_grp_title}):" if active_grp_title else "Dostępne zajęcia:"
        panel_title = self.font_medium.render(przytnij_tekst_do_szerokosci(panel_lbl, self.font_medium, self.sidebar_width - 30), True, t["text_primary"])
        panel_y = max(70, int(round(70 * self.ui_scale)))
        self.screen.blit(panel_title, (20, panel_y))

        clip_top = max(80, panel_y + self.font_medium.get_height() + 6)
        sidebar_clip_rect = pygame.Rect(0, clip_top, self.sidebar_width, self.height - clip_top)
        self.screen.set_clip(sidebar_clip_rect)

        active_group_name = self._pobierz_aktywna_grupe_widoku()
        if active_group_name is None:
            info_txt = self.font_small.render("Wybierz 'Plan grupy: ...', aby układać zajęcia.", True, t["text_muted"])
            self.screen.blit(info_txt, (20, clip_top + 12))

        for item in self.draggable_items:
            if not item.is_placed and self._czy_kafelek_widoczny_w_panelu(item, active_group_name):
                if item.rect.x < self.sidebar_width and not item.dragging:
                    item.draw_sidebar(
                        self.screen,
                        self.font_small,
                        is_selected=(item == self.selected_item),
                        scroll_y=self.sidebar_scroll_y,
                        scale=self.ui_scale,
                        theme=t,
                    )

        self.screen.set_clip(None)
        self.draw_sidebar_scrollbar()

        # Tło kolumny godzin po lewej stronie siatki
        time_col_x = self.sidebar_width
        grid_bottom_y = self.grid_start_y + self.grid_visible_height
        pygame.draw.rect(
            self.screen,
            t["days_col_bg"],
            (time_col_x, self.grid_start_y, self.days_column_width, self.grid_visible_height),
        )
        pygame.draw.line(
            self.screen,
            t["grid_line_hour"],
            (self.grid_start_x, self.grid_start_y - self.grid_header_height),
            (self.grid_start_x, grid_bottom_y),
            2,
        )

        # Nagłówki dni tygodnia (Poniedziałek .. Piątek) nad kolumnami siatki
        header_y = self.grid_start_y - self.grid_header_height
        for col_idx, day in enumerate(DAYS):
            day_rect = pygame.Rect(
                self.grid_start_x + col_idx * self.day_col_width,
                header_y,
                self.day_col_width,
                self.grid_header_height,
            )
            pygame.draw.rect(self.screen, t["day_cell_bg"], day_rect)
            pygame.draw.rect(self.screen, t["grid_line_hour"], day_rect, 1)

            day_label = przytnij_tekst_do_szerokosci(day, self.font_medium, max(24, self.day_col_width - 10))
            text = self.font_medium.render(day_label, True, t["text_primary"])
            self.screen.blit(text, text.get_rect(center=day_rect.center))

        # Etykiety godzin (08:00 .. 20:00) w osi czasu po lewej stronie siatki
        hours_clip = pygame.Rect(
            time_col_x,
            self.grid_start_y - 10,
            self.days_column_width,
            self.grid_visible_height + 20,
        )
        self.screen.set_clip(hours_clip)
        for i in range(0, TOTAL_SLOTS + 1, SLOTS_PER_HOUR):
            y = self.grid_start_y + i * self.slot_height - self.scroll_y
            if self.grid_start_y - 12 <= y <= grid_bottom_y + 12:
                hour = START_HOUR + (i // SLOTS_PER_HOUR)
                h_text = self.font_small.render(f"{hour:02d}:00", True, t["text_primary"])
                h_rect = h_text.get_rect(midright=(self.grid_start_x - max(6, int(round(8 * self.ui_scale))), y))
                self.screen.blit(h_text, h_rect)
        self.screen.set_clip(None)

        self.draw_top_bar()

        grid_clip_rect = pygame.Rect(
            self.grid_start_x,
            self.grid_start_y,
            self.grid_total_width,
            self.grid_visible_height,
        )
        self.screen.set_clip(grid_clip_rect)

        self.draw_grid()

        active_group_view = self._pobierz_aktywna_grupe_widoku()
        if active_group_view is not None:
            for item in self.draggable_items:
                if self._czy_kafelek_widoczny_na_siatce(item):
                    item.draw_on_grid(
                        self.screen,
                        self.font_small,
                        self.scroll_y,
                        self.grid_start_x,
                        self.grid_start_y,
                        self.day_col_width,
                        self.slot_height,
                        small_font=self.font_small,
                        screen_height=grid_bottom_y,
                        scale=self.ui_scale,
                        theme=t,
                    )
        else:
            self.draw_teacher_plan_activities_on_grid()
            for item in self.draggable_items:
                if self._czy_kafelek_widoczny_na_siatce(item):
                    item.draw_on_grid(
                        self.screen,
                        self.font_small,
                        self.scroll_y,
                        self.grid_start_x,
                        self.grid_start_y,
                        self.day_col_width,
                        self.slot_height,
                        small_font=self.font_small,
                        screen_height=grid_bottom_y,
                        scale=self.ui_scale,
                        theme=t,
                    )

        # Podgląd upuszczenia (zarówno dla trybu PPM z zaznaczeniem, jak i podczas przeciągania LPM)
        preview_item = None
        target_row = -1
        target_col = -1
        if active_group_view is not None and self.selected_item and not self.selected_item.dragging and not self.selected_item.is_placed:
            mouse_pos = pygame.mouse.get_pos()
            if (
                self.grid_start_x <= mouse_pos[0] < self.grid_start_x + self.grid_total_width
                and self.grid_start_y <= mouse_pos[1] < grid_bottom_y
            ):
                preview_item = self.selected_item
                target_row = int((mouse_pos[0] - self.grid_start_x) // self.day_col_width)
                target_col = int((mouse_pos[1] - self.grid_start_y + self.scroll_y) // self.slot_height)
        elif self.dragged_item and self.dragged_item.dragging:
            mouse_pos = pygame.mouse.get_pos()
            if (
                self.grid_start_x <= mouse_pos[0] < self.grid_start_x + self.grid_total_width
                and self.grid_start_y <= mouse_pos[1] < grid_bottom_y
            ):
                preview_item = self.dragged_item
                target_row = int((mouse_pos[0] - self.grid_start_x) // self.day_col_width)
                target_col = round((self.dragged_item.rect.y - self.grid_start_y + self.scroll_y) / self.slot_height)

        if preview_item is not None:
            active_teacher_view = self._pobierz_aktywnego_nauczyciela_widoku()
            is_valid = self.can_place(
                target_col,
                target_row,
                preview_item.zajecie.duration_slots,
                ignore_item=preview_item if preview_item.is_placed else None,
                teacher_plan_name=active_teacher_view,
                moving_item=preview_item,
            )

            x = self.grid_start_x + target_row * self.day_col_width
            y = self.grid_start_y + target_col * self.slot_height - self.scroll_y
            w = self.day_col_width
            h = preview_item.zajecie.duration_slots * self.slot_height
            preview_rect = pygame.Rect(x, y, w, h)

            if preview_rect.bottom > self.grid_start_y and preview_rect.top < grid_bottom_y:
                if is_valid:
                    pygame.draw.rect(self.screen, t["preview_valid_bg"], preview_rect, border_radius=5)
                    pygame.draw.rect(self.screen, t["preview_valid_border"], preview_rect, 2, border_radius=5)
                else:
                    pygame.draw.rect(self.screen, t["preview_invalid_bg"], preview_rect, border_radius=5)
                    pygame.draw.rect(self.screen, t["preview_invalid_border"], preview_rect, 2, border_radius=5)

        self.screen.set_clip(None)
        self.draw_submit_button()

        if self.dragged_item and self.dragged_item.dragging:
            self.dragged_item.draw_item(
                self.screen,
                self.font_small,
                self.dragged_item.rect,
                is_dragging=True,
                scale=self.ui_scale,
                theme=t,
            )

        self.draw_grid_scrollbar()

        self.draw_dropdown_menu()
        self.draw_view_dropdown_menu()

        if self.active_overlay is not None:
            self.draw_overlay()

        self.draw_easter_egg()

    def draw_easter_egg(self):
        if self.easter_egg_until_ms <= 0 or self.easter_egg_image is None:
            return
        now_ms = pygame.time.get_ticks()
        if now_ms >= self.easter_egg_until_ms:
            self.easter_egg_until_ms = 0
            return

        dim = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 175))
        self.screen.blit(dim, (0, 0))

        img_w, img_h = self.easter_egg_image.get_size()
        max_w = int(self.width * 0.72)
        max_h = int(self.height * 0.72)
        scale = min(max_w / max(1, img_w), max_h / max(1, img_h))
        target_w = max(1, int(round(img_w * scale)))
        target_h = max(1, int(round(img_h * scale)))
        scaled = pygame.transform.smoothscale(self.easter_egg_image, (target_w, target_h))

        x = (self.width - target_w) // 2
        y = (self.height - target_h) // 2
        frame = pygame.Rect(x - 6, y - 6, target_w + 12, target_h + 12)
        pygame.draw.rect(self.screen, WHITE, frame, border_radius=8)
        pygame.draw.rect(self.screen, BLACK, frame, 2, border_radius=8)
        self.screen.blit(scaled, (x, y))

    def run(self):
        while True:
            self.handle_events()
            self.draw_ui()
            pygame.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = PlannerGame()
    game.run()
