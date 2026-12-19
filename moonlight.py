"""Regenerate the profile with Python 3.10+, fonttools and brotli."""
from pathlib import Path
from html import escape
from math import sin, hypot
from random import Random
from collections import defaultdict
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

ROOT = Path(__file__).parent
ART = ROOT / "art"
ART.mkdir(exist_ok=True)
fonts = [TTFont(ROOT / "fonts" / (name + ".woff2")) for name in ("pixelify-sans", "jersey-10")]
cream, lilac, pink, aqua = "#fff6de", "#c9baff", "#ffb3cb", "#86e9ea"
ink = "#101129"


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []
        self.glyphs = {}
        self.add = self.parts.append

    def rect(self, x, y, w, h, color):
        self.add(f'<path fill="{color}" d="M{x} {y}h{w}v{h}h{-w}Z"/>')

    def text(self, x, y, value, size, color=cream, face=0, limit=None, center=False):
        font = fonts[face]
        glyphs = font.getGlyphSet()
        run = []
        advance = 0
        for char in value:
            key = f"g{face}_{ord(char)}"
            glyph = glyphs[font.getBestCmap()[ord(char)]]
            if char != " ":
                if key not in self.glyphs:
                    pen = SVGPathPen(glyphs)
                    glyph.draw(pen)
                    self.glyphs[key] = pen.getCommands()
                run.append(f'<use xlink:href="#{key}" x="{advance}"/>')
            advance += glyph.width
        scale = min(size / font["head"].unitsPerEm, (limit or self.w-x) / advance)
        if center:
            x -= advance * scale / 2
        assert x >= 0 and x + advance * scale <= self.w + .1, value
        self.add(f'<g fill="{color}" transform="translate({x:.2f} {y}) scale({scale:.7f} {-scale:.7f})">{"".join(run)}</g>')

    def save(self, name, alt):
        defs = ''.join(f'<path id="{k}" d="{v}"/>' for k, v in self.glyphs.items())
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img">'
               f'<title>{escape(alt)}</title><defs>{defs}</defs>\n' + '\n'.join(self.parts) + '\n</svg>\n')
        (ART / (name + ".svg")).write_bytes(svg.encode())


def pixels(c, grid):
    # Merge horizontal pixel runs into one path per color.
    paths = defaultdict(list)
    for y, row in enumerate(grid):
        x = 0
        while x < len(row):
            end = x + 1
            while end < len(row) and row[end] == row[x]:
                end += 1
            if row[x]:
                paths[row[x]].append(f'M{x} {y}h{end-x}v1H{x}Z')
            x = end
    for color, runs in paths.items():
        c.add(f'<path fill="{color}" d="{"".join(runs)}"/>')


def animate(c, motion, duration, values):
    if motion:
        c.add(f'<animate attributeName="opacity" values="{values}" dur="{duration}s" repeatCount="indefinite"/>')


def moon(c, cx, cy, r, motion):
    rng = Random(77)
    c.add(f'<g transform="translate({cx-r} {cy-r}) scale({r/32})">')
    for radius, alpha in [(49,.045),(43,.07),(37,.13),(34,.22)]:
        c.add(f'<circle cx="32" cy="32" r="{radius}" fill="#ffdfcb" opacity="{alpha}"/>')
    terrain = [[None]*64 for _ in range(64)]
    pits = [(15,20,7),(24,16,4),(15,30,3),(43,39,8),(36,46,5),(51,29,3),(24,53,3),(40,9,2),(28,35,2),(10,40,4),(31,21,2)]
    for y in range(64):
        for x in range(64):
            d = hypot(x-31.5,y-31.5)
            if d > 32:
                continue
            shade = d + .17*(x+y-63) + rng.uniform(-1,1)
            color = '#fff7d9' if shade < 30 else '#ffdfb9' if shade < 35 else '#ffbea9'
            for a,b,s in pits:
                if hypot(x-a,y-b) < s+rng.uniform(-.8,.8):
                    color = '#ffcea9' if hypot(x-a-1,y-b-1) > s-1 else '#ffe3b9'
            terrain[y][x] = color if d < 31 else '#fff8de'
    pixels(c,terrain)
    c.add('<g opacity=".1"><circle cx="32" cy="32" r="32" fill="#ffffea"/>')
    animate(c,motion,6,'.02;.24;.02')
    c.add('</g></g>')


def landscape(c, mobile, motion):
    rng = Random(45)
    w,h = c.w//3,c.h//3
    cx,cy,r = (138,114,29) if mobile else (254,54,35)
    lake = h-39
    c.add('<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#0b112c"/><stop offset=".45" stop-color="#29205c"/><stop offset=".7" stop-color="#72418c"/><stop offset=".84" stop-color="#ffa1a0"/><stop offset="1" stop-color="#7557aa"/></linearGradient></defs>')
    c.rect(0,0,c.w,c.h,'url(#sky)')
    c.add('<g transform="scale(3)" shape-rendering="crispEdges">')
    for i in range(w//2):
        x,y = rng.randrange(w),rng.randrange(lake-13)
        if (x < (157 if mobile else 173) and y < (78 if mobile else 90)) or hypot(x-cx,y-cy)<r+3:
            continue
        c.add('<g>')
        c.rect(x,y,1,1,rng.choice([cream,lilac,'#9280d8']))
        if i%7 == 0:
            c.add(f'<path stroke="{cream}" d="M{x-1} {y+.5}h3M{x+.5} {y-1}v3"/>')
            animate(c,motion,3+i%5,'1;.22;1')
        c.add('</g>')
    c.add('<g>')
    if motion:
        c.add('<animateTransform attributeName="transform" type="translate" values="0 0;0 -2;0 0" dur="9s" repeatCount="indefinite"/>')
    moon(c,cx,cy,r,motion)
    c.add('</g>')
    if motion:
        # A short meteor crosses the open sky between the name and the moon.
        sx,sy = (97,81) if mobile else (198,14)
        c.add(f'<g transform="translate({sx} {sy})"><g opacity="0">')
        c.add('<animateTransform attributeName="transform" type="translate" values="0 0;-35 17;-35 17" keyTimes="0;0.12;1" dur="11s" repeatCount="indefinite"/>')
        c.add('<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;0.05;0.12;1" dur="11s" repeatCount="indefinite"/>')
        for k in range(9):
            c.add(f'<path d="M{2*k} {-k}h2v1h-2Z" fill="{cream}" opacity="{1-k/10:.1f}"/>')
        c.add('</g></g>')
    for i in range(24):
        x,y = rng.randrange(w),lake-rng.randrange(6,30)
        length = rng.randrange(6,35)
        color = rng.choice(['#ef8fa7','#ac62a1','#8656a4'])
        c.rect(x,y,length,1,color)
        c.rect(x+4,y-1,length//2,1,color)
    grid = [[None]*w for _ in range(h)]
    for layer,(base,light) in enumerate([('#69408c','#d482ac'),('#3c306e','#915c9e'),('#221f4d','#534182')]):
        heights = []
        for x in range(w):
            amp = min(1,abs(x-cx)/52)
            v = (sin(x*.041+layer*4)+.42*sin(x*.117+layer)+.21*sin(x*.285)+.09*sin(x*.73))
            heights.append(lake-int((20-layer*6+v*7)*(amp*.78+.22))-rng.randrange(2))
        for x,top in enumerate(heights):
            for y in range(top,lake):
                slope = heights[max(0,x-(y-top)//2-4)]-top
                grid[y][x] = light if slope>1 and y-top < slope*1.5+rng.randrange(3) else base
    for y in range(lake,h):
        grid[y] = [('#8060a7' if y-lake<4 else '#433879' if y-lake<13 else '#282655')]*w
        for i in range(w//14):
            x = rng.randrange(w)
            for j in range(x,min(x+rng.randrange(1,11),w)):
                grid[y][j] = rng.choice(['#8464ad','#ab70ac','#73569f']) if abs(j-cx)>19 else '#f3a7b0'
    pixels(c,grid)
    for i in range(26):
        x,y = cx+rng.randrange(-15,10),rng.randrange(lake,h)
        c.add('<g>')
        c.rect(x,y,rng.randrange(3,13),1,cream if i%3 else pink)
        animate(c,motion,2+i%4,'0;1;0' if i%2 else '1;.1;1')
        c.add('</g>')
    # Pine silhouettes frame the moonlit inlet.
    for side in (0,1):
        c.add(f'<g transform="translate({w*side} 0) scale({1-2*side} 1)">')
        span = w//2 if not side else w//6
        for x in range(0,span,6):
            fraction = (1-x/span)
            y = h-int(fraction*27+12)
            c.rect(x,y,7,h-y+1,ink)
            height = int((rng.randrange(9,39) if side else rng.randrange(7,30))*fraction)
            for j in range(height):
                b = int(j*.28*(.65+.35*(j%5)/4))
                c.rect(x-b,y-height+j,b*2+1,1,ink)
        c.add('</g>')
    c.add('</g>')


INTRO = "Sahil | Software Engineer | Products, systems and machine learning | University of Toronto, CS 2028 | Toronto, Canada"


def hero(mobile, motion):
    c = Canvas(540,582) if mobile else Canvas(1002,477)
    landscape(c,mobile,motion)
    x = 24 if mobile else 44
    c.text(x,38 if mobile else 48,'TORONTO, CA',21,pink)
    y = 128 if mobile else 168
    for offset,color in [(8,'#75487f'),(4,'#ffadbc'),(0,cream)]:
        c.text(x-3,y+offset,'Sahil',139 if mobile else 177,color,1)
    c.text(x,y+51 if mobile else y+57,'Software Engineer',49 if mobile else 58,cream,1)
    c.text(x,y+84 if mobile else y+96,'Products, systems & machine learning',23 if mobile else 26,'#ede3ff')
    c.rect(0,c.h-48,c.w,48,ink)
    c.text(x,c.h-16,'University of Toronto  /  CS 2028',23,cream)
    c.save('moon'+('-phone' if mobile else '')+('' if motion else '-still'),INTRO)

# Each row uses its own color ramp and an original 16-pixel sprite.
projects = [
    ("SEC-Document-Copilot", "SEC Document Copilot", "Cites SEC filings in each answer.", "Python + LangGraph", pink, [
        "...wwwwwwww....","...wppppppww...","...wppppppwpw..","...wppppppwww..",
        "...wpddddpppw..","...wppppppppw..","...wpdddddppw..","...wppppppppw..",
        "...wpddppwwwww.","...wppppwdddddw","...wpddpwdwwpdw","...wppppwdpppdw",
        "...wwwwwwdddddw",".........wwwww.","............pww",".............pw"]),
    ("CatalogLift", "CatalogLift", "Finds products despite typos.", "Python + Next.js", aqua, [
        ".....wwwww.....","...wwpppppww...","..wpppdddpppw..",".wppddwwwddppw.",
        ".wpddwddddddpw.","wpddwdddddddpw.","wpddddddddddpw.","wpddddddddddpw.",
        ".wpddddddddppw.",".wppddddddppw..","..wppppppppww..","...wwppppwwppw.",
        ".....wwww..wppw","............wppw",".............wwp","..............ww"]),
    ("DropQueue", "DropQueue", "Reserves limited stock for buyers.", "Rust + PostgreSQL", "#ffc47d", [
        ".......ww......",".....wwppww....","...wwppppppww..",".wwpppwwpppppww",
        ".wppwwppwwppppw",".dwwppppppwwppd",".dpwwpppppppwwd",".dpppwwpppwwdpd",
        ".dpppppwwpdddpd",".dpppppddpdddpd",".dpppppddpdddpd",".dpppppddddddpd",
        "..ddpppddddddp.","....ddpddddpp..","......dddpp....","........p......"]),
    ("SensorLake", "SensorLake", "Syncs camera, lidar and motion data.", "Rust + Arrow", "#8ecaff", [
        ".......w.......","......wpw......","..p...wpw...p..",".p....wpw....p.",
        "p..w..wpw..w..p","p.w...wpw...w.p","p.w...wpw...w.p",".p.w..wpw..w.p.",
        "..p....p....p..","......ppp......",".....p...p.....","....p.....p....",
        "...w.......w...","..wpppppppppw..",".wwwwwwwwwwwww.","..............."]),
    ("FleetSim", "FleetSim", "Reroutes robots past blocked aisles.", "C++ + React", lilac, [
        ".......ww......",".......pp......",".......dd......","...wwwwwwwwww..",
        "..wppppppppppw.",".wpddddddddddpw","pwpddwwddwwddpw","pwpddwpddwpddpw",
        "pwpddddddddddpw",".wppppppppppppw","..wwwwwwwwwwww.","....pp....pp...",
        "..wwwwwwwwwwww.",".pddpddpddpdddp",".pddpddpddpdddp","..pppppppppppp."]),
    ("ChipForge", "ChipForge", "Simulates AI chips cycle by cycle.", "Python + C", "#a0edb2", [
        "...p..p..p..p...","...w..w..w..w...","..wwwwwwwwwwww..","ppwppppppppppwpp",
        "..wpddddddddpw..","..wpdwwwwwwdpw..","ppwpdwppppwdpwpp","..wpdwppppwdpw..",
        "..wpdwppppwdpw..","ppwpdwppppwdpwpp","..wpdwwwwwwdpw..","..wpddddddddpw..",
        "ppwppppppppppwpp","..wwwwwwwwwwww..","...p..p..p..p...","...p..p..p..p..."])
]

tech = [
    ("Languages", ["Python","TypeScript","JavaScript","SQL","Go","Rust","C","C++","Java","Dart","Kotlin","Swift"],pink),
    ("Web & apps", ["React","Next.js","Node.js","FastAPI","Axum","React Native","Expo","Tauri"],aqua),
    ("Data & AI", ["PostgreSQL","SQLite","pgvector","Arrow","LangGraph","OpenAI API","NumPy","scikit-learn"],lilac),
    ("Build & test", ["Docker","Git","CMake","Cargo","pytest","Playwright","Vitest","GitHub Actions"],"#ffc47d")
]


def card(project, mobile):
    repo,title,desc,stack,color,sprite = project
    c = Canvas(540,145) if mobile else Canvas(1002,106)
    c.rect(0,0,c.w,c.h,'#191936')
    c.rect(0,c.h-3,c.w,3,'#34305a')
    c.rect(0,0,5,c.h-3,color)
    c.add('<g transform="translate(22 19) scale(4)" shape-rendering="crispEdges">')
    palette = {'.':None,'p':color,'w':cream,'d':'#524877'}
    pixels(c,[[palette[k] for k in row] for row in sprite])
    c.add('</g>')
    c.text(105,46,title,43,cream,1)
    if mobile:
        c.text(105,77,stack,23,color)
        c.text(22,120,desc,24,'#e1e1fc',limit=496)
    else:
        c.text(105,81,desc,25,'#e1e1fc',limit=602)
        c.text(728,62,stack,22,color,limit=201)
    c.add(f'<path transform="translate({c.w-55} 34)" fill="{color}" d="M0 0h26v26h-5V10h-5v5h-5v5H6v5H1v-6h5v-5h5V9h5V5H0Z"/>')
    c.save(repo+('-phone' if mobile else ''),f'{title}. {desc} {stack}')


def heading(title, mobile):
    c = Canvas(540 if mobile else 1002,76)
    c.rect(0,0,c.w,c.h,ink)
    c.add(f'<path fill="{pink}" d="M31 19h6v10h5v5h9v6h-9v5h-5v10h-6V45h-5v-5h-9v-6h9v-5h5Z"/>')
    c.text(66,53,title,46,cream,1)
    end = 422 if title.startswith('Highlighted') else 254
    c.rect(end,37,c.w-end-25,3,'#524877')
    c.rect(c.w-31,34,9,9,lilac)


    c.save(('featured' if title.startswith('Highlighted') else 'tech')+('-phone' if mobile else ''),title)


def toolkit(mobile):
    w = 540 if mobile else 1002
    cols = 3 if mobile else 4
    y = 0
    c = Canvas(w,1000)
    for title,items,color in tech:
        row_count = (len(items)+cols-1)//cols
        height = (65 if mobile else 24) + row_count*51
        c.rect(0,y,w,height,'#191936')
        c.rect(0,y,5,height,color)
        c.text(22,y+42 if mobile else y+height//2+12,title,37,color,1)
        left = 16 if mobile else 226
        step = (w-left-12)//cols
        for i,item in enumerate(items):
            if mobile and len(items) - (i//cols)*cols == 2:
                step = (w-left-12)//2
            x = left + step*(i%cols)
            top = y + (57 if mobile else 12) + i//cols*51
            c.rect(x,top,step-8,43,'#262549')
            c.rect(x,top+40,step-8,3,'#413969')
            c.text(x+step/2-4,top+29,item,23,cream,limit=step-21,center=True)
        y += height+5
    c.h = y-5
    c.save('tools'+('-phone' if mobile else ''),'; '.join(t+': '+', '.join(items) for t,items,_ in tech))


def button(title,color):
    c = Canvas(196,58)
    c.rect(0,5,196,48,color)
    c.rect(5,0,186,58,color)
    c.rect(5,5,186,43,'#292448')
    c.text(18,37,title,37,cream,1)
    c.add(f'<path fill="{color}" d="M152 15h21v21h-5V25h-5v5h-5v5h-5v-5h5v-5h5v-5h-11Z"/>')
    c.save(title,title)


def picture(name,alt):
    phone = '(max-width: 600px)'
    reduce = '(prefers-reduced-motion: reduce)'
    sources = [(phone,'-phone')]
    if name == 'moon':
        sources = [(reduce+' and '+phone,'-phone-still'),(reduce,'-still')] + sources
    markup = ''.join(f'<source media="{media}" srcset="./art/{name}{suffix}.svg" />' for media,suffix in sources)
    return f'<picture>{markup}<img src="./art/{name}.svg" width="100%" alt="{escape(alt)}" /></picture>'


def generate():
    for mobile in (False,True):
        for motion in (False,True):
            hero(mobile,motion)
        for project in projects:
            card(project,mobile)
        heading('Highlighted projects',mobile)
        heading('Tech I use',mobile)
        toolkit(mobile)
    button('Portfolio',pink)
    button('LinkedIn',aqua)
    lines = [picture('moon',INTRO), '',
             '<p align="center">',
             '  <a href="https://sahilregonda.com/"><img src="./art/Portfolio.svg" width="136" alt="Portfolio" /></a>',
             '  <a href="https://www.linkedin.com/in/sahilrr/"><img src="./art/LinkedIn.svg" width="136" alt="LinkedIn" /></a>',
             '</p>', '', '<div>', picture('featured','Highlighted projects')+'<br />']
    for repo,title,desc,stack,_,_ in projects:
        art = picture(repo,f'{title}. {desc} {stack}')
        lines.append(f'<a href="https://github.com/Shmy1234/{repo}">{art}</a><br />')
    lines.extend([picture('tech','Tech I use')+'<br />',
                  picture('tools','; '.join(t+': '+', '.join(items) for t,items,_ in tech)),
                  '</div>', ''])
    (ROOT / 'README.md').write_bytes('\n'.join(lines).encode())


if __name__ == '__main__':
    generate()
