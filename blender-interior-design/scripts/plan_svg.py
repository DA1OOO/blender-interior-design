# SPDX-License-Identifier: GPL-3.0-or-later
"""Top view of a rectangular blocking model. Coordinates supplied in mm."""
from html import escape
from pathlib import Path

def draw(path, states, reports, cut):
    boxes=[box for parts in states.values() for box in parts.values()]
    x0,y0=[min(obj[1][i] for obj in boxes) for i in (0,1)]
    x1,y1=[max(obj[1][i]+obj[2][i] for obj in boxes) for i in (0,1)]
    scale=min(920/(x1-x0),660/(y1-y0))
    def x(n):return 520+(n-(x0+x1)/2)*scale
    def y(n):return 470-(n-(y0+y1)/2)*scale
    def label(a,b,t,size=16,fill='#172e33',anchor='middle'):
        return f'<text x="{a}" y="{b}" font-size="{size}" text-anchor="{anchor}" fill="{fill}">{escape(str(t))}</text>'
    path=Path(path)
    path.mkdir(parents=True,exist_ok=False)
    for title,parts in states.items():
        gaps=reports[title]['gaps']
        height=925+30*len(gaps)
        s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{height}" font-family="Helvetica,Arial,sans-serif">',
           '<rect width="100%" height="100%" fill="#f9f7f2"/>',
           label(58,50,'SPATIAL STUDY   /   '+title.upper(),22,anchor='start'),
           label(980,50,f'Wall cut {cut:+g} mm',16,anchor='end'),
           label(58,82,'Furniture footprints   •   Dimensions in mm   •   Concept only',16,anchor='start')]
        for role in ('floor','fixture','furniture','wall'):
            for name,(kind,(u,v,z),(w,h,d),color) in parts.items():
                if kind!=role or (kind=='wall' and not z<=cut<z+d):continue
                fill={'floor':'#eee9df','wall':'#203b3d'}.get(kind,'#'+color)
                s.append(f'<rect x="{x(u)}" y="{y(v+h)}" width="{scale*w}" height="{scale*h}" fill="{fill}" stroke="#243f42" stroke-width="1"><title>{escape(name)}</title></rect>')
                if kind in ('fixture','furniture') and scale*w>len(name)*9 and scale*h>25:
                    col='#fff' if sum(bytes.fromhex(color))<405 else '#132b2e'
                    s.append(label(x(u+w/2),y(v+h/2)+5,name,15,col))
        for j,g in enumerate(gaps):
            a,b=g['pair']
            axis=g['axis']
            distance=g['clear_mm']
            value='not aligned' if distance is None else (f"overlap {g['overlap_mm']:g}" if g['overlap_mm'] else f'{distance:g}')
            s.append(label(60,860+30*j,f'{j+1:02d}    {a} / {b}   ({axis})     {value}',18,anchor='start'))
            if not distance or axis=='z': continue
            i=int(axis=='y')
            low,high=sorted((parts[a],parts[b]),key=lambda p:p[1][i])
            u=low[1][i]+low[2][i]
            v=high[1][i]
            k=1-i
            mid=(max(low[1][k],high[1][k])+min(t[1][k]+t[2][k] for t in (low,high)))/2
            ax,ay,bx,by=(x(u),y(mid),x(v),y(mid)) if i==0 else (x(mid),y(u),x(mid),y(v))
            s.append(f'<path d="M{ax} {ay} L{bx} {by}" stroke="#aa3921" stroke-width="2"/>')
            for cx,cy in [(ax,ay),(bx,by)]:
                s.append(f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="#aa3921"/>')
            if distance*scale>55:
                s.append(label((ax+bx)/2,(ay+by)/2-8,f'{distance:g}',17,'#982a18'))
        s.append(label(60,height-38,f"Box overlaps: {len(reports[title]['overlapping_boxes'])}    /    Check actual hardware and moving parts separately.",15,anchor='start'))
        s.append('</svg>')
        (path/(title+'.svg')).write_text('\n'.join(s),encoding='utf-8')
