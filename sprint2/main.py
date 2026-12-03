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
BTN_TEXT = WHITE

# Bazowe ustawienia układu (dla skali 1.0 = 1280x720)
BASE_SIDEBAR_WIDTH = 400
BASE_DAYS_COLUMN_WIDTH = 120
BASE_GRID_START_Y = 100

# Ustawienia siatki 15-minutowej
START_HOUR = 8
END_HOUR = 20
SLOTS_PER_HOUR = 4
TOTAL_SLOTS = (END_HOUR - START_HOUR) * SLOTS_PER_HOUR
BASE_SLOT_WIDTH = 30
BASE_SLOT_HEIGHT = 96
MIN_DURATION_MINUTES = 45
MAX_DURATION_MINUTES = 4 * 45  # 180 min
DEFAULT_DURATION_MINUTES = 90
DEFAULT_DURATION_SLOTS = 6     # 90 min = 6 * 15 min
BASE_GRID_END_PADDING = 100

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


@dataclass
class Nauczyciel:
    imie_nazwisko: str
    specjalizacje: List[str] = field(default_factory=list)

    def czy_prowadzi(self, przedmiot: Przedmiot) -> bool:
        return przedmiot.nazwa in self.specjalizacje


@dataclass
class GrupaStudencka:
    nazwa: str
    liczebnosc: int


@dataclass
class Zajecie:
    przedmiot: Przedmiot
    nauczyciel: Optional[Nauczyciel] = None
    sala: Optional[Sala] = None
    duration_slots: int = DEFAULT_DURATION_SLOTS
    kolor: tuple = TEAL
    wymagania: List[str] = field(default_factory=list)
    # Pola przypisywane dynamicznie w trakcie gry przez gracza
    dzien: Optional[str] = None
    godzina_rozpoczecia: Optional[str] = None
    godzina_zakonczenia: Optional[str] = None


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

    def get_grid_rect(self, scroll_x: int, grid_start_x: int, grid_start_y: int, slot_w: int, slot_h: int) -> pygame.Rect:
        x = grid_start_x + self.placed_col * slot_w - scroll_x
        y = grid_start_y + self.placed_row * slot_h
        w = self.zajecie.duration_slots * slot_w
        h = slot_h
        return pygame.Rect(x, y, w, h)

    def get_selectors_rects(self, grid_rect: pygame.Rect, scale: float = 1.0) -> Tuple[pygame.Rect, pygame.Rect]:
        """Zwraca prostokąty przycisków dopasowane do szerokości/długości zajęć: (wybierz prowadzącego, wybierz salę)."""
        dur = max(1, self.zajecie.duration_slots)
        dur_ratio = max(0.55, min(1.25, dur / DEFAULT_DURATION_SLOTS))

        btn_h = max(19, min(max(20, (grid_rect.height - 16) // 3), int(round(22 * scale * min(1.15, max(0.85, dur_ratio))))))
        gap = max(3, int(round(5 * scale)))
        desired_w = int(round(205 * scale * dur_ratio))
        max_allowed_w = max(50, grid_rect.width - 10)
        btn_w = max(44, min(max_allowed_w, desired_w))
        btn_x = grid_rect.centerx - btn_w // 2

        pad_bottom = max(4, int(round(6 * scale)))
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
    ):
        draw_rect = rect.inflate(-4, -4)
        color = self.zajecie.kolor

        pygame.draw.rect(surface, color, draw_rect, border_radius=5)
        pygame.draw.rect(surface, BLACK, draw_rect, 1, border_radius=5)

        if is_selected:
            pygame.draw.rect(surface, (255, 215, 0), draw_rect, 3, border_radius=5)

        text_color = WHITE if not is_dragging else BLACK
        dur = self.zajecie.duration_slots

        if show_selectors:
            avail_title_w = max(24, draw_rect.width - 10)
            title_font = pobierz_czcionke_dla_dlugosci(dur, scale=scale, role="title", max_width=avail_title_w)
            group_font = pobierz_czcionke_dla_dlugosci(dur, scale=scale, role="group", max_width=avail_title_w)

            text_str = przytnij_tekst_do_szerokosci(self.zajecie.przedmiot.nazwa, title_font, avail_title_w)
            top_pad = max(3, int(round(4 * scale)))
            title_h = title_font.get_height()
            title_center = (draw_rect.centerx, draw_rect.top + top_pad + title_h // 2)
            rysuj_tekst_z_obramowaniem(surface, title_font, text_str, text_color, title_center, outline_px=0)



            teacher_btn, room_btn = self.get_selectors_rects(draw_rect, scale=scale)
            btn_font = pobierz_czcionke_dla_dlugosci(dur, scale=scale, role="button", max_width=max(20, teacher_btn.width - 8))
            btn_avail_w = max(16, teacher_btn.width - 8)

            if self.zajecie.nauczyciel is not None:
                raw_t = f"{self.zajecie.nauczyciel.imie_nazwisko} ▼"
            else:
                raw_t = "Wybierz prowadzącego ▼"
            t_label = przytnij_tekst_do_szerokosci(raw_t, btn_font, btn_avail_w)

            if self.zajecie.sala is not None:
                raw_r = f"{self.zajecie.sala.numer} ▼"
            else:
                raw_r = "Wybierz salę ▼"
            r_label = przytnij_tekst_do_szerokosci(raw_r, btn_font, btn_avail_w)

            pygame.draw.rect(surface, DROPDOWN_BTN_BG, teacher_btn, border_radius=4)
            pygame.draw.rect(surface, WHITE, teacher_btn, 1, border_radius=4)
            rysuj_tekst_z_obramowaniem(surface, btn_font, t_label, WHITE, teacher_btn.center, outline_px=0)

            pygame.draw.rect(surface, DROPDOWN_BTN_BG, room_btn, border_radius=4)
            pygame.draw.rect(surface, WHITE, room_btn, 1, border_radius=4)
            rysuj_tekst_z_obramowaniem(surface, btn_font, r_label, WHITE, room_btn.center, outline_px=0)
        else:
            avail_w = max(20, draw_rect.width - 10)
            sidebar_font = pobierz_czcionke_dla_dlugosci(dur, scale=scale, role="title", max_width=avail_w)
            text_str = przytnij_tekst_do_szerokosci(self.zajecie.przedmiot.nazwa, sidebar_font, avail_w)
            rysuj_tekst_z_obramowaniem(surface, sidebar_font, text_str, text_color, draw_rect.center, outline_px=0)

    def draw_sidebar(self, surface, font, is_selected, scroll_y, scale: float = 1.0):
        if self.is_placed and not self.dragging:
            return
        draw_rect = self.rect.copy()
        draw_rect.y -= scroll_y
        self.draw_item(surface, font, draw_rect, is_selected=is_selected, scale=scale)

    def draw_on_grid(
        self,
        surface,
        font,
        scroll_x,
        grid_start_x: int,
        grid_start_y: int,
        slot_w: int,
        slot_h: int,
        small_font=None,
        screen_width=SCREEN_WIDTH,
        scale: float = 1.0,
    ):
        if not self.is_placed or self.dragging:
            return

        rect = self.get_grid_rect(scroll_x, grid_start_x, grid_start_y, slot_w, slot_h)
        if rect.right > grid_start_x and rect.left < screen_width:
            self.draw_item(
                surface,
                font,
                rect,
                show_selectors=True,
                small_font=small_font,
                scale=scale,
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
        pygame.display.set_caption("M.I.R. Planner - Sprint 2")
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

        self.ucieknij_btn_text = self._losuj_tekst_ucieczki()

        # Stany nakładek ("sale", "nauczyciele", "przedmioty", "sylabusy", "instrukcja")
        self.active_overlay: Optional[str] = None
        self.overlay_scroll_y = 0
        self.max_overlay_scroll_y = 0
        self.overlay_close_btn_rect: Optional[pygame.Rect] = None
        self.overlay_box_rect: Optional[pygame.Rect] = None

        # Stan rozwijanej listy ("teacher" lub "room") z przewijaniem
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

        self.scroll_x = 0
        self.max_scroll_x = 0

        self.sidebar_scroll_y = 0
        self.max_sidebar_scroll_y = 0

        self.dragging_grid_scrollbar = False
        self.dragging_sidebar_scrollbar = False
        self.dragging_overlay_scrollbar = False
        self.scroll_drag_offset = 0
        self.mouse_down_pos = (0, 0)

        # Stan easter egga (Konami + Enter -> wyświetlanie przez 2000 ms)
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

        self._aktualizuj_skale_i_fonty()
        self.wczytaj_dane_csv()
        self._aktualizuj_wymiary_ekranu()

    def _aktualizuj_skale_i_fonty(self):
        self.ui_scale = oblicz_skale_ui(self.width, self.height)

        max_needed_sidebar = max(
            BASE_SIDEBAR_WIDTH,
            int(round(12 * BASE_SLOT_WIDTH * self.ui_scale)) + 40,
        )
        self.sidebar_width = max(int(round(BASE_SIDEBAR_WIDTH * self.ui_scale)), max_needed_sidebar)
        self.days_column_width = int(round(BASE_DAYS_COLUMN_WIDTH * self.ui_scale))
        self.grid_start_x = self.sidebar_width + self.days_column_width
        self.grid_start_y = int(round(BASE_GRID_START_Y * self.ui_scale))

        self.slot_width = int(round(BASE_SLOT_WIDTH * self.ui_scale))
        self.slot_height = int(round(BASE_SLOT_HEIGHT * self.ui_scale))
        self.grid_end_padding = int(round(BASE_GRID_END_PADDING * self.ui_scale))

        small_sz = max(14, int(round(14.5 * self.ui_scale)))
        med_sz = max(18, int(round(17.5 * self.ui_scale)))
        large_sz = max(26, int(round(26.0 * self.ui_scale)))

        small_bold = self.ui_scale >= 1.15
        self.font_small = pygame.font.SysFont("Arial", small_sz, bold=small_bold)
        self.font_medium = pygame.font.SysFont("Arial", med_sz, bold=True)
        self.font_large = pygame.font.SysFont("Arial", large_sz, bold=True)

    def _przelicz_pozycje_kafelkow_w_panelu(self):
        step_y = self.slot_height + max(16, int(round(16 * self.ui_scale)))
        start_y = max(100, int(round(100 * self.ui_scale)))
        margin_x = max(10, int(round(10 * self.ui_scale)))

        visible_idx = 0
        for item in self.draggable_items:
            item_w = item.zajecie.duration_slots * self.slot_width
            item_h = self.slot_height
            item_x = max(margin_x, (self.sidebar_width - item_w) // 2)

            if item.is_placed:
                # Nie rezerwujemy pustego miejsca dla kafelka już przeniesionego na plan
                continue

            y_pos = start_y + visible_idx * step_y
            visible_idx += 1

            item.home_rect = pygame.Rect(item_x, y_pos, item_w, item_h)
            if not item.dragging:
                item.rect = item.home_rect.copy()

        # Po zmianie liczby kafelków w panelu przeliczamy też limit przewijania panelu
        if hasattr(self, "height"):
            unplaced_bottoms = [it.home_rect.bottom for it in self.draggable_items if not it.is_placed]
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

        top_btn_start_x = self.sidebar_width + max(16, int(round(20 * self.ui_scale)))
        btn_y = max(14, int(round(20 * self.ui_scale)))
        btn_h = max(36, int(round(40 * self.ui_scale)))
        gap = max(6, int(round(6 * self.ui_scale)))

        w_sale = int(round(62 * self.ui_scale))
        w_naucz = int(round(104 * self.ui_scale))
        w_przedm = int(round(96 * self.ui_scale))
        w_syl = int(round(90 * self.ui_scale))
        w_inst = int(round(92 * self.ui_scale))

        self.btn_sale_rect = pygame.Rect(top_btn_start_x, btn_y, w_sale, btn_h)
        self.btn_nauczyciele_rect = pygame.Rect(self.btn_sale_rect.right + gap, btn_y, w_naucz, btn_h)
        self.btn_przedmioty_rect = pygame.Rect(self.btn_nauczyciele_rect.right + gap, btn_y, w_przedm, btn_h)
        self.btn_sylabusy_rect = pygame.Rect(self.btn_przedmioty_rect.right + gap, btn_y, w_syl, btn_h)
        self.btn_instrukcja_rect = pygame.Rect(self.btn_sylabusy_rect.right + gap, btn_y, w_inst, btn_h)

        w_ucieknij = int(round(160 * self.ui_scale))
        w_reset = int(round(124 * self.ui_scale))
        right_margin = max(14, int(round(18 * self.ui_scale)))

        self.btn_ucieknij_rect = pygame.Rect(self.width - w_ucieknij - right_margin, btn_y, w_ucieknij, btn_h)
        self.reset_btn_rect = pygame.Rect(self.btn_ucieknij_rect.left - w_reset - gap * 2, btn_y, w_reset, btn_h)

        self.max_scroll_x = max(
            0, (TOTAL_SLOTS * self.slot_width) + self.grid_end_padding - (self.width - self.grid_start_x)
        )
        self.scroll_x = max(0, min(self.scroll_x, self.max_scroll_x))

        if self.draggable_items:
            max_y = max(item.home_rect.bottom for item in self.draggable_items)
            self.max_sidebar_scroll_y = max(0, max_y - self.height + 50)
        else:
            self.max_sidebar_scroll_y = 0
        self.sidebar_scroll_y = max(0, min(self.sidebar_scroll_y, self.max_sidebar_scroll_y))

    def _split_list_field(self, raw_val: Optional[str]) -> List[str]:
        if not raw_val:
            return []
        sep = "|" if "|" in raw_val else ","
        return [part.strip() for part in raw_val.split(sep) if part.strip()]

    def wczytaj_dane_csv(self):
        if os.path.exists("sale.csv"):
            with open("sale.csv", mode="r", encoding="utf-8") as f:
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

        if os.path.exists("nauczyciele.csv"):
            with open("nauczyciele.csv", mode="r", encoding="utf-8") as f:
                for row in csv.DictReader(f, delimiter=";"):
                    specs = self._split_list_field(row.get("specjalizacje"))
                    self.nauczyciele.append(
                        Nauczyciel(imie_nazwisko=row["imie_nazwisko"].strip(), specjalizacje=specs)
                    )

        if os.path.exists("wymaganezajeciadlagrupy.csv"):
            with open("wymaganezajeciadlagrupy.csv", mode="r", encoding="utf-8") as f:
                for row in csv.DictReader(f, delimiter=";"):
                    grupa = (row.get("grupa") or "").strip()
                    try:
                        liczebnosc = int(row.get("liczebnosc", 20) or 20)
                    except ValueError:
                        liczebnosc = 20
                    wymagane = self._split_list_field(row.get("wymagane_przedmioty"))
                    if grupa:
                        self.grupy_dict[grupa] = GrupaStudencka(nazwa=grupa, liczebnosc=liczebnosc)
                        self.wymagane_po_grupie[grupa] = {
                            "liczebnosc": liczebnosc,
                            "przedmioty": wymagane,
                        }

        if os.path.exists("sylabusy.csv"):
            with open("sylabusy.csv", mode="r", encoding="utf-8") as f:
                for row in csv.DictReader(f, delimiter=";"):
                    nazwa_p = (row.get("przedmiot") or "").strip()
                    opis = (row.get("opis") or "").strip()
                    wypos = self._split_list_field(row.get("wymagane_wyposazenie"))
                    if nazwa_p:
                        self.sylabusy_dict[nazwa_p] = {
                            "opis": opis,
                            "wymagane_wyposazenie": wypos,
                        }

        if os.path.exists("zajecia.csv"):
            with open("zajecia.csv", mode="r", encoding="utf-8") as f:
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
                    if not nauczyciel_obj:
                        nauczyciel_obj = Nauczyciel(nazwa_nauczyciela, [nazwa_przedmiotu])
                        self.nauczyciele.append(nauczyciel_obj)
                    elif not nauczyciel_obj.czy_prowadzi(przedmiot_obj):
                        nauczyciel_obj.specjalizacje.append(nazwa_przedmiotu)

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

                    zajecie = Zajecie(
                        przedmiot=przedmiot_obj,
                        nauczyciel=None,
                        sala=None,
                        duration_slots=duration_slots,
                        kolor=kolor_obj,
                        wymagania=wymagania,
                    )

                    item_w = duration_slots * self.slot_width
                    item_x = max(10, (self.sidebar_width - item_w) // 2)
                    item = DraggableItem(zajecie, item_x, 100, item_w, self.slot_height)
                    self.draggable_items.append(item)

        self._przelicz_pozycje_kafelkow_w_panelu()
        if self.draggable_items:
            max_y = max(item.home_rect.bottom for item in self.draggable_items)
            self.max_sidebar_scroll_y = max(0, max_y - self.height + 50)

    def _pobierz_uprawnionych_nauczycieli(self, przedmiot: Przedmiot) -> List[Nauczyciel]:
        return [n for n in self.nauczyciele if n.czy_prowadzi(przedmiot)]

    def _otworz_dropdown(self, item: DraggableItem, kind: str):
        if kind == "teacher":
            options = self._pobierz_uprawnionych_nauczycieli(item.zajecie.przedmiot)
            if not options:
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

    def reset_plan(self):
        self._zamknij_dropdown()
        for item in self.draggable_items:
            item.zdejmij_z_planu()
        self._przelicz_pozycje_kafelkow_w_panelu()
        self.ucieknij_btn_text = self._losuj_tekst_ucieczki()

        self.selected_item = None
        self.dragged_item = None

    def can_place(self, target_col: int, target_row: int, duration: int, ignore_item: Optional[DraggableItem] = None) -> bool:
        if target_row < 0 or target_row >= len(DAYS):
            return False
        if target_col < 0 or target_col + duration > TOTAL_SLOTS:
            return False

        target_start = target_col
        target_end = target_col + duration

        for item in self.draggable_items:
            if item.is_placed and item != ignore_item:
                if item.placed_row == target_row:
                    item_start = item.placed_col
                    item_end = item.placed_col + item.zajecie.duration_slots

                    if max(item_start, target_start) < min(item_end, target_end):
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

    # --- POMOCNICZE METODY DO PASKÓW PRZEWIJANIA ---
    def get_grid_scrollbar_rect(self):
        if self.max_scroll_x <= 0:
            return None
        bar_width = self.width - self.grid_start_x - 20
        bar_y = self.height - 20
        handle_width = max(40, bar_width * (bar_width / (bar_width + self.max_scroll_x)))
        handle_x = self.grid_start_x + (self.scroll_x / self.max_scroll_x) * (bar_width - handle_width)
        return pygame.Rect(handle_x, bar_y, handle_width, 12)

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

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.VIDEORESIZE:
                self._aktualizuj_wymiary_ekranu()

            elif event.type == pygame.MOUSEWHEEL:
                if self.active_overlay is not None:
                    self.overlay_scroll_y -= event.y * 35
                    self.overlay_scroll_y = max(0, min(self.overlay_scroll_y, self.max_overlay_scroll_y))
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
                        self.scroll_x -= event.y * 60
                        self.scroll_x = max(0, min(self.scroll_x, self.max_scroll_x))

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()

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

                    # Obsługa otwartej listy rozwijanej (prowadzący lub sala)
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

                    if self.reset_btn_rect.collidepoint(mouse_pos):
                        self.reset_plan()
                        continue
                    if self.btn_ucieknij_rect.collidepoint(mouse_pos):
                        pygame.quit()
                        sys.exit()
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
                        self.scroll_drag_offset = mouse_pos[0] - grid_handle.x
                        continue

                    side_handle = self.get_sidebar_scrollbar_rect()
                    if side_handle and side_handle.collidepoint(mouse_pos):
                        self.dragging_sidebar_scrollbar = True
                        self.scroll_drag_offset = mouse_pos[1] - side_handle.y
                        continue

                    if mouse_pos[0] < self.sidebar_width:
                        for item in reversed(self.draggable_items):
                            test_rect = item.rect.copy()
                            test_rect.y -= self.sidebar_scroll_y

                            if test_rect.collidepoint(mouse_pos) and not item.is_placed:
                                self.selected_item = None
                                self.dragged_item = item
                                item.dragging = False
                                self.mouse_down_pos = mouse_pos
                                item.offset_x = test_rect.x - mouse_pos[0]
                                item.offset_y = test_rect.y - mouse_pos[1]
                                break

                    elif mouse_pos[0] >= self.grid_start_x and mouse_pos[1] >= self.grid_start_y:
                        for item in reversed(self.draggable_items):
                            if item.is_placed:
                                rect = item.get_grid_rect(
                                    self.scroll_x,
                                    self.grid_start_x,
                                    self.grid_start_y,
                                    self.slot_width,
                                    self.slot_height,
                                )
                                if rect.collidepoint(mouse_pos):
                                    draw_rect = rect.inflate(-4, -4)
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
                        clicked_any = False
                        for item in reversed(self.draggable_items):
                            test_rect = item.rect.copy()
                            test_rect.y -= self.sidebar_scroll_y
                            if test_rect.collidepoint(mouse_pos) and not item.is_placed:
                                if self.selected_item == item:
                                    self.selected_item = None
                                else:
                                    self.selected_item = item
                                clicked_any = True
                                break
                        if not clicked_any:
                            self.selected_item = None

                    elif mouse_pos[0] >= self.grid_start_x and mouse_pos[1] >= self.grid_start_y:
                        if self.selected_item and not self.selected_item.is_placed:
                            target_col = int((mouse_pos[0] - self.grid_start_x + self.scroll_x) // self.slot_width)
                            target_row = int((mouse_pos[1] - self.grid_start_y) // self.slot_height)

                            if self.can_place(target_col, target_row, self.selected_item.zajecie.duration_slots):
                                self.selected_item.ustaw_na_planie(target_col, target_row)
                                self._przelicz_pozycje_kafelkow_w_panelu()
                                self.selected_item.rect = self.selected_item.home_rect.copy()
                                self.selected_item = None
                                self.dragged_item = None
                        else:
                            for item in reversed(self.draggable_items):
                                if item.is_placed:
                                    rect = item.get_grid_rect(
                                        self.scroll_x,
                                        self.grid_start_x,
                                        self.grid_start_y,
                                        self.slot_width,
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
                            elif mouse_pos[0] >= self.grid_start_x and mouse_pos[1] >= self.grid_start_y:
                                target_col = round((self.dragged_item.rect.x - self.grid_start_x + self.scroll_x) / self.slot_width)
                                target_row = round((self.dragged_item.rect.y - self.grid_start_y) / self.slot_height)

                                if self.can_place(
                                    target_col,
                                    target_row,
                                    self.dragged_item.zajecie.duration_slots,
                                    ignore_item=self.dragged_item,
                                ):
                                    self.dragged_item.ustaw_na_planie(target_col, target_row)
                                    self._przelicz_pozycje_kafelkow_w_panelu()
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
                    bar_width = self.width - self.grid_start_x - 20
                    handle = self.get_grid_scrollbar_rect()
                    if handle:
                        new_x = mouse_pos[0] - self.scroll_drag_offset - self.grid_start_x
                        max_handle_x = bar_width - handle.width
                        if max_handle_x > 0:
                            ratio = max(0, min(1, new_x / max_handle_x))
                            self.scroll_x = ratio * self.max_scroll_x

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
                            if self.dragged_item in self.draggable_items:
                                self.draggable_items.remove(self.dragged_item)
                                self.draggable_items.append(self.dragged_item)

                    if self.dragged_item.dragging:
                        self.dragged_item.rect.x = mouse_pos[0] + self.dragged_item.offset_x
                        self.dragged_item.rect.y = mouse_pos[1] + self.dragged_item.offset_y

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.konami_index = 0
                    if self.open_dropdown_item is not None:
                        self._zamknij_dropdown()
                    elif self.active_overlay is not None:
                        self.active_overlay = None
                        self.overlay_scroll_y = 0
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
        if self.max_sidebar_scroll_y > 0:
            bar_x = self.sidebar_width - 15
            bar_height = self.height - 100
            bar_y = 80

            pygame.draw.rect(self.screen, SCROLLBAR_BG, (bar_x, bar_y, 10, bar_height), border_radius=5)

            handle = self.get_sidebar_scrollbar_rect()
            if handle:
                color = SCROLLBAR_ACTIVE if self.dragging_sidebar_scrollbar else SCROLLBAR_COLOR
                pygame.draw.rect(self.screen, color, handle, border_radius=5)

    def draw_grid_scrollbar(self):
        if self.max_scroll_x > 0:
            bar_width = self.width - self.grid_start_x - 20
            bar_y = self.height - 20

            pygame.draw.rect(self.screen, SCROLLBAR_BG, (self.grid_start_x, bar_y, bar_width, 12), border_radius=6)

            handle = self.get_grid_scrollbar_rect()
            if handle:
                color = SCROLLBAR_ACTIVE if self.dragging_grid_scrollbar else SCROLLBAR_COLOR
                pygame.draw.rect(self.screen, color, handle, border_radius=6)

    def draw_grid(self):
        for row_idx in range(len(DAYS)):
            pygame.draw.rect(
                self.screen,
                WHITE,
                (
                    self.grid_start_x,
                    self.grid_start_y + row_idx * self.slot_height,
                    TOTAL_SLOTS * self.slot_width,
                    self.slot_height,
                ),
            )

        for i in range(TOTAL_SLOTS + 1):
            x = self.grid_start_x + i * self.slot_width - self.scroll_x
            if self.grid_start_x <= x <= self.width:
                if i % SLOTS_PER_HOUR == 0:
                    pygame.draw.line(
                        self.screen,
                        DARK_GRAY,
                        (x, self.grid_start_y),
                        (x, self.grid_start_y + len(DAYS) * self.slot_height),
                        2,
                    )
                    hour = START_HOUR + (i // SLOTS_PER_HOUR)
                    text = self.font_small.render(f"{hour:02d}:00", True, BLACK)
                    text_rect = text.get_rect(midleft=(x + 5, self.grid_start_y - max(15, int(round(15 * self.ui_scale)))))
                    self.screen.blit(text, text_rect)
                else:
                    pygame.draw.line(
                        self.screen,
                        LIGHT_GRAY,
                        (x, self.grid_start_y),
                        (x, self.grid_start_y + len(DAYS) * self.slot_height),
                        1,
                    )

        for i in range(len(DAYS) + 1):
            y = self.grid_start_y + i * self.slot_height
            pygame.draw.line(self.screen, DARK_GRAY, (self.grid_start_x, y), (self.width, y), 2)

    def _draw_top_button(self, rect: pygame.Rect, label: str, bg_color: tuple, hover_color: tuple, mouse_pos: tuple):
        color = hover_color if rect.collidepoint(mouse_pos) else bg_color
        pygame.draw.rect(self.screen, color, rect, border_radius=5)
        pygame.draw.rect(self.screen, BLACK, rect, 1, border_radius=5)
        txt = self.font_medium.render(label, True, BTN_TEXT)
        self.screen.blit(txt, txt.get_rect(center=rect.center))

    def draw_top_bar(self):
        mouse_pos = pygame.mouse.get_pos()

        self._draw_top_button(self.btn_sale_rect, "Sale", BTN_INFO_BG, BTN_INFO_HOVER, mouse_pos)
        self._draw_top_button(self.btn_nauczyciele_rect, "Nauczyciele", BTN_INFO_BG, BTN_INFO_HOVER, mouse_pos)
        self._draw_top_button(self.btn_przedmioty_rect, "Przedmioty", BTN_INFO_BG, BTN_INFO_HOVER, mouse_pos)
        self._draw_top_button(self.btn_sylabusy_rect, "Sylabusy", BTN_INFO_BG, BTN_INFO_HOVER, mouse_pos)
        self._draw_top_button(self.btn_instrukcja_rect, "Instrukcja", BTN_GUIDE_BG, BTN_GUIDE_HOVER, mouse_pos)
        self._draw_top_button(self.reset_btn_rect, "Resetuj plan", BTN_RESET_BG, BTN_RESET_HOVER, mouse_pos)
        self._draw_top_button(self.btn_ucieknij_rect, self.ucieknij_btn_text, BTN_RESET_BG, BTN_RESET_HOVER, mouse_pos)

    def draw_dropdown_menu(self):
        """Rysuje przewijalną listę rozwijaną wyboru prowadzącego lub sali dla kafelka na planie."""
        if self.open_dropdown_item is None or not self.open_dropdown_item.is_placed:
            self.dropdown_menu_rect = None
            return

        grid_rect = self.open_dropdown_item.get_grid_rect(
            self.scroll_x,
            self.grid_start_x,
            self.grid_start_y,
            self.slot_width,
            self.slot_height,
        ).inflate(-4, -4)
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

        menu_rect = pygame.Rect(menu_x, menu_y, menu_w, menu_h)
        self.dropdown_menu_rect = menu_rect
        pygame.draw.rect(self.screen, DROPDOWN_BG, menu_rect, border_radius=4)
        pygame.draw.rect(self.screen, BLACK, menu_rect, 2, border_radius=4)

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
                pygame.draw.rect(self.screen, DROPDOWN_HOVER, opt_rect)
            elif is_current:
                pygame.draw.rect(self.screen, LIGHT_BLUE, opt_rect)

            if idx > 0:
                pygame.draw.line(
                    self.screen, GRAY, (menu_x + 4, opt_rect.top), (menu_x + content_w - 4, opt_rect.top), 1
                )

            prefix = "✓ " if is_current else "  "
            label = f"{prefix}{text_val}"
            max_lbl = max(24, int(38 * self.ui_scale))
            if len(label) > max_lbl:
                label = label[: max(1, max_lbl - 3)] + "..."
            txt = self.font_small.render(label, True, BLACK)
            self.screen.blit(txt, txt.get_rect(midleft=(opt_rect.x + 8, opt_rect.centery)))

        # Pasek przewijania wewnątrz listy rozwijanej (jeśli opcji > dropdown_max_visible)
        if has_scrollbar:
            sb_x = menu_x + menu_w - 10
            sb_y = menu_y + 4
            sb_h = menu_h - 8
            pygame.draw.rect(self.screen, SCROLLBAR_BG, (sb_x, sb_y, 6, sb_h), border_radius=3)
            handle_h = max(16, int(sb_h * (visible_count / total_opts)))
            handle_y = sb_y + int((self.dropdown_scroll_offset / max_offset) * (sb_h - handle_h))
            pygame.draw.rect(self.screen, SCROLLBAR_COLOR, (sb_x, handle_y, 6, handle_h), border_radius=3)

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
            # Zachowaj wcięcie przy kolejnych zawiniętych liniach
            leading_spaces = len(text) - len(text.lstrip(" "))
            indent = " " * min(leading_spaces + 2, 8) if leading_spaces > 0 else "  "
            parts = zawin_tekst(text, font_use, max(60, max_text_width))
            for idx, part in enumerate(parts):
                line_val = part if idx == 0 else f"{indent}{part.lstrip()}"
                wrapped_out.append((line_val, is_header))
        return wrapped_out

    def _build_overlay_content(self) -> Tuple[str, List[Tuple[str, bool]]]:
        """Zwraca (tytuł_okna, lista_krotek(linia_tekstu, czy_nagłówek)) zawiniętych do szerokości okienka."""
        box_width = 780
        # Bezpieczny margines przed scrollbar-em (sb_x = box_x + box_width - 18) i prawą krawędzią
        max_text_w = box_width - 68

        med_sz = max(18, int(round(17.5 * self.ui_scale)))
        small_sz = max(14, int(round(14.5 * self.ui_scale)))
        header_font = pygame.font.SysFont("Arial", max(11, med_sz - 2), bold=False)
        body_font = pygame.font.SysFont("Arial", max(10, small_sz - 2), bold=False)

        if self.active_overlay == "sale":
            raw_lines: List[Tuple[str, bool]] = []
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
                    wymagane = dane.get("przedmioty", [])
                    raw_lines.append((f"Grupa: {grupa} (liczba osób: {liczebnosc})", True))
                    for nazwa_p in wymagane:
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
            nazwy_przedmiotow = list(self.przedmioty_dict.keys())
            if not nazwy_przedmiotow:
                nazwy_przedmiotow = list(self.sylabusy_dict.keys())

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

    def draw_overlay(self):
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

        pygame.draw.rect(self.screen, WHITE, box_rect, border_radius=10)
        pygame.draw.rect(self.screen, BLACK, box_rect, 2, border_radius=10)

        large_sz = max(26, int(round(26.0 * self.ui_scale)))
        med_sz = max(18, int(round(17.5 * self.ui_scale)))
        small_sz = max(14, int(round(14.5 * self.ui_scale)))

        overlay_title_font = pygame.font.SysFont("Arial", max(12, large_sz - 2), bold=True)
        overlay_header_font = pygame.font.SysFont("Arial", max(11, med_sz - 2), bold=False)
        overlay_body_font = pygame.font.SysFont("Arial", max(10, small_sz - 2), bold=False)

        title_surf = overlay_title_font.render(title, True, BLACK)
        self.screen.blit(title_surf, (box_x + 24, box_y + 18))
        pygame.draw.line(self.screen, GRAY, (box_x + 15, box_y + 58), (box_x + box_width - 15, box_y + 58), 2)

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
                text_surf = font_to_use.render(line_text, True, BLACK)
                self.screen.blit(text_surf, (box_x + 24, y_offset))
            y_offset += line_height

        self.screen.set_clip(None)

        if self.max_overlay_scroll_y > 0:
            sb_x = box_x + box_width - 18
            sb_y = box_y + 68
            sb_h = visible_height
            pygame.draw.rect(self.screen, SCROLLBAR_BG, (sb_x, sb_y, 8, sb_h), border_radius=4)
            handle = self.get_overlay_scrollbar_rect()
            if handle:
                sb_col = SCROLLBAR_ACTIVE if self.dragging_overlay_scrollbar else SCROLLBAR_COLOR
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
        btn_bg = BTN_RESET_HOVER if close_btn_rect.collidepoint(mouse_pos) else BTN_RESET_BG
        pygame.draw.rect(self.screen, btn_bg, close_btn_rect, border_radius=5)
        pygame.draw.rect(self.screen, BLACK, close_btn_rect, 1, border_radius=5)
        btn_txt = self.font_small.render("Zamknij", True, BTN_TEXT)
        self.screen.blit(btn_txt, btn_txt.get_rect(center=close_btn_rect.center))

        hint = "Kółko myszy: przewijaj  |  Kliknij poza oknem, 'Zamknij' lub ESC aby zamknąć"
        small_sz_hint = max(14, int(round(14.5 * self.ui_scale)))
        overlay_hint_font = pygame.font.SysFont("Arial", max(10, small_sz_hint - 2), bold=False)
        close_surf = overlay_hint_font.render(hint, True, DARK_GRAY)
        self.screen.blit(close_surf, (box_x + 24, box_y + box_height - 28))

    def draw_ui(self):
        self.screen.fill(BG_COLOR)

        # --- LEWY PANEL ---
        pygame.draw.rect(self.screen, (230, 235, 240), (0, 0, self.sidebar_width, self.height))
        pygame.draw.line(self.screen, DARK_GRAY, (self.sidebar_width, 0), (self.sidebar_width, self.height), 2)

        title = self.font_large.render("M.I.R. Planner", True, BLACK)
        self.screen.blit(title, (20, 20))
        panel_title = self.font_medium.render("Dostępne zajęcia:", True, BLACK)
        panel_y = max(70, int(round(70 * self.ui_scale)))
        self.screen.blit(panel_title, (20, panel_y))

        clip_top = max(80, panel_y + self.font_medium.get_height() + 6)
        sidebar_clip_rect = pygame.Rect(0, clip_top, self.sidebar_width, self.height - clip_top)
        self.screen.set_clip(sidebar_clip_rect)

        for item in self.draggable_items:
            if not item.is_placed or item.dragging:
                if item.rect.x < self.sidebar_width and not item.dragging:
                    item.draw_sidebar(
                        self.screen,
                        self.font_small,
                        is_selected=(item == self.selected_item),
                        scroll_y=self.sidebar_scroll_y,
                        scale=self.ui_scale,
                    )

        self.screen.set_clip(None)
        self.draw_sidebar_scrollbar()

        # --- KOLUMNA DNI ---
        pygame.draw.rect(self.screen, (240, 240, 240), (self.sidebar_width, 0, self.days_column_width, self.height))
        pygame.draw.line(self.screen, DARK_GRAY, (self.grid_start_x, 0), (self.grid_start_x, self.height), 2)

        for row_idx, day in enumerate(DAYS):
            day_rect = pygame.Rect(
                self.sidebar_width,
                self.grid_start_y + row_idx * self.slot_height,
                self.days_column_width,
                self.slot_height,
            )
            pygame.draw.rect(self.screen, (225, 230, 235), day_rect)
            pygame.draw.rect(self.screen, DARK_GRAY, day_rect, 1)

            x = self.sidebar_width + self.days_column_width // 2
            y = self.grid_start_y + row_idx * self.slot_height + self.slot_height // 2
            text = self.font_medium.render(day, True, BLACK)
            text_rect = text.get_rect(center=(x, y))
            self.screen.blit(text, text_rect)

        # --- GÓRNA BELKA ---
        self.draw_top_bar()

        # --- OBSZAR SIATKI ---
        grid_clip_rect = pygame.Rect(self.grid_start_x, 0, self.width - self.grid_start_x, self.height)
        self.screen.set_clip(grid_clip_rect)

        self.draw_grid()

        for item in self.draggable_items:
            item.draw_on_grid(
                self.screen,
                self.font_small,
                self.scroll_x,
                self.grid_start_x,
                self.grid_start_y,
                self.slot_width,
                self.slot_height,
                small_font=self.font_small,
                screen_width=self.width,
                scale=self.ui_scale,
            )

        if self.selected_item and not self.selected_item.dragging and not self.selected_item.is_placed:
            mouse_pos = pygame.mouse.get_pos()
            if mouse_pos[0] >= self.grid_start_x and mouse_pos[1] >= self.grid_start_y:
                target_col = int((mouse_pos[0] - self.grid_start_x + self.scroll_x) // self.slot_width)
                target_row = int((mouse_pos[1] - self.grid_start_y) // self.slot_height)

                is_valid = self.can_place(target_col, target_row, self.selected_item.zajecie.duration_slots)

                x = self.grid_start_x + target_col * self.slot_width - self.scroll_x
                y = self.grid_start_y + target_row * self.slot_height
                w = self.selected_item.zajecie.duration_slots * self.slot_width
                h = self.slot_height
                preview_rect = pygame.Rect(x, y, w, h)

                if preview_rect.right > self.grid_start_x and preview_rect.left < self.width:
                    if is_valid:
                        pygame.draw.rect(self.screen, (150, 255, 150), preview_rect, border_radius=5)
                        pygame.draw.rect(self.screen, (0, 200, 0), preview_rect, 2, border_radius=5)
                    else:
                        pygame.draw.rect(self.screen, (255, 150, 150), preview_rect, border_radius=5)
                        pygame.draw.rect(self.screen, (255, 0, 0), preview_rect, 2, border_radius=5)

        self.screen.set_clip(None)

        if self.dragged_item and self.dragged_item.dragging:
            self.dragged_item.draw_item(
                self.screen,
                self.font_small,
                self.dragged_item.rect,
                is_dragging=True,
                scale=self.ui_scale,
            )

        self.draw_grid_scrollbar()

        # Rozwijana lista wyboru prowadzącego lub sali
        self.draw_dropdown_menu()

        # --- OKIENKA (OVERLAYS) ---
        if self.active_overlay is not None:
            self.draw_overlay()

        # --- EASTER EGG (2 SEKUNDY) ---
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
