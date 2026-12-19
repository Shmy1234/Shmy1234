"""Build the four GitHub profile headers with Python 3."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFS = """
<defs>
  <linearGradient id="bg" x2="1" y2="1">
    <stop stop-color="#251e33"/><stop offset=".51" stop-color="#0c0c17"/><stop offset="1" stop-color="#1b132b"/>
  </linearGradient>
  <linearGradient id="silver" x2=".85" y2=".65">
    <stop stop-color="#fff1ff"/><stop offset=".55" stop-color="#e9cfee"/><stop offset="1" stop-color="#b197ff"/>
  </linearGradient>
  <linearGradient id="edge">
    <stop stop-color="#7354b9"/><stop offset=".25" stop-color="#f6cffe"/><stop offset=".5" stop-color="#a17aff"/>
    <stop offset=".8" stop-color="#eddcff"/><stop offset="1" stop-color="#7154bd"/>
  </linearGradient>
  <linearGradient id="glass" x2=".7" y2="1">
    <stop stop-color="#9c77da"/><stop offset=".48" stop-color="#4b3475"/><stop offset="1" stop-color="#241942"/>
  </linearGradient>
  <radialGradient id="aura">
    <stop stop-color="#b689ff"/><stop offset=".52" stop-color="#864bfb" stop-opacity=".36"/><stop offset="1" stop-color="#6332cd" stop-opacity="0"/>
  </radialGradient>
  <pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse">
    <circle cx="1" cy="1" r=".95" fill="#b69add" opacity=".19"/>
  </pattern>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="5"/>
  </filter>
</defs>"""


def frame(w, h):
    cut = f"M25 1H{w-25}L{w-1} 25V{h-25}L{w-25} {h-1}H25L1 {h-25}V25Z"
    return f"""
<path d="{cut}" fill="url(#bg)" stroke="#584667"/>
<path d="{cut}" fill="url(#dots)"/>
<path d="M1 88V25L25 1H166 M{w-1} {h-88}v63l-24 24h-141" fill="none" stroke="url(#edge)" stroke-width="2"/>
<path d="M40 66H{w-40}M40 {h-70}H{w-40}" stroke="#ae91d4" opacity=".22"/>"""


def label(x, y, size, value, color="#d9c6f9", weight=400, mono=False, end=False):
    font = "Consolas,monospace" if mono else "Arial,Helvetica,sans-serif"
    spacing = 1.6 if mono else -size * .048 if weight == 700 else 0
    anchor = "end" if end else "start"
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" '
            f'fill="{color}" font-weight="{weight}" letter-spacing="{spacing}" '
            f'text-anchor="{anchor}">{value}</text>')


def identity(mobile, w, h):
    yield label(40, 44, 18, "SHMY1234", "#eee1ff", 700, True)
    yield label(w-40, 44, 16, "TORONTO, CA", mono=True, end=True)
    if mobile:
        yield label(35, 150, 73, "Sahil Regonda", "url(#silver)", 700)
        yield label(40, 202, 33, "Software Engineer", "#faf5ff")
        yield label(40, 244, 25, "Products, systems &amp; machine learning")
    else:
        yield label(40, 190, 116, "Sahil", "#f7f0ff", 700)
        yield label(38, 301, 116, "Regonda", "url(#silver)", 700)
        yield label(45, 369, 38, "Software Engineer", "#f7f0ff")
        yield label(46, 410, 25, "Products, systems &amp; machine learning")
    yield label(40, h-28, 18, "UNIVERSITY OF TORONTO", mono=True)
    yield label(w-40, h-28, 18, "CS / 2028", mono=True, end=True)


def traces(motion):
    for side in (-1, 1):
        yield f'<g transform="scale({side} 1)" fill="none" stroke-linecap="round">'
        for i, run in enumerate([68, 96, 71, 115, 79, 106, 65, 89, 54]):
            y = (i-4)*29
            x = 134 - abs(i-4)*9
            bend = (i-4)*12
            d = f"M{x} {y}h43l{abs(bend)} {bend}h{run}"
            yield f'<path d="{d}" stroke="#9871d8" stroke-width="1.5" opacity=".55"/>'
            yield f'<circle cx="{x+43+abs(bend)+run}" cy="{y+bend}" r="3.2" stroke="#c399fc"/>'
            if motion and i % 2:
                yield f"""<path d="{d}" stroke="#f2ddff" stroke-width="2.4" stroke-dasharray="17 400">
  <animate attributeName="stroke-dashoffset" values="18;-399" dur="5s" begin="-{(i*1.3+side)%5:.1f}s" repeatCount="indefinite"/>
</path>"""
        yield '</g>'


def processor(mobile, motion):
    origin = "translate(310 477) scale(.98)" if mobile else "translate(888 255)"
    yield f'<g transform="{origin}">'
    yield '<ellipse rx="304" ry="225" fill="url(#aura)" opacity=".8"/>'
    yield from traces(motion)
    # A clipped square projected onto each horizontal plane.
    plate = "M-174 -6L-12 -87H12L174 -6V6L12 87H-12L-174 6Z"
    for level, y in enumerate((78, 0, -78)):
        yield f'<g transform="translate(0 {y})" stroke-linejoin="round">'
        yield f'<path d="{plate}" transform="translate(0 14)" fill="#110c26" stroke="url(#edge)" stroke-width="2"/>'
        yield '<path d="M-174 6L-12 87H12L174 6V20L12 101H-12L-174 20Z" fill="#37245c"/>'
        for side in (-1, 1):
            yield f'<g transform="scale({side} 1)" stroke="#c89aff" stroke-width="3">'
            for i in range(16):
                yield f'<path d="M{23+i*9} {85-i*4.5}v7"/>'
            yield '</g>'
        yield f'<path d="{plate}" fill="url(#glass)" stroke="url(#edge)" stroke-width="2.5"/>'
        yield f'<path d="{plate}" transform="scale(.91)" fill="#160e34" fill-opacity=".62" stroke="#ae8bea"/>'
        if level < 2:
            yield f'<path d="{plate}" transform="scale(.79)" fill="#9551ff" filter="url(#glow)"/>'
            yield f'<path d="{plate}" transform="scale(.77)" fill="url(#aura)" stroke="#ffeaff" stroke-width="3"/>'
            yield '<path d="M-125 0L-9 58H9L125 0" fill="none" stroke="#e5cdff" stroke-width="2"/>'
        else:
            yield '<path d="M-123 0L0 -61.5L123 0L0 61.5Z" fill="url(#glass)" stroke="#d9afff"/>'
            yield '<path d="M-123 0L0 -61.5L45 -39L-78 22.5Z" fill="#fff" opacity=".08"/>'
            mark = "M-9 -28H-50L-58 -20V-7L-51 0H-17L-10 7V20L-18 28H-58 M10 28V-28H49L57 -20V-7L49 1H10 M32 1L59 28"
            yield f'<path d="{mark}" transform="scale(1 .78)" fill="none" stroke="#fff4ff" stroke-width="10" stroke-linecap="square"/>'
        yield '</g>'
    yield '</g>'


def build(mobile, motion):
    w, h = (620, 770) if mobile else (1200, 520)
    yield (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
           f'width="{w}" height="{h}" role="img" aria-labelledby="title desc">')
    yield '<title id="title">Sahil Regonda | Software Engineer</title>'
    yield '<desc id="desc">University of Toronto, Computer Science, 2028. A layered processor with the initials SR.</desc>'
    yield DEFS
    yield frame(w, h)
    yield from identity(mobile, w, h)
    yield from processor(mobile, motion)
    yield '</svg>'


if __name__ == "__main__":
    for mobile in (False, True):
        for motion in (False, True):
            name = "sr-processor" + ("-mobile" if mobile else "") + ("" if motion else "-still")
            data = "\n".join(build(mobile, motion)) + "\n"
            (ROOT / (name + ".svg")).write_bytes(data.encode())
