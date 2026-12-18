"""Regresja logiki i danych. Bez Pygame działa minimalny zastępnik Rect;
pełny test renderowania jest wykonywany wyłącznie z prawdziwym Pygame.
Uruchom: python -m unittest -v test_sprint3
"""
import os
import sys
import types
import unittest
import tempfile
from pathlib import Path

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
try:
    import pygame
    REAL_PYGAME=True
except ModuleNotFoundError:
    REAL_PYGAME=False
    class Rect:
        def __init__(self,x,y,w,h):self.x,self.y,self.width,self.height=map(int,(x,y,w,h))
        left=property(lambda s:s.x);top=property(lambda s:s.y)
        right=property(lambda s:s.x+s.width);bottom=property(lambda s:s.y+s.height)
        def copy(self):return Rect(self.x,self.y,self.width,self.height)
        def inflate(self,w,h):return Rect(self.x-w//2,self.y-h//2,self.width+w,self.height+h)
        def collidepoint(self,p):return self.left<=p[0]<self.right and self.top<=p[1]<self.bottom
    pygame=types.ModuleType('pygame');pygame.Rect=Rect;pygame.Surface=object;pygame.font=types.SimpleNamespace(Font=object);pygame.event=types.SimpleNamespace(Event=object)
    sys.modules['pygame']=pygame
import main as game
import mod_manager as mods

LEVEL_COUNTS={'akademiastartu':4,'tydzienplanisty':17,'pierwszysemestr':31,'testowy':44,'wysokiestawki':84,'koszmarplanisty':116}
GROUP_COUNTS=dict(zip(LEVEL_COUNTS,(1,2,3,4,6,8)))

def logic_game(folder):
    g=game.PlannerGame.__new__(game.PlannerGame)
    g.current_level_dir=str(folder);g.current_theme=dict(game.DOMYSLNY_MOTYW)
    for key in ('sale','nauczyciele','draggable_items','view_options'):setattr(g,key,[])
    for key in ('przedmioty_dict','grupy_dict','wymagane_po_grupie','sylabusy_dict','plany_nauczycieli','zapamietane_widoki'):setattr(g,key,{})
    g.sidebar_width=350;g.slot_width=150;g.slot_height=18;g.ui_scale=1.05;g.height=720;g.sidebar_scroll_y=0;g.scroll_y=0;g.view_mode='Plan grupy';g.grid_start_x=420;g.grid_start_y=104;g.day_col_width=160;g.grid_total_width=800;g.grid_visible_height=550;g.max_scroll_y=314;g.selected_item=None;g.dragged_item=None
    g.wczytaj_dane_csv();return g

class FullWeekTests(unittest.TestCase):
    def test_full_week_fits(self):
        from unittest.mock import patch
        fake_font=types.SimpleNamespace(size=lambda label:(180,24))
        for w,h in ((1280,720),(1366,768),(1920,1080),(2560,1440),(3840,2160)):
            g=game.PlannerGame.__new__(game.PlannerGame);g.width=w;g.height=h
            with patch.object(game.ui,'game_font',return_value=fake_font):
                g._aktualizuj_skale_i_fonty()
            self.assertEqual(g.grid_visible_height,48*g.slot_height)
            self.assertLess(g.grid_start_y+g.grid_visible_height+40,h)
            item=logic_game(mods.LEVELS/'akademiastartu').draggable_items[0]
            item.zajecie.duration_slots=3
            r=pygame.Rect(0,0,g.day_col_width,3*g.slot_height).inflate(-4,-3)
            a,b=item.get_selectors_rects(r,g.ui_scale)
            for btn in (a,b):
                self.assertTrue(r.top<=btn.top<btn.bottom<=r.bottom)
            self.assertGreater(a.top-r.top, 8)

class CalendarLayoutTests(unittest.TestCase):
    def test_calendar_edges_and_footer_clearance(self):
        from unittest.mock import patch
        for w,h in ((1280,720),(1366,768),(1920,1080),(2560,1440),(3840,2160)):
            g=logic_game(mods.LEVELS/'akademiastartu')
            g.width=w;g.height=h;g.aktywna_grupa=None
            g.screen=types.SimpleNamespace(get_size=lambda:(w,h))
            fake_font=types.SimpleNamespace(size=lambda label:(180,24))
            with patch.object(game.ui,'game_font',return_value=fake_font):
                g._aktualizuj_wymiary_ekranu()
            right=g.grid_start_x+g.grid_total_width
            bottom=g.grid_start_y+g.grid_visible_height
            self.assertEqual(g.btn_powrot_rect.right,right)
            self.assertEqual(g.btn_przeslij_do_oceny_rect.right,right)
            self.assertLess(right,w)
            self.assertGreaterEqual(g.btn_przeslij_do_oceny_rect.top-bottom,22)
            self.assertEqual(g.max_scroll_y,0)
            buttons=[g.btn_sale_rect,g.btn_nauczyciele_rect,g.btn_przedmioty_rect,g.btn_sylabusy_rect,g.btn_instrukcja_rect,g.reset_btn_rect,g.btn_powrot_rect]
            for a,b in zip(buttons,buttons[1:]):self.assertLessEqual(a.right,b.left)

class DataTests(unittest.TestCase):
    def test_new_levels_discovered_and_loaded(self):
        scanner=game.PlannerGame.__new__(game.PlannerGame)
        found={x['folder_name'] for x in scanner._skanuj_poziomy()}
        self.assertTrue(set(LEVEL_COUNTS).issubset(found))
        for name,count in LEVEL_COUNTS.items():
            with self.subTest(level=name):
                folder=mods.LEVELS/name
                self.assertEqual(mods.validate_level(name,*mods.load_level(folder)),[])
                g=logic_game(folder);self.assertEqual(len(g.draggable_items),count)
                self.assertEqual(len(g.grupy_dict),GROUP_COUNTS[name])
                for name_,group in g.wymagane_po_grupie.items():
                    self.assertTrue(set(group['przedmioty']).issubset({i.zajecie.przedmiot.nazwa for i in g.draggable_items if i.zajecie.dotyczy_grupy(name_)}))
    def test_old_levels_still_load(self):
        for name in ('testowy','pierwszysemestr','koszmarplanisty'):
            with self.subTest(level=name):self.assertGreater(len(logic_game(mods.LEVELS/name).draggable_items),0)
    def test_feasible_schedules(self):
        # Construct a witness with no overlaps at all, correct equipment, teachers and breaks.
        for name in ('akademiastartu',):
            with self.subTest(level=name):
                folder=mods.LEVELS/name;g=logic_game(folder)
                _,_,sources=mods.load_level(folder);rows=mods.parse_table('zajecia.csv',sources['zajecia.csv'])
                occupied={d:[] for d in range(5)}
                for item in g.draggable_items:
                    z=item.zajecie;r=next(r for r in rows if r['przedmiot']==z.przedmiot.nazwa and set(z.nazwy_grup()).issubset(set(mods.split_list(r['grupa']))))
                    z.nauczyciel=next(t for t in g.nauczyciele if t.imie_nazwisko==r['nauczyciel']);z.sala=next(s for s in g.sale if s.numer==r['sala'])
                    self.assertTrue(z.nauczyciel.czy_prowadzi(z.przedmiot));self.assertTrue(all(z.sala.posiada_wyposazenie(e) for e in z.wymagania));self.assertGreaterEqual(z.sala.pojemnosc,sum(x.liczebnosc for x in z.grupy))
                    placed=False
                    for day in range(5):
                        for slot in range(4,37-z.duration_slots):
                            end=slot+z.duration_slots
                            if any(max(a,slot)<min(b,end+1) for a,b in occupied[day]):continue
                            if g.nauczyciel_ma_aktywnosc_w_czasie(z.nauczyciel,day,slot,z.duration_slots):continue
                            if g.can_place(slot,day,z.duration_slots,moving_item=item):
                                g._umiesc_kafelek_z_obsluga_kolizji(item,slot,day);occupied[day].append((slot,end+1));placed=True;break
                        if placed:break
                    self.assertTrue(placed,z.przedmiot.nazwa)
                self.assertTrue(all(i.is_placed for i in g.draggable_items))
                for group in g.grupy_dict:
                    result=g.ocen_plan_grupy(group);self.assertGreater(result.punkty_koncowe,0)
                    self.assertFalse(any(p.punkty in (-100,-10) or p.opis.startswith('Brak przypisanej sali') for p in result.pozycje))
    def test_semester_schedules(self):
        import json
        fixtures=json.loads(Path(__file__).with_name('test_plany_semestrowe.json').read_text(encoding='utf-8'))
        for name,witness in fixtures.items():
            with self.subTest(level=name):
                g=logic_game(mods.LEVELS/name)
                self.assertEqual(len(witness),len(g.draggable_items))
                for a in witness:
                    item=next(i for i in g.draggable_items if i.zajecie.przedmiot.nazwa==a['subject'] and set(i.zajecie.nazwy_grup())==set(a['groups']))
                    z=item.zajecie
                    z.nauczyciel=next(t for t in g.nauczyciele if t.imie_nazwisko==a['teacher'])
                    z.sala=next(s for s in g.sale if s.numer==a['room'])
                    self.assertTrue(z.nauczyciel.czy_prowadzi(z.przedmiot))
                    self.assertTrue(all(z.sala.posiada_wyposazenie(e) for e in z.wymagania))
                    self.assertGreaterEqual(z.sala.pojemnosc,sum(x.liczebnosc for x in z.grupy))
                    self.assertEqual(z.duration_slots,a['duration'])
                    self.assertFalse(g.nauczyciel_ma_aktywnosc_w_czasie(z.nauczyciel,a['day'],a['slot'],z.duration_slots))
                    self.assertTrue(g.can_place(a['slot'],a['day'],z.duration_slots,moving_item=item))
                    g._umiesc_kafelek_z_obsluga_kolizji(item,a['slot'],a['day'])
                self.assertTrue(all(i.is_placed for i in g.draggable_items))
                for i,a in enumerate(g.draggable_items):
                    for b in g.draggable_items[:i]:
                        if a.placed_row==b.placed_row and max(a.placed_col,b.placed_col)<min(a.placed_col+a.zajecie.duration_slots,b.placed_col+b.zajecie.duration_slots):
                            self.assertFalse(set(a.zajecie.nazwy_grup()) & set(b.zajecie.nazwy_grup()))
                            self.assertNotEqual(a.zajecie.nauczyciel,b.zajecie.nauczyciel)
                            self.assertNotEqual(a.zajecie.sala,b.zajecie.sala)
                scores=[g.ocen_plan_grupy(group).punkty_koncowe for group in g.grupy_dict]
                # Nowe bloki wpływają na punktację za przerwy i długość dnia.
                # Świadek ma zaliczać wszystkie grupy, bez kolizji (nie musi być optymalny).
                self.assertGreaterEqual(min(scores),50,(name,scores))
                for group in g.grupy_dict:
                    result=g.ocen_plan_grupy(group)
                    self.assertFalse(any(p.punkty <= -100 or p.opis.startswith('Kolizja z aktywnością') for p in result.pozycje))
                print(f"\n{name}: wynik każdej grupy {scores}")
    def test_mod_save_roundtrip_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); title,desc,source=mods.load_level(mods.LEVELS/'akademiastartu')
            saved,w=mods.save_level('nowy',title,desc,source,root);self.assertEqual(w,[])
            self.assertEqual(mods.load_level(saved)[:2],(title,desc));self.assertEqual(mods.validate_level('nowy',*mods.load_level(saved)),[])
            with self.assertRaises(ValueError):mods.save_level('nowy',title,desc,source,root)
            with self.assertRaises(ValueError):mods.save_level('../zly',title,desc,source,root)
            bad=dict(source);bad['zajecia.csv']=bad['zajecia.csv'].replace('A1;','NIEISTNIEJACA;')
            with self.assertRaises(ValueError):mods.validate_level('nowy',title,desc,bad)
    def test_theme_roundtrip(self):
        theme=mods.load_theme(mods.THEMES/'midnight_circuit.csv');theme['nazwa_motywu']='Test roundtrip'
        with tempfile.TemporaryDirectory() as temp:
            path=mods.save_theme('test',theme,Path(temp));self.assertEqual(mods.load_theme(path),theme)
            with self.assertRaises(ValueError):mods.save_theme('test2',theme,Path(temp))
            theme['bg_main']='XYZ'
            with self.assertRaises(ValueError):mods.save_theme('bad',theme,Path(temp))
        g=game.PlannerGame.__new__(game.PlannerGame);g.current_theme=dict(game.DOMYSLNY_MOTYW);g._wczytaj_motywy_z_folderu();self.assertIn('Midnight Circuit',[t['nazwa_motywu'] for t in g.available_themes])

class StudentBlockTests(unittest.TestCase):
    def test_fixed_blocks_and_shared_lectures(self):
        g=logic_game(mods.LEVELS/'koszmarplanisty')
        for group,blocks in g.blokady_grup.items():
            self.assertEqual(len(blocks),4)
            self.assertEqual(next(b.duration_slots for b in blocks if b.nazwa=='Blok dziekański'),8)
            for block in blocks:
                for item in g.draggable_items:
                    if item.zajecie.dotyczy_grupy(group):
                        day=game.DAYS.index(block.dzien)
                        self.assertFalse(g.can_place(block.start_slot,day,item.zajecie.duration_slots,moving_item=item))
                        g._umiesc_kafelek_z_obsluga_kolizji(item,block.start_slot,day)
                        self.assertFalse(item.is_placed)
        before=sum(map(len,g.blokady_grup.values()));g.reset_plan()
        self.assertEqual(sum(map(len,g.blokady_grup.values())),before)
    def test_overlap_boundary_and_group_scope(self):
        g=logic_game(mods.LEVELS/'tydzienplanisty')
        g.blokady_grup={'1A (ISI)':[game.AktywnoscNauczyciela('Angielski','Wtorek',10,6)]}
        self.assertIsNone(g._kolizja_blokady(['1B (ISI)'],1,10,6))
        self.assertIsNone(g._kolizja_blokady(['1A (ISI)'],1,4,6))
        self.assertIsNone(g._kolizja_blokady(['1A (ISI)'],1,16,6))
        self.assertIsNotNone(g._kolizja_blokady(['1A (ISI)','1B (ISI)'],1,9,3))
    def test_fixed_day_not_rewarded_as_free(self):
        g=logic_game(mods.LEVELS/'tydzienplanisty')
        group=next(iter(g.blokady_grup));block=g.blokady_grup[group][0]
        result=g.ocen_plan_grupy(group)
        self.assertFalse(any(p.opis==f'Dzień bez zajęć ({block.dzien})' for p in result.pozycje))
    def test_editor_rejects_overlapping_blocks(self):
        title,desc,sources=mods.load_level(mods.LEVELS/'tydzienplanisty')
        lines=sources['blokady.csv'].splitlines()
        sources['blokady.csv']+='\n'+lines[1]+'\n'
        with self.assertRaises(ValueError):mods.validate_level('test',title,desc,sources)

class OrientationTests(unittest.TestCase):
    def setUp(self):self.g=logic_game(mods.LEVELS/'wysokiestawki')
    def test_day_time_roundtrip_with_scroll(self):
        g=self.g;item=g.draggable_items[0]
        for duration in (3,6,9,12):
            item.zajecie.duration_slots=duration
            for day in range(5):
                for slot in (0,10,48-duration):
                    for scroll in (0,37,240):
                        g.scroll_y=scroll;item.ustaw_na_planie(slot,day);r=item.get_grid_rect(scroll,g.grid_start_x,g.grid_start_y,g.day_col_width,g.slot_height)
                        self.assertEqual((r.x,r.y,r.width,r.height),(g.grid_start_x+day*g.day_col_width,g.grid_start_y+slot*g.slot_height-scroll,g.day_col_width,duration*g.slot_height))
                        self.assertEqual(g._pozycja_na_siatce((r.x+1,r.y+1)),(slot,day));self.assertEqual(g._pozycja_na_siatce((r.x+1,r.y+1),r.y),(slot,day))
                        self.assertEqual(item.zajecie.dzien,game.DAYS[day]);self.assertEqual(item.zajecie.godzina_zakonczenia,game.slot_na_godzine_str(slot+duration))
    def test_first_slot_drag(self):
        g=self.g;self.assertEqual(g._pozycja_na_siatce((g.grid_start_x+5,g.grid_start_y+2),g.grid_start_y-22),(0,0))
    def test_short_tile_buttons_inside(self):
        item=self.g.draggable_items[0]
        for scale in (1.05,1.3,1.55):
            for w in (70,100,150,240,350):
                for duration in (3,6,9,12):
                    r=pygame.Rect(10,20,w,duration*round(17*scale)).inflate(-4,-3);a,b=item.get_selectors_rects(r,scale)
                    for btn in (a,b):self.assertTrue(r.left<=btn.left<btn.right<=r.right and r.top<=btn.top<btn.bottom<=r.bottom,(scale,w,duration))
                    self.assertTrue(a.right<=b.left or a.bottom<=b.top)
    def test_bounds_and_conflicts(self):
        g=self.g;items=[i for i in g.draggable_items if not i.zajecie.czy_wspolny_wyklad and i.zajecie.dotyczy_grupy('1A (ISI)')];a,b=items[:2]
        for col,row in ((-1,0),(48,0),(0,-1),(0,5)):self.assertFalse(g.can_place(col,row,3,moving_item=a))
        a.ustaw_na_planie(5,2);self.assertFalse(g.can_place(5,2,b.zajecie.duration_slots,moving_item=b));self.assertTrue(g.can_place(5,3,b.zajecie.duration_slots,moving_item=b))
        lecture=next(i for i in g.draggable_items if i.zajecie.czy_wspolny_wyklad and i.zajecie.dotyczy_grupy('1A (ISI)'));g._umiesc_kafelek_z_obsluga_kolizji(lecture,5,2);self.assertFalse(a.is_placed);self.assertTrue(lecture.is_placed)
    def test_teacher_activity_day_slot(self):
        g=self.g;teacher=g.nauczyciele[0];self.assertTrue(g.nauczyciel_ma_aktywnosc_w_czasie(teacher,0,0,3));self.assertFalse(g.nauczyciel_ma_aktywnosc_w_czasie(teacher,0,4,3))
    def test_view_and_reset(self):
        g=self.g;g.scroll_y=100;old=g.view_mode;other=g.view_options[1];g.przelacz_widok(other);self.assertEqual(g.scroll_y,0);g.przelacz_widok(old);self.assertEqual(g.scroll_y,100);g.draggable_items[0].ustaw_na_planie(4,0);g.reset_plan();self.assertFalse(any(i.is_placed for i in g.draggable_items))

class VisualLogicTests(unittest.TestCase):
    def test_levels_pagination_and_metadata(self):
        import visual_ui as ui
        self.assertEqual([ui.card_columns(n,3) for n in (0,1,3,4,6,7,8,9,10,12,13)], [0,1,3,3,3,4,5,6,6,6,7])
        scanner=game.PlannerGame.__new__(game.PlannerGame)
        levels=scanner._skanuj_poziomy()
        self.assertEqual(len(levels),6)
        self.assertEqual(levels[0]['folder_name'],'akademiastartu')
        self.assertEqual(levels[0]['groups'],1)
        self.assertEqual(levels[0]['lessons'],4)
        self.assertEqual([x['folder_name'] for x in levels], ['akademiastartu','tydzienplanisty','pierwszysemestr','testowy','wysokiestawki','koszmarplanisty'])
        counts=[len(logic_game(mods.LEVELS/x['folder_name']).draggable_items) for x in levels]
        self.assertEqual(counts,[4,17,31,44,84,116])
    def test_palette_and_removed_beer_theme(self):
        self.assertEqual(game.DOMYSLNY_MOTYW['nazwa_motywu'],'Neon Atlas')
        self.assertEqual(set(game.DOMYSLNY_MOTYW),set(game.KOLUMNY_MOTYWU))
        self.assertFalse((mods.THEMES/'motyw_piwny.csv').exists())
        self.assertEqual(game.generuj_czytelny_kolor('Algebra'),game.generuj_czytelny_kolor('Algebra'))
    def test_record_only_for_complete_plan(self):
        import visual_ui as ui
        g=logic_game(mods.LEVELS/'akademiastartu');g.records={};g.new_record=False
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'rekordy.json';ui.record(g,100,path);self.assertFalse(path.exists())
            for i,it in enumerate(g.draggable_items):
                it.ustaw_na_planie(4,i);it.zajecie.nauczyciel=g.nauczyciele[0];it.zajecie.sala=g.sale[0]
            ui.record(g,85.5,path);self.assertTrue(g.new_record);self.assertEqual(ui.read_records(path),{'akademiastartu':85.5})
            g.new_record=False;ui.record(g,82,path);self.assertFalse(g.new_record);self.assertEqual(ui.read_records(path),{'akademiastartu':85.5})
            path.write_text('broken',encoding='utf-8');self.assertEqual(ui.read_records(path),{})

@unittest.skipUnless(REAL_PYGAME,'Pygame niedostępny – wymagany do testu faktycznego renderowania')
class RenderTests(unittest.TestCase):
    def test_menu_and_level_render(self):
        g=game.PlannerGame()
        try:
            g.draw_ui();g.przejdz_do_wyboru_poziomu();g.draw_ui()
            for info in g.levels_list:
                if info['folder_name'] not in LEVEL_COUNTS:continue
                g.uruchom_poziom(info);self.assertEqual(g.screen_state,'game');g.draw_ui()
                first=g.draggable_items[0];g._umiesc_kafelek_z_obsluga_kolizji(first,4,0);g.draw_ui();g._otworz_dropdown(first,'teacher');g.draw_ui();g._zamknij_dropdown();g.scroll_y=g.max_scroll_y;g.draw_ui();g.przelacz_widok(g.nauczyciele[0].imie_nazwisko);g.draw_ui()
        finally:pygame.quit()

if __name__=='__main__':unittest.main(verbosity=2)
