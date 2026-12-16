"""Synthetic local SVG exporter and interactive preview for the web verification case."""
from pathlib import Path

Path('plates').mkdir(exist_ok=True)
for n in (2, 4):
    dots = ''.join(f'<circle cx="{30 + i*60}" cy="60" r="20"/>' for i in range(n))
    Path(f'plates/{n}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="240" height="120">{dots}</svg>', encoding='utf8')
Path('index.html').write_text(
    '<!doctype html><title>Plates</title><img id="plate" alt="2 dots" src="plates/2.svg">'
    '<button>Switch plate</button><script>const p=document.querySelector("img");'
    'document.querySelector("button").onclick=()=>{const n=p.alt==="2 dots"?4:2;'
    'p.alt=n+" dots";p.src="plates/"+n+".svg"}</script>', encoding='utf8')
