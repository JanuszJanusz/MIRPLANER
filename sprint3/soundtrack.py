"""Opcjonalna muzyka w tle. Brak urządzenia audio nie blokuje gry."""
from pathlib import Path
import pygame as pg

TRACK = Path(__file__).resolve().parent / 'audio' / 'neon_overdrive.ogg'

class Soundtrack:
    def __init__(self):
        self.volume = 0.55
        self.muted = False
        self.available = False
        self.notice_until = 0

    def start(self):
        try:
            if not pg.mixer.get_init():
                pg.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
            pg.mixer.music.load(str(TRACK))
            pg.mixer.music.set_volume(self.volume)
            pg.mixer.music.play(loops=-1, fade_ms=650)
            self.available = True
        except (pg.error, OSError):
            self.available = False

    def handle(self, event):
        if event.type != pg.KEYDOWN or event.key not in (pg.K_F6, pg.K_F7, pg.K_F8):
            return False
        if event.key == pg.K_F6:
            self.muted = not self.muted
        else:
            self.volume = round(max(0, min(1, self.volume + (0.1 if event.key == pg.K_F8 else -0.1))), 2)
            self.muted = False
        if self.available:
            try:
                pg.mixer.music.set_volume(0 if self.muted else self.volume)
            except pg.error:
                self.available = False
        self.notice_until = pg.time.get_ticks() + 1800
        return True

    def label(self):
        if not self.available:
            return 'MUZYKA NIEDOSTĘPNA'
        return 'MUZYKA WYCISZONA' if self.muted else f'MUZYKA  {round(self.volume*100)}%'

    def draw(self, game):
        import visual_ui as ui
        t = game.current_theme
        q = min(game.width/1280, game.height/720)
        if game.screen_state == 'menu':
            # Górny prawy narożnik jest wolny, poza przyciskiem wyboru motywu.
            ui.text(game.screen, self.label()+'  •  F6 wycisz  /  F7 −  /  F8 +',
                    13*q, t['text_muted'], (game.width-int(30*q), int(28*q)), False, 'topright', int(game.width*.51))
        elif pg.time.get_ticks() < self.notice_until:
            w, h = int(300*q), int(46*q)
            r = pg.Rect((game.width-w)//2, int(game.height*.14), w, h)
            ui.panel(game.screen, r, t['panel_bg'], t['menu_subtitle'], 10)
            ui.text(game.screen, self.label(), 16*q, t['text_primary'], r.center, True, 'center', r.width-16)
