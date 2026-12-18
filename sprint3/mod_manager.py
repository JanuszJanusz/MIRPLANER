"""M.I.R. Planner – niezależny edytor poziomów i motywów (Python/Tkinter)."""
import csv
import io
import re
import shutil
import tempfile
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser

BASE = Path(__file__).resolve().parent
LEVELS = BASE / 'poziomy'
THEMES = BASE / 'motywy'
SCHEMAS = {
    'nauczyciele.csv': 'imie_nazwisko;specjalizacje',
    'sale.csv': 'numer;pojemnosc;typ;wyposazenie;budynek',
    'sylabusy.csv': 'przedmiot;opis;wymagane_wyposazenie',
    'wymaganezajeciadlagrupy.csv': 'grupa;specjalizacja;rok;liczebnosc;wymagane_przedmioty',
    'zajecia.csv': 'grupa;przedmiot;nauczyciel;sala;czas_trwania_min;wymagania',
    'planynauczycieli.csv': 'imie_nazwisko;aktywnosci',
    'blokady.csv': 'nazwa;dzien;godzina_rozpoczecia;godzina_zakonczenia;grupy',
}
DAYS = ['Poniedziałek','Wtorek','Środa','Czwartek','Piątek']

def read_text(path):
    return path.read_text(encoding='utf-8-sig')

def split_list(value):
    return [v.strip() for v in re.split(r'\|' if '|' in value else ',', value) if v.strip()]

def csv_text(columns, rows):
    buf = io.StringIO(newline='')
    w = csv.writer(buf, delimiter=';', lineterminator='\n'); w.writerow(columns); w.writerows(rows)
    return buf.getvalue()

def parse_table(filename, source):
    columns = SCHEMAS[filename].split(';')
    reader = csv.reader(io.StringIO(source.lstrip('\ufeff')), delimiter=';', strict=True)
    try:
        header = next(reader, [])
        if header != columns:
            raise ValueError(f'{filename}: wymagany nagłówek: {SCHEMAS[filename]}')
        rows = []
        for row in reader:
            if not row or not any(c.strip() for c in row): continue
            if len(row) != len(columns):
                raise ValueError(f'{filename}, wiersz {reader.line_num}: oczekiwano {len(columns)} pól, jest {len(row)}.')
            rows.append(dict(zip(columns, [c.strip() for c in row])))
        return rows
    except csv.Error as e:
        raise ValueError(f'{filename}: niepoprawny CSV ({e}).') from e

def positive(value, label):
    if not value.isdecimal() or int(value) <= 0:
        raise ValueError(f'{label}: wymagana dodatnia liczba całkowita.')
    return int(value)

def index(rows, field, filename):
    result = {}
    for r in rows:
        key = r[field]
        if not key or key in result: raise ValueError(f'{filename}: puste lub powtórzone pole {field}: {key!r}.')
        result[key] = r
    return result

def minute(s):
    m = re.fullmatch(r'(\d{2}):(\d{2})',s)
    if not m: raise ValueError(f'Niepoprawna godzina: {s}. Użyj HH:MM.')
    h,mi = map(int,m.groups()); total = h*60+mi
    if mi not in (0,15,30,45) or not 480 <= total <= 1200: raise ValueError(f'Godzina {s}: zakres 08:00–20:00, krok 15 min.')
    return total

def validate_level(slug, title, description, sources):
    if not re.fullmatch('[a-z]+',slug): raise ValueError('Identyfikator poziomu: wyłącznie małe litery a–z, bez spacji i cyfr.')
    if not title.strip() or '\n' in title or len(title)>100: raise ValueError('Nazwa poziomu: jedna niepusta linia do 100 znaków.')
    if len(description)>400: raise ValueError('Opis może mieć maks. 400 znaków.')
    tables = {n:parse_table(n,sources[n]) for n in SCHEMAS}
    teachers=index(tables['nauczyciele.csv'],'imie_nazwisko','nauczyciele.csv')
    rooms=index(tables['sale.csv'],'numer','sale.csv')
    subjects=index(tables['sylabusy.csv'],'przedmiot','sylabusy.csv')
    groups=index(tables['wymaganezajeciadlagrupy.csv'],'grupa','wymaganezajeciadlagrupy.csv')
    if not all((teachers,rooms,subjects,groups,tables['zajecia.csv'])): raise ValueError('Dodaj przynajmniej jednego nauczyciela, salę, przedmiot, grupę i zajęcia.')
    for r in rooms.values(): positive(r['pojemnosc'],f"Sala {r['numer']} – pojemność")
    for g in groups.values():
        positive(g['rok'],'Rok grupy');positive(g['liczebnosc'],'Liczebność grupy')
        if not split_list(g['wymagane_przedmioty']): raise ValueError(f"Grupa {g['grupa']} nie ma wymaganych przedmiotów.")
    coverage={g:set() for g in groups}; warnings=[]
    for r in tables['zajecia.csv']:
        p=r['przedmiot']; gs=split_list(r['grupa']); t=r['nauczyciel']; room=r['sala']
        if p not in subjects or t not in teachers or room not in rooms or not gs or any(g not in groups for g in gs):
            raise ValueError(f'zajecia.csv: {p!r} – nieznany przedmiot, nauczyciel, sala lub grupa.')
        if r['czas_trwania_min'] not in ('45','90','135','180'): raise ValueError(f'{p}: czas musi wynosić 45, 90, 135 lub 180 minut.')
        for g in gs: coverage[g].add(p)
        equip=set(split_list(r['wymagania']) or split_list(subjects[p]['wymagane_wyposazenie']))
        if not equip.issubset(set(split_list(rooms[room]['wyposazenie']))): warnings.append(f'{p}: sala {room} nie ma całego wyposażenia.')
        if sum(int(groups[g]['liczebnosc']) for g in gs)>int(rooms[room]['pojemnosc']): warnings.append(f'{p}: sala {room} ma za małą pojemność.')
    for g,r in groups.items():
        missing=set(split_list(r['wymagane_przedmioty']))-coverage[g]
        if missing: raise ValueError(f'{g}: brak zajęć dla wymaganych przedmiotów: {", ".join(sorted(missing))}.')
    plans=index(tables['planynauczycieli.csv'],'imie_nazwisko','planynauczycieli.csv')
    for t,r in plans.items():
        if t not in teachers: raise ValueError(f'Nieznany nauczyciel w planie: {t}.')
        for act in r['aktywnosci'].split(';'):
            if not act.strip(): continue
            parts=act.split('|')
            if len(parts)!=4 or not parts[0].strip() or parts[1] not in DAYS or '-' not in parts[2]: raise ValueError(f'Niepoprawna aktywność {t}: {act}. Format: nazwa|dzień|HH:MM-HH:MM|kategoria.')
            a,b=parts[2].split('-',1)
            if minute(a)>=minute(b): raise ValueError(f'{t}: koniec aktywności musi być po początku.')
    for r in tables['blokady.csv']:
        if r['dzien'] not in DAYS or not r['nazwa'] or minute(r['godzina_rozpoczecia'])>=minute(r['godzina_zakonczenia']) or not split_list(r['grupy']) or any(g not in groups for g in split_list(r['grupy'])): raise ValueError('blokady.csv: niepoprawna blokada.')
    seen_blocks={}
    for r in tables['blokady.csv']:
        a,b=minute(r['godzina_rozpoczecia']),minute(r['godzina_zakonczenia'])
        for g in set(split_list(r['grupy'])):
            occupied=seen_blocks.setdefault((g,r['dzien']),[])
            if any(max(a,x)<min(b,y) for x,y in occupied): raise ValueError(f'Nakładające się blokady: {g}, {r["dzien"]}.')
            occupied.append((a,b))
    return warnings

def load_level(folder):
    return (read_text(folder/'nazwapoziomu.txt').strip(),read_text(folder/'opis.txt').strip() if (folder/'opis.txt').exists() else '',{n:read_text(folder/n) if (folder/n).exists() else SCHEMAS[n]+'\n' for n in SCHEMAS})

def save_level(slug,title,desc,sources,root=LEVELS):
    warnings=validate_level(slug,title,desc,sources)
    root.mkdir(exist_ok=True,parents=True); target=root/slug
    if target.exists(): raise ValueError('Folder już istnieje. Wybierz inny identyfikator (oryginał nie zostanie nadpisany).')
    staging=Path(tempfile.mkdtemp(prefix='.mod-',dir=root))
    try:
        (staging/'nazwapoziomu.txt').write_text(title+'\n',encoding='utf-8'); (staging/'opis.txt').write_text(desc+'\n',encoding='utf-8')
        for n in SCHEMAS: (staging/n).write_text(sources[n].lstrip('\ufeff'),encoding='utf-8-sig')
        staging.rename(target)
    finally:
        if staging.exists(): shutil.rmtree(staging)
    return target,warnings

def theme_columns():
    return next(csv.reader(io.StringIO(read_text(THEMES/'wzor.csv')),delimiter=';'))

def normalize_color(value):
    v=value.strip().lstrip('#')
    if re.fullmatch('[0-9a-fA-F]{6}',v): return '#'+v.upper()
    parts=v.split(',')
    if len(parts)==3 and all(p.strip().isdecimal() and 0<=int(p)<=255 for p in parts): return '#'+''.join(f'{int(p):02X}' for p in parts)
    raise ValueError(f'Niepoprawny kolor: {value!r} (użyj #RRGGBB).')

def load_theme(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f,delimiter=';'); row=next(r,None)
        if r.fieldnames!=theme_columns() or not row or None in row or any(v is None for v in row.values()): raise ValueError('Motyw nie ma formatu zgodnego z wzor.csv.')
        return row

def save_theme(slug, values, root=THEMES):
    if not re.fullmatch('[a-z][a-z0-9_-]*',slug) or slug=='wzor': raise ValueError('Nazwa pliku: małe litery, cyfry, _ lub -, bez .csv; nie używaj wzor.')
    cols=theme_columns(); title=values['nazwa_motywu'].strip()
    if not title or '\n' in title or title.casefold()=='domyślny': raise ValueError('Podaj unikalną nazwę motywu inną niż Domyślny.')
    row=[title]+[normalize_color(values[k]) for k in cols[1:]]
    root.mkdir(exist_ok=True,parents=True); target=root/(slug+'.csv')
    for p in root.glob('*.csv'):
        if p.name=='wzor.csv':continue
        try: existing=load_theme(p)
        except (ValueError,OSError):continue
        if existing['nazwa_motywu'].strip().casefold()==title.casefold(): raise ValueError('Motyw o takiej nazwie już istnieje.')
    with target.open('x',encoding='utf-8-sig',newline='') as f: f.write(csv_text(cols,[row]))
    return target

class ModManager:
    def __init__(self,root):
        self.root=root; root.title('M.I.R. PLANNER / Mod Studio');root.geometry('1100x760');root.minsize(820,580)
        root.configure(bg='#101B2D')
        style=ttk.Style(root);style.theme_use('clam')
        style.configure('.',background='#142239',foreground='#F0F6FF',font=('Segoe UI',10))
        style.configure('TFrame',background='#142239')
        style.configure('TLabel',background='#142239',foreground='#D3E4F6')
        style.configure('TButton',padding=7,background='#243D59',foreground='#F0F6FF',bordercolor='#527EA5')
        style.map('TButton',background=[('active','#345C80'),('pressed','#1267A3')])
        style.configure('TEntry',fieldbackground='#0D1828',foreground='#F0F6FF',insertcolor='#F0F6FF',bordercolor='#334D69')
        style.configure('TNotebook',background='#101B2D',bordercolor='#334D69')
        style.configure('TNotebook.Tab',background='#243D59',foreground='#D3E4F6',padding=(9,6))
        style.map('TNotebook.Tab',background=[('selected','#1267A3'),('active','#345C80')],foreground=[('selected','#FFFFFF')])
        style.configure('Header.TLabel',font=('Segoe UI',21,'bold'),foreground='#52D7FF')
        style.configure('Sub.TLabel',font=('Segoe UI',10),foreground='#9DB4CE')
        shell=ttk.Frame(root,padding=16);shell.pack(fill='both',expand=True)
        ttk.Label(shell,text='M.I.R. PLANNER  /  MOD STUDIO',style='Header.TLabel').pack(anchor='w')
        ttk.Label(shell,text='SPRINT 3   •   Edytor poziomów i motywów   •   Pliki zgodne z grą',style='Sub.TLabel').pack(anchor='w',pady=(0,12))
        self.tabs=ttk.Notebook(shell);self.tabs.pack(fill='both',expand=True)
        self.level=ttk.Frame(self.tabs,padding=10);self.theme=ttk.Frame(self.tabs,padding=10);self.tabs.add(self.level,text='  POZIOMY  ');self.tabs.add(self.theme,text='  MOTYWY  ')
        self.status=tk.StringVar(value='Gotowy. Zapis tworzy nową modyfikację, bez nadpisywania oryginałów.')
        ttk.Label(shell,textvariable=self.status,wraplength=1000).pack(anchor='w',pady=(8,0))
        self.build_level();self.build_theme();self.level_template(LEVELS/'testowy');self.theme_template(THEMES/'neon_atlas.csv')
    def action(self,func):
        try:func()
        except (ValueError,OSError,KeyError,csv.Error) as e:messagebox.showerror('Nie można wykonać operacji',str(e),parent=self.root)
    def entry(self,parent,label,row,var):
        ttk.Label(parent,text=label).grid(row=row,column=0,sticky='w',padx=(0,12),pady=3);ttk.Entry(parent,textvariable=var).grid(row=row,column=1,sticky='ew',pady=3);parent.columnconfigure(1,weight=1)
    def build_level(self):
        p=self.level;bar=ttk.Frame(p);bar.pack(fill='x')
        for label,func in [('Pusty poziom',self.blank_level),('Wzór: testowy',lambda:self.level_template(LEVELS/'testowy')),('Wczytaj folder…',self.pick_level),('Sprawdź dane',self.check_level),('Zapisz nowy poziom',self.write_level)]:ttk.Button(bar,text=label,command=lambda f=func:self.action(f)).pack(side='left',padx=(0,5))
        form=ttk.Frame(p);form.pack(fill='x',pady=8);self.slug=tk.StringVar();self.title=tk.StringVar();self.desc=tk.StringVar();self.entry(form,'ID folderu (a–z)',0,self.slug);self.entry(form,'Nazwa w grze',1,self.title);self.entry(form,'Opis (do 400 znaków)',2,self.desc)
        ttk.Label(p,text='Edytuj dane CSV w zakładkach. Separator pól: ;   Listy: |   Aktywności: nazwa|dzień|HH:MM-HH:MM|kategoria').pack(anchor='w',pady=(0,5))
        self.csv_tabs=ttk.Notebook(p);self.csv_tabs.pack(fill='both',expand=True);self.editors={}
        labels=['Nauczyciele','Sale','Sylabusy','Grupy','Zajęcia','Plany kadry','Blokady (opc.)']
        for n,label in zip(SCHEMAS,labels):
            frame=ttk.Frame(self.csv_tabs,padding=4);self.csv_tabs.add(frame,text=label)
            ttk.Button(frame,text='Dodaj wiersz formularzem…',command=lambda name=n:self.action(lambda:self.add_row(name))).pack(anchor='w',pady=4)
            pane=ttk.Frame(frame);pane.pack(fill='both',expand=True);pane.rowconfigure(0,weight=1);pane.columnconfigure(0,weight=1)
            txt=tk.Text(pane,wrap='none',font=('Consolas',11),undo=True,bg='#0D1828',fg='#EAF4FF',insertbackground='#52D7FF',selectbackground='#325679',relief='flat',padx=8,pady=8);txt.grid(row=0,column=0,sticky='nsew');ys=ttk.Scrollbar(pane,command=txt.yview);ys.grid(row=0,column=1,sticky='ns');xs=ttk.Scrollbar(pane,orient='horizontal',command=txt.xview);xs.grid(row=1,column=0,sticky='ew');txt.configure(xscrollcommand=xs.set,yscrollcommand=ys.set);self.editors[n]=txt
    def fill_level(self,slug,title,desc,sources):
        self.slug.set(slug);self.title.set(title);self.desc.set(desc)
        for n,txt in self.editors.items():txt.delete('1.0','end');txt.insert('1.0',sources[n]);txt.edit_reset()
    def blank_level(self):self.fill_level('nowypoziom','','',{n:header+'\n' for n,header in SCHEMAS.items()})
    def level_template(self,folder):
        title,desc,sources=load_level(folder);self.fill_level('nowypoziom',title+' – kopia',desc,sources);self.status.set(f'Wczytano wzór: {folder.name}. Zmień ID i nazwę przed zapisem.')
    def pick_level(self):
        folder=filedialog.askdirectory(initialdir=LEVELS,parent=self.root)
        if folder:self.level_template(Path(folder))
    def add_row(self,n):
        popup=tk.Toplevel(self.root);popup.title('Dodaj wiersz: '+n);popup.transient(self.root);popup.grab_set();frame=ttk.Frame(popup,padding=12);frame.pack(fill='both',expand=True);popup.geometry('650x340');variables=[]
        for i,col in enumerate(SCHEMAS[n].split(';')):
            v=tk.StringVar();variables.append(v);self.entry(frame,col,i,v)
        def add():
            buf=io.StringIO();csv.writer(buf,delimiter=';',lineterminator='\n').writerow([v.get() for v in variables]);txt=self.editors[n];existing=txt.get('1.0','end-1c');txt.insert('end-1c',('' if not existing or existing.endswith('\n') else '\n')+buf.getvalue());popup.destroy()
        ttk.Button(frame,text='Dodaj',command=add).grid(row=len(variables),column=1,sticky='e',pady=8)
    def level_args(self):return self.slug.get().strip(),self.title.get().strip(),self.desc.get().strip(),{n:t.get('1.0','end-1c') for n,t in self.editors.items()}
    def check_level(self):
        warnings=validate_level(*self.level_args());messagebox.showinfo('Walidacja','Dane poprawne strukturalnie.'+('\n\nUwagi:\n'+'\n'.join(warnings) if warnings else '\nBrak ostrzeżeń.'),parent=self.root)
    def write_level(self):
        args=self.level_args();warnings=validate_level(*args)
        if warnings and not messagebox.askyesno('Ostrzeżenia','\n'.join(warnings)+'\n\nZapisać mimo uwag?',parent=self.root):return
        path,_=save_level(*args);self.status.set(f'Zapisano: {path.name}. Wróć do wyboru poziomu w grze.');messagebox.showinfo('Zapisano',str(path),parent=self.root)
    def build_theme(self):
        p=self.theme;bar=ttk.Frame(p);bar.pack(fill='x')
        for label,func in [('Wczytaj motyw CSV…',self.pick_theme),('Wzór: Neon Atlas',lambda:self.theme_template(THEMES/'neon_atlas.csv')),('Zapisz nowy motyw',self.write_theme)]:ttk.Button(bar,text=label,command=lambda f=func:self.action(f)).pack(side='left',padx=(0,6))
        self.theme_slug=tk.StringVar();self.theme_name=tk.StringVar();form=ttk.Frame(p);form.pack(fill='x',pady=8);self.entry(form,'Nazwa pliku (bez .csv)',0,self.theme_slug);self.entry(form,'Nazwa w grze',1,self.theme_name)
        ttk.Label(p,text='Kliknij próbkę koloru, aby otworzyć paletę. Wszystkie pola są zgodne z motywy/wzor.csv.').pack(anchor='w')
        outer=ttk.Frame(p);outer.pack(fill='both',expand=True,pady=6);canvas=tk.Canvas(outer,highlightthickness=0,bg='#142239');canvas.pack(side='left',fill='both',expand=True);sb=ttk.Scrollbar(outer,command=canvas.yview);sb.pack(side='right',fill='y');canvas.configure(yscrollcommand=sb.set);frame=ttk.Frame(canvas);window=canvas.create_window(0,0,anchor='nw',window=frame);frame.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')));canvas.bind('<Configure>',lambda e:canvas.itemconfigure(window,width=e.width))
        def wheel(e):canvas.yview_scroll(-1 if e.delta>0 else 1,'units')
        def bind_scroll(widget):
            widget.bind('<MouseWheel>',wheel);widget.bind('<Button-4>',lambda e:canvas.yview_scroll(-1,'units'));widget.bind('<Button-5>',lambda e:canvas.yview_scroll(1,'units'))
        bind_scroll(canvas);bind_scroll(frame);self.colors={}
        for i,k in enumerate(theme_columns()[1:]):
            cell=ttk.Frame(frame,padding=4);cell.grid(row=i//2,column=i%2,sticky='ew');frame.columnconfigure(i%2,weight=1);cell.columnconfigure(1,weight=1);label=ttk.Label(cell,text=k,width=23);label.grid(row=0,column=0,sticky='w');v=tk.StringVar();entry=ttk.Entry(cell,textvariable=v,width=12);entry.grid(row=0,column=1,sticky='ew');swatch=tk.Button(cell,text=' ',width=4,relief='flat',command=lambda var=v:self.choose_color(var));swatch.grid(row=0,column=2,padx=4);self.colors[k]=v
            def update(*_,var=v,b=swatch):
                try:b.configure(bg=normalize_color(var.get()),activebackground=normalize_color(var.get()))
                except ValueError:b.configure(bg='#DDDDDD',activebackground='#DDDDDD')
            v.trace_add('write',update)
            for widget in (cell,label,entry,swatch):bind_scroll(widget)
    def choose_color(self,var):
        try:initial=normalize_color(var.get())
        except ValueError:initial='#808080'
        _,value=colorchooser.askcolor(initialcolor=initial,parent=self.root)
        if value:var.set(value.upper())
    def theme_template(self,path):
        row=load_theme(path);self.theme_slug.set('nowy_motyw');self.theme_name.set(row['nazwa_motywu']+' – kopia')
        for k,v in self.colors.items():v.set(row[k])
    def pick_theme(self):
        path=filedialog.askopenfilename(initialdir=THEMES,filetypes=[('Motyw CSV','*.csv')],parent=self.root)
        if path:self.theme_template(Path(path))
    def write_theme(self):
        path=save_theme(self.theme_slug.get().strip(),{'nazwa_motywu':self.theme_name.get(),**{k:v.get() for k,v in self.colors.items()}});self.status.set(f'Zapisano: {path.name}. Otwórz listę motywów w menu gry.');messagebox.showinfo('Zapisano',str(path),parent=self.root)

if __name__=='__main__':
    root=tk.Tk();ModManager(root);root.mainloop()
