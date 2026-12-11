"""Warstwa wizualna M.I.R. Planner – wyłącznie Pygame, bez dodatkowych zależności."""
import math
import csv
import json
from functools import lru_cache
from pathlib import Path
import pygame as pg


def mix(a,b,t):
    t=max(0,min(1,t))
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))


def ink(c):
    return (9,17,30) if sum(x*w for x,w in zip(c,(.2126,.7152,.0722)))>157 else (242,248,255)


@lru_cache(maxsize=96)
def font(size,bold=False):
    return pg.font.SysFont('Segoe UI,DejaVu Sans,Arial',max(9,int(size)),bold=bold)


@lru_cache(maxsize=128)
def game_font(size,bold=False):
    return pg.font.SysFont("Arial",max(9,int(size)),bold=bold)


def text(s,label,pt,color,pos,bold=False,anchor='topleft',max_w=None):
    f=font(pt,bold); label=str(label)
    if max_w is not None and f.size(label)[0]>max_w:
        while label and f.size(label+'…')[0]>max_w: label=label[:-1]
        label+='…'
    im=f.render(label,True,color); s.blit(im,im.get_rect(**{anchor:pos}))


def wrap(label,f,w):
    lines=[]
    for paragraph in label.splitlines():
        line=''
        for word in paragraph.split():
            candidate=(line+' '+word).strip()
            if line and f.size(candidate)[0]>w: lines.append(line);line=word
            else: line=candidate
        if line: lines.append(line)
    return lines


@lru_cache(maxsize=5)
def backdrop(w,h,bg,accent,other):
    # Niskorozdzielcza mapa poświaty skalowana tylko raz na motyw/rozdzielczość.
    low=pg.Surface((160,90))
    for y in range(90):
        for x in range(160):
            a=math.exp(-((x-115)**2/2300+(y-28)**2/800))*.23
            b=math.exp(-((x-12)**2/1300+(y-85)**2/1100))*.16
            low.set_at((x,y),mix(mix(bg,accent,a),other,b))
    surf=pg.transform.smoothscale(low,(w,h))
    grid=mix(bg,accent,.13)
    step=max(32,w//35)
    for x in range(0,w,step): pg.draw.line(surf,grid,(x,0),(x,h))
    for y in range(0,h,step): pg.draw.line(surf,grid,(0,y),(w,y))
    return surf


def background(g,key):
    t=g.current_theme;s=g.screen; w,h=g.width,g.height
    accent=t['menu_subtitle']; bg=t[key]; other=t['selection_outline']
    s.blit(backdrop(w,h,bg,accent,other),(0,0))
    now=pg.time.get_ticks()/1000
    for i in range(32):
        x=int((i*137.7+now*(8+i%5*3))%w);y=int((i*79.3+math.sin(now*.55+i)*19)%h)
        c=mix(bg,accent,.25+.30*(math.sin(now*1.5+i)+1)/2)
        pg.draw.circle(s,c,(x,y),2 if i%3==2 else 1)
    # dyskretna linia skanowania
    y=int((now*22)%h)
    pg.draw.line(s,mix(bg,accent,.24),(0,y),(w,y))


def panel(s,r,bg,border,radius=14):
    pg.draw.rect(s,bg,r,border_radius=radius)
    pg.draw.rect(s,border,r,1,border_radius=radius)


def button(g,r,label,base,hover,border=None,primary=False,pt=None,key=None):
    s=g.screen;t=g.current_theme
    mouse=r.collidepoint(pg.mouse.get_pos()) and not g.theme_dropdown_open
    states=getattr(g,'_hover_states',None)
    if states is None: states=g._hover_states={}
    k=key or (label,r.x,r.y); now=pg.time.get_ticks()
    v,last=states.get(k,(0.0,now-16)); dt=min(100,max(0,now-last));v+=(float(mouse)-v)*(1-math.exp(-dt/65));states[k]=(v,now)
    if len(states)>300: states.clear()
    c=mix(base,hover,v); edge=border or t['menu_btn_border']
    if primary or v>.05:
        for n in (10,6,3):
            pg.draw.rect(s,mix(t['bg_menu'],edge,(.13 if primary else .04)+v*.16),r.inflate(n*2,n*2),1,border_radius=12+n)
    pg.draw.rect(s,c,r,border_radius=9)
    pg.draw.rect(s,mix(edge,hover,v*.35),r,1,border_radius=9)
    text(s,label,pt or max(14,round(16*g.ui_scale)),ink(c),r.center,True,'center',r.width-12)


def menu(g):
    t=g.current_theme;s=g.screen;w,h=g.width,g.height
    background(g,'bg_menu'); a=t['menu_subtitle']; fg=t['text_primary']; muted=t['text_muted']
    q=min(w/1280,h/720); px=int(w*.07); top=int(h*.19)
    text(s,'SPRINT 03  /  SYMULATOR PLANOWANIA',16*q,a,(px,top),True)
    text(s,'M.I.R.',81*q,fg,(px,top+int(31*q)),True)
    text(s,'PLANNER',81*q,a,(px,top+int(112*q)),True)
    text(s,'Zaplanuj tydzień. Opanuj chaos.',24*q,fg,(px,top+int(221*q)),True,max_w=int(w*.43))
    text(s,'Łącz grupy, sale i prowadzących w jeden plan.',16*q,muted,(px,top+int(258*q)),max_w=int(w*.44))
    bh=max(40,int(53*q)); bw=int(w*.32); by=int(h*.64)
    g.menu_start_btn_rect=pg.Rect(px,by,bw,bh);g.menu_exit_btn_rect=pg.Rect(px,by+bh+int(13*q),bw,bh)
    button(g,g.menu_start_btn_rect,'ROZPOCZNIJ GRĘ  →',t['menu_btn_bg'],t['menu_btn_hover'],a,True,20*q,'start')
    button(g,g.menu_exit_btn_rect,'Zakończ grę',t['panel_bg'],t['day_cell_bg'],t['panel_border'],False,16*q,'exit')
    # Animowana miniatura planu, bez ingerencji w mechanikę rozgrywki.
    r=pg.Rect(int(w*.54),int(h*.18),int(w*.40),int(h*.64));panel(s,r,t['panel_bg'],t['panel_border'],18)
    text(s,'CENTRUM PLANOWANIA',15*q,a,(r.x+int(24*q),r.y+int(20*q)),True)
    text(s,'PODGLĄD  /  5 DNI',12*q,muted,(r.right-int(22*q),r.y+int(23*q)),False,'topright')
    gr=pg.Rect(r.x+int(22*q),r.y+int(75*q),r.width-int(44*q),r.height-int(140*q)); cw=gr.width/5; rh=gr.height/9
    for j,d in enumerate(('PON','WT','ŚR','CZW','PT')):
        text(s,d,13*q,muted,(int(gr.x+(j+.5)*cw),gr.y-int(11*q)),True,'midbottom')
        for i in range(9):
            rr=pg.Rect(int(gr.x+j*cw),int(gr.y+i*rh),max(1,int(cw)-2),max(1,int(rh)-2));pg.draw.rect(s,mix(t['grid_bg'],a,.025*(i%2)),rr,border_radius=3)
    secs=pg.time.get_ticks()/1000
    blocks=[(0,0,3,'ALG',t['badge_wyklad']),(1,3,2,'LAB',t['badge_lab']),(2,1,3,'PROJ',t['badge_projekt']),(3,4,3,'ĆW',t['badge_cwiczenia']),(4,2,2,'LAB',t['badge_lab']),(0,6,2,'ĆW',t['badge_cwiczenia']),(2,6,2,'ALG',t['badge_wyklad'])]
    for i,(j,row,n,lab,c) in enumerate(blocks):
        p=.5+.5*math.sin(secs*1.4-i*.7); rr=pg.Rect(int(gr.x+j*cw)+2,int(gr.y+row*rh)+2,max(5,int(cw)-6),max(8,int(n*rh)-5))
        panel(s,rr,mix(t['panel_bg'],c,.48+p*.11),mix(c,a,.18*p),6)
        pg.draw.line(s,c,(rr.x+3,rr.y+5),(rr.x+3,rr.bottom-5),3)
        text(s,lab,13*q,fg,rr.center,True,'center',rr.width-8)
    scan=int(gr.y+(secs*.14%1)*gr.height);pg.draw.line(s,mix(t['grid_bg'],a,.65),(gr.x,scan),(gr.right,scan),1)
    text(s,'5 dni  /  15-minutowe sloty  /  ocena 0–100',13*q,muted,(r.x+int(22*q),r.bottom-int(26*q)),False,'midleft',r.width-44)
    text(s,'INŻYNIERIA OPROGRAMOWANIA  •  WMiI UWM',13*q,muted,(px,int(h*.91)),True)
    text(s,'Wojciech Buzanowski  •  Mikołaj Brzozowski  •  Kamila Ignatowska  •  Grzegorz Cichecki',12*q,muted,(px,int(h*.95)),max_w=int(w*.88))
    g.draw_theme_selector_in_menu()


DIFFICULTY={'akademiastartu':(0,'TRENING'), 'tydzienplanisty':(1,'ŁATWY'), 'pierwszysemestr':(2,'ŚREDNI'), 'testowy':(3,'ZAAWANSOWANY'), 'wysokiestawki':(4,'TRUDNY'), 'koszmarplanisty':(5,'EKSPERCKI')}

def level_meta(path,slug):
    def count(name):
        try:
            with open(Path(path)/name,encoding='utf-8-sig',newline='') as f: return sum(1 for row in csv.DictReader(f,delimiter=';') if any(row.values()))
        except (OSError,ValueError,csv.Error): return None
    return {'groups':count('wymaganezajeciadlagrupy.csv'),'lessons':count('zajecia.csv'),'difficulty':DIFFICULTY.get(slug,(6,'MOD'))[1]}


def card_columns(count,cols,rows=2):
    whole,rem=divmod(count,cols*rows)
    return whole*cols+min(cols,rem)


def levels(g):
    t=g.current_theme;s=g.screen;w,h=g.width,g.height;q=min(w/1280,h/720); a=t['menu_subtitle'];muted=t['text_muted']; fg=t['text_primary']
    background(g,'bg_level_select');margin=int(w*.045);gap=max(10,int(16*q)); top=int(h*.17);bottom=int(h*.85);vw=w-2*margin
    text(s,'WYBIERZ WYZWANIE',33*q,fg,(margin,int(h*.05)),True)
    text(s,f'{len(g.levels_list)} scenariuszy  /  wybierz poziom i zaplanuj tydzień',16*q,muted,(margin,int(h*.115)))
    if g.level_status_message: text(s,g.level_status_message,14*q,a,(w-margin,int(h*.12)),True,'topright',int(w*.43))
    cols=3 if w>=1000 else 2; rows=2;cw=(vw-gap*(cols-1))//cols;ch=(bottom-top-gap)//rows
    viewport=pg.Rect(margin,top,vw,bottom-top)
    total_cols=card_columns(len(g.levels_list),cols,rows);content_w=max(0,total_cols*(cw+gap)-gap)
    g.max_level_scroll_x=max(0,content_w-vw);g.level_scroll_x=max(0,min(g.level_scroll_x,g.max_level_scroll_x));g.level_card_buttons=[]
    g.level_scrollbar_track=pg.Rect(margin,bottom+int(10*q),vw,max(9,int(12*q)))
    # Pierwsze trzy pozycje w pierwszym wierszu, kolejne trzy pod nimi; dodatkowe mody po prawej.
    s.set_clip(viewport)
    for i,lvl in enumerate(g.levels_list):
        page,local=divmod(i,cols*rows); row,col=divmod(local,cols); col+=page*cols
        r=pg.Rect(margin+col*(cw+gap)-g.level_scroll_x,top+row*(ch+gap),cw,ch)
        if not r.colliderect(viewport):continue
        diff=lvl.get('difficulty','MOD'); c={'ŁATWY':(53,216,169),'TRENING':(91,179,247),'ŚREDNI':(247,195,82),'ZAAWANSOWANY':(172,144,255),'TRUDNY':(255,118,133),'EKSPERCKI':(239,82,120)}.get(diff,a)
        hover=r.collidepoint(pg.mouse.get_pos()) and viewport.collidepoint(pg.mouse.get_pos());panel(s,r,mix(t['level_card_bg'],c,.07 if hover else .025),c if hover else t['level_card_border'],12)
        p=max(10,int(15*q));pg.draw.rect(s,c,(r.x+3,r.y+12,3,r.height-24),border_radius=2)
        text(s,f'{i+1:02d}  /  {diff}',13*q,c,(r.x+p,r.y+p),True)
        title=lvl['title'].split(' | ',1)[-1];text(s,title,22*q,fg,(r.x+p,r.y+p+int(24*q)),True,max_w=r.width-2*p)
        gr=lvl.get('groups'); le=lvl.get('lessons'); stats=f'{gr} grup • {le} wpisów zajęć' if gr is not None and le is not None else 'Własny scenariusz'
        text(s,stats,13*q,muted,(r.x+p,r.y+p+int(55*q)),max_w=r.width-2*p)
        bh=max(32,int(38*q));btn=pg.Rect(r.x+p,r.bottom-p-bh,r.width-2*p,bh)
        desc_y=r.y+p+int(79*q);f=font(13*q);lh=f.get_height()+2;lines=wrap(lvl['opis'],f,r.width-2*p);n=max(0,(btn.y-desc_y-6)//lh)
        for j,line in enumerate(lines[:n]):
            if j==n-1 and len(lines)>n:line+=' …'
            text(s,line,13*q,muted,(r.x+p,desc_y+j*lh),max_w=r.width-2*p)
        best=getattr(g,'records',{}).get(lvl['folder_name']);lab='ROZPOCZNIJ  →' if best is None else f'REKORD {best:.0f}/100  •  GRAJ →'
        button(g,btn,lab,t['menu_btn_bg'],t['menu_btn_hover'],c,False,14*q,key='level'+lvl['folder_name'])
        click=r.clip(viewport)
        if click.width>0 and click.height>0:g.level_card_buttons.append((click,lvl))
    s.set_clip(None)
    if not g.levels_list:text(s,'Brak poziomów. Dodaj scenariusz w Mod Studio.',20*q,fg,viewport.center,True,'center')
    if g.max_level_scroll_x:
        track=g.level_scrollbar_track;pg.draw.rect(s,t['scrollbar_bg'],track,border_radius=5);handle=g._get_level_scrollbar_rect(*track)
        if handle:pg.draw.rect(s,a,handle,border_radius=5)
    g.level_back_btn_rect=pg.Rect(margin,int(h*.91),int(205*q),max(30,int(38*q)))
    button(g,g.level_back_btn_rect,'←  MENU',t['panel_bg'],t['day_cell_bg'],t['panel_border'],pt=15*q)
    text(s,'F5  Odśwież poziomy   •   Kółko / ← →  Przewijaj',14*q,muted,(w-margin,g.level_back_btn_rect.centery),False,'midright')


def tile(s,r,color,theme,selected=False,dragging=False):
    c=mix(color,theme['panel_bg'],.72);edge=mix(color,theme['text_primary'],.08)
    if selected or dragging:pg.draw.rect(s,theme['selection_outline'],r.inflate(5,5),2,border_radius=9)
    pg.draw.rect(s,c,r,border_radius=7);pg.draw.rect(s,mix(c,edge,.45),r,1,border_radius=7)
    pg.draw.line(s,edge,(r.x+2,r.y+6),(r.x+2,r.bottom-6),3)
    pg.draw.line(s,mix(c,theme['text_primary'],.08),(r.x+8,r.y+1),(r.right-8,r.y+1))
    return ink(c)


def progress(g):
    t=g.current_theme;s=g.screen;r=g.btn_przeslij_do_oceny_rect; x=g.grid_start_x+12; w=r.x-x-28
    if w<130:return
    total=len(g.draggable_items);placed=sum(i.is_placed for i in g.draggable_items);assigned=sum(i.is_placed and i.zajecie.nauczyciel is not None and i.zajecie.sala is not None for i in g.draggable_items)
    target=assigned/max(1,total);now=pg.time.get_ticks();v,last=getattr(g,'_progress',(0,now-16));v+=(target-v)*(1-math.exp(-min(100,max(0,now-last))/130));g._progress=(v,now)
    text(s,f'PLAN  {placed}/{total}  •  KOMPLETNE {assigned}/{total}',max(11,14*g.ui_scale),t['text_primary'],(x,r.y+2),True,max_w=w)
    track=pg.Rect(x,r.bottom-7,w,6);pg.draw.rect(s,t['scrollbar_bg'],track,border_radius=3)
    if v>0:pg.draw.rect(s,t['menu_subtitle'],(track.x,track.y,max(1,int(track.width*v)),track.height),border_radius=3)


def effects(g):
    # Wykrywa zmianę położenia bez zmieniania reguł gry; efekty nie mają obszarów klikalnych.
    now=pg.time.get_ticks(); t=g.current_theme;s=g.screen
    current={id(i):(i.placed_col,i.placed_row) for i in g.draggable_items if i.is_placed}
    old=getattr(g,'_visual_positions',{}); flashes=getattr(g,'_flashes',{})
    for key,pos in current.items():
        if old.get(key)!=pos:flashes[key]=now
    g._visual_positions=current;g._flashes={k:v for k,v in flashes.items() if now-v<480 and k in current}
    for i in g.draggable_items:
        born=g._flashes.get(id(i));
        if born is None or not g._czy_kafelek_widoczny_na_siatce(i):continue
        r=i.get_grid_rect(g.scroll_y,g.grid_start_x,g.grid_start_y,g.day_col_width,g.slot_height);p=(now-born)/480
        c=mix(t['menu_subtitle'],t['grid_bg'],p);pg.draw.rect(s,c,r.inflate(int(p*12),int(p*12)),max(1,int(3*(1-p))),border_radius=8)
        for j in range(6):
            angle=j*math.tau/6; rr=12+27*p; px=int(r.centerx+math.cos(angle)*rr);py=int(r.centery+math.sin(angle)*rr);pg.draw.circle(s,c,(px,py),max(1,int(3*(1-p))))


def records_path():return Path(__file__).resolve().parent/'rekordy.json'

def read_records(path=None):
    try:
        obj=json.loads(Path(path or records_path()).read_text(encoding='utf-8'))
        return {k:float(v) for k,v in obj.items() if isinstance(k,str) and isinstance(v,(int,float)) and 0<=v<=100} if isinstance(obj,dict) else {}
    except (OSError,ValueError,TypeError):return {}


def record(g,score,path=None):
    # Nie zapisujemy wyniku niekompletnego planu jako rekordu.
    if not g.draggable_items or not all(i.is_placed and i.zajecie.nauczyciel and i.zajecie.sala for i in g.draggable_items):return
    key=Path(g.current_level_dir).name; data=g.records
    if score<=data.get(key,-1):return
    data[key]=round(score,2);g.new_record=True
    try:
        p=Path(path or records_path());tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');tmp.replace(p)
    except OSError:pass


def transition(g):
    now=pg.time.get_ticks();key=g.screen_state
    if getattr(g,'_transition_state',None)!=key:
        g._transition_state=key;g._transition_start=now
    elapsed=now-g._transition_start
    if elapsed>=230:return
    if getattr(g,'_transition_surface',None) is None or g._transition_surface.get_size()!=(g.width,g.height):
        g._transition_surface=pg.Surface((g.width,g.height)).convert()
    shade=g._transition_surface;shade.fill(g.current_theme['bg_menu']);shade.set_alpha(round(220*(1-elapsed/230)**2));g.screen.blit(shade,(0,0))
