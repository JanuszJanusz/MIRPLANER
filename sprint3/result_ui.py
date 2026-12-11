"""Dedicated results screen; scoring remains in main.py."""
import pygame as pg
import visual_ui as ui

def layout(g):
    w,h=g.width,g.height
    r=pg.Rect(0,0,min(w-40,int(w*.88)),min(h-36,int(h*.91)))
    r.center=(w//2,h//2)
    q=min(r.width/900,r.height/600)
    p=max(12,int(22*q)); header=int(195*q); footer=int(64*q)
    view=pg.Rect(r.x+p,r.y+header,r.width-2*p-18,r.height-header-footer)
    track=pg.Rect(view.right+8,view.y,8,view.height)
    return r,q,p,view,track

def draw(g):
    s=g.screen;t=g.current_theme;r,q,p,view,track=layout(g)
    fg=t['text_primary']; muted=t['text_muted']; accent=t['menu_subtitle']; base=t['panel_bg']; green=(53,210,157); red=(255,113,139); amber=(247,193,90)
    def txt(label,pt,color,pos,bold=False,anchor='topleft',width=None):
        ui.text(s,label,max(10,pt*q),color,pos,bold,anchor,width)
    def scorecolor(v):return green if v>=80 else amber if v>=50 else red
    def bar(rect,value,c):
        pg.draw.rect(s,ui.mix(base,fg,.12),rect,border_radius=4)
        n=round(rect.width*max(0,min(100,value))/100)
        if n:pg.draw.rect(s,c,(rect.x,rect.y,n,rect.height),border_radius=4)
    dim=pg.Surface((g.width,g.height),pg.SRCALPHA);dim.fill((0,0,0,190));s.blit(dim,(0,0))
    ui.panel(s,r,base,t['panel_border'],18);g.overlay_box_rect=r
    pg.draw.line(s,accent,(r.x+p,r.y+2),(r.right-p,r.y+2),2)
    txt('M.I.R. PLANNER  /  RAPORT KOŃCOWY',13,accent,(r.x+p,r.y+p),True)
    txt('Wynik planowania',30,fg,(r.x+p,r.y+p+int(21*q)),True)
    results=g.ostatnie_wyniki_wszystkich_grup
    avg=sum(x.punkty_koncowe for x in results)/max(1,len(results)); low=min((x.punkty_koncowe for x in results),default=0)
    elapsed=max(0,pg.time.get_ticks()-getattr(g,'_overlay_open_tick',0)); anim=min(1,elapsed/650);anim=1-(1-anim)**3
    cards=[('ŚREDNI WYNIK',f'{avg*anim:.1f} / 100',scorecolor(avg)),('NAJNIŻSZY WYNIK',f'{low} / 100',scorecolor(low)),('GRUPY ZALICZONE',f'{sum(x.punkty_koncowe>=50 for x in results)} / {len(results)}',accent)]
    gap=max(8,int(12*q)); cw=(r.width-2*p-2*gap)//3; cy=r.y+int(82*q); ch=int(78*q)
    for i,(label,value,c) in enumerate(cards):
        cr=pg.Rect(r.x+p+i*(cw+gap),cy,cw,ch);ui.panel(s,cr,ui.mix(base,c,.065),ui.mix(t['panel_border'],c,.35),10)
        txt(label,12,muted,(cr.x+10,cr.y+8),True,width=cw-20);txt(value,27,c,(cr.x+10,cr.y+int(26*q)),True,width=cw-20)
        if i==0:bar(pg.Rect(cr.x+10,cr.bottom-10,cw-20,4),avg*anim,c)
    txt('SZCZEGÓŁY GRUP',13,muted,(view.x,view.y-int(23*q)),True)
    if getattr(g,'new_record',False):txt('NOWY REKORD',13,green,(view.right,view.y-int(23*q)),True,'topright')
    # Compute full variable-height report before drawing; same geometry drives scrolling.
    f=ui.font(max(10,15*q)); lh=f.get_height()+3; rows=[]; height=0
    for result in results:
        details=[]
        for item in result.pozycje:
            lines=ui.wrap(item.opis,f,max(40,view.width-int(130*q))) or ['']
            details.append((item,lines))
        card_h=int(66*q)+sum(max(int(30*q),len(lines)*lh+10) for _,lines in details)+ (int(28*q) if not details else 0)+10
        rows.append((result,details,height,card_h));height+=card_h+gap
    g.max_overlay_scroll_y=max(0,height-gap-view.height);g.overlay_scroll_y=max(0,min(g.overlay_scroll_y,g.max_overlay_scroll_y))
    s.set_clip(view)
    for result,details,offset,card_h in rows:
        y=view.y+offset-g.overlay_scroll_y; cr=pg.Rect(view.x,y,view.width,card_h)
        if not cr.colliderect(view):continue
        c=scorecolor(result.punkty_koncowe);ui.panel(s,cr,ui.mix(base,t['grid_bg'],.25),t['panel_border'],10)
        txt('GRUPA  '+result.grupa,18,fg,(cr.x+12,y+9),True,width=cr.width//2)
        txt(f'{result.punkty_koncowe}/100   •   Ocena {result.ocena_studencka:.1f}',17,c,(cr.right-12,y+9),True,'topright',cr.width//2)
        bar(pg.Rect(cr.x+12,y+int(39*q),cr.width-24,5),result.punkty_koncowe,c)
        yy=y+int(60*q)
        if not details:txt('Brak uchybień i dodatkowych pozycji.',15,green,(cr.x+12,yy))
        for j,(item,lines) in enumerate(details):
            rh=max(int(30*q),len(lines)*lh+10);color=green if item.punkty>0 else red if item.punkty<0 else muted
            if j%2==0:pg.draw.rect(s,ui.mix(base,fg,.035),(cr.x+6,yy,cr.width-12,rh),border_radius=5)
            badge=pg.Rect(cr.x+12,yy+4,int(82*q),max(20,int(22*q)));pg.draw.rect(s,ui.mix(base,color,.20),badge,border_radius=5)
            txt(f'{item.punkty:+d} pkt',13,color,badge.center,True,'center',badge.width-4)
            for k,line in enumerate(lines):txt(line,15,fg,(badge.right+10,yy+5+k*lh),width=cr.right-badge.right-22)
            yy+=rh
    s.set_clip(None)
    if g.max_overlay_scroll_y:
        pg.draw.rect(s,t['scrollbar_bg'],track,border_radius=4);handle=g.get_overlay_scrollbar_rect()
        if handle:pg.draw.rect(s,accent,handle,border_radius=4)
    fy=view.bottom+int(10*q); pg.draw.line(s,t['panel_border'],(r.x+p,fy),(r.right-p,fy))
    g.overlay_close_btn_rect=pg.Rect(r.right-p-int(205*q),fy+int(8*q),int(205*q),int(36*q))
    ui.button(g,g.overlay_close_btn_rect,'WRÓĆ DO PLANU',t['menu_btn_bg'],t['menu_btn_hover'],accent,True,15*q,key='result_close')
    txt('Kółko myszy: szczegóły  •  ESC: powrót',13,muted,(r.x+p,g.overlay_close_btn_rect.centery),False,'midleft',g.overlay_close_btn_rect.x-r.x-p-10)
