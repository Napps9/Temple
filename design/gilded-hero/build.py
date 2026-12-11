import math, pathlib
here = pathlib.Path(__file__).parent
hero = (here / 'hero.svgfrag').read_text()

def flag(field, w=440):
    rays = ''
    cx, cy = 300, 642
    for i in range(25):
        a = math.radians(182 + i * 176 / 24); a2 = math.radians(182 + i * 176 / 24 + 3.0); R = 1000
        rays += f'<path d="M{cx} {cy} L{cx+R*math.cos(a):.1f} {cy+R*math.sin(a):.1f} L{cx+R*math.cos(a2):.1f} {cy+R*math.sin(a2):.1f} Z"/>'
    strands = ''.join(f'<path d="M{x} 8 V{46 if (x//7)%2 else 41}"/>' for x in range(4, 600, 7))
    vb = (-24, -40, 648, 1000); h = w * vb[3] / vb[2]
    return f'''<svg width="{w}" height="{h:.0f}" viewBox="{' '.join(map(str, vb))}">
 <rect x="-12" y="-30" width="624" height="14" rx="7" fill="url(#goldV2)"/>
 <circle cx="-8" cy="-23" r="14" fill="url(#goldV2)"/><circle cx="608" cy="-23" r="14" fill="url(#goldV2)"/>
 <rect x="0" y="-16" width="600" height="916" fill="{field}"/>
 <clipPath id="c{field[1:]}"><rect x="44" y="44" width="512" height="598"/></clipPath>
 <g clip-path="url(#c{field[1:]})" fill="url(#goldV2)" opacity="{.10 if field != '#0E0E10' else .13}">{rays}</g>
 <use href="#frame" width="600" height="900"/>
 <use href="#hero" x="70" y="98" width="460" height="656" style="color:{field}"/>
 <g transform="translate(0 900)"><rect x="0" y="0" width="600" height="8" fill="url(#goldV2)"/><g stroke="#C99A3A" stroke-width="3.4">{strands}</g><g stroke="#F1D27E" stroke-width="1.2" opacity=".7">{strands}</g></g>
</svg>'''

def tile(field, size, kind='full'):
    frame = '<rect x="10" y="10" width="180" height="180" rx="36" fill="none" stroke="url(#goldV2)" stroke-width="2"/>' if kind == 'full' and size >= 96 else ''
    art = {'full': f'<use href="#hero" x="30" y="20" width="140" height="160" style="color:{field}"/>',
           'bust': f'<use href="#heroBust" x="14" y="14" width="172" height="172" style="color:{field}"/>',
           'shield': f'<use href="#shieldOnly" x="30" y="30" width="140" height="140" style="color:{field}"/>'}[kind]
    return f'<svg width="{size}" height="{size}" viewBox="0 0 200 200"><rect width="200" height="200" rx="44" fill="{field}"/>{frame}{art}</svg>'

B, R = '#0E0E10', '#8F1D22'
def cell(inner, cap): return f'<div style="display:flex;flex-direction:column;align-items:center">{inner}<div class="cap">{cap}</div></div>'
tiles = ''.join([
    cell(tile(B, 200), 'Full statue'),
    cell(tile(R, 200, 'bust'), 'Crest &amp; shield'),
    cell(f'<div style="display:flex;gap:14px;align-items:flex-end">{tile(B,64,"bust")}{tile(R,64,"bust")}{tile(B,32,"shield")}{tile(R,32,"shield")}{tile(B,16,"shield")}{tile(R,16,"shield")}</div>', '64 px crest &middot; 32 / 16 px shield'),
])
s = (here / 'sheet.html').read_text().replace('HERO', hero).replace('FLAG_BLACK', flag(B)).replace('FLAG_RED', flag(R)).replace('TILES', tiles)
s = s.replace('.row{display:flex;gap:56px', '.row{display:flex;gap:72px')
(here / 'sheet.out.html').write_text(s)
