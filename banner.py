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
            name = "banner" + ("-mobile" if mobile else "") + ("" if motion else "-still")
            data = "\n".join(build(mobile, motion)) + "\n"
            (ROOT / (name + ".svg")).write_bytes(data.encode())
