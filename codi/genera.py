"""Genera les imatges de NG-FIB a partir de motor.js + peces.json.

  python genera.py                          tot el kit en l'estil oficial (neo)
  python genera.py --plantilla capcalera    només una plantilla
  python genera.py --peca normes            només una peça
  python genera.py --comprova               no escriu res: diu quines imatges canviarien
  python genera.py --sortida C:/altra       escriu en una altra carpeta

Requisits: pip install playwright pillow  i  playwright install chromium  (o tenir Google Chrome)
"""
import argparse, base64, io, json, pathlib, sys
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
CARPETA = {"capcalera": "discord/capcaleres", "esdeveniment": "discord/esdeveniments", "adhesiu": "discord/adhesius",
           "emoji": "discord/emojis", "benvinguda": "discord/benvinguda", "anunci": "comunicacio/anuncis",
           "fitxatge": "comunicacio/nou-membre", "enfrontament": "partits/enfrontament", "resultat": "partits/resultat",
           "alineacio": "partits/alineacio", "mvp": "partits/mvp", "jornada": "upc-league/calendari",
           "classificacio": "upc-league/classificacio", "portada": "xarxes/portades", "destacat": "xarxes/destacats", "fons": "fons"}
NOM_FIX = {"benvinguda": "fons_koya_1024x500"}
LLINDAR = 20  # canvi màxim tolerat (0-255) en qualsevol bloc de 4x4 píxels; per sota és soroll de compressió


def codifica(im, jpg):
    b = io.BytesIO()
    if jpg: im.convert("RGB").save(b, "JPEG", quality=94, subsampling=0, optimize=True)
    else: im.save(b, "PNG", optimize=True)
    return b.getvalue()


def diferencia(vell, nou):
    """El canvi més gran en qualsevol zona petita: detecta una paraula canviada encara que la resta sigui igual."""
    if vell.size != nou.size: return 255
    mida = (max(1, vell.width // 4), max(1, vell.height // 4))
    d = ImageChops.difference(vell.convert("RGBA").resize(mida, Image.BOX), nou.convert("RGBA").resize(mida, Image.BOX))
    return max(x[1] for x in d.getextrema())


def css_fonts():
    b = lambda n: base64.b64encode((AQUI / "fonts" / n).read_bytes()).decode()
    return ("@font-face{font-family:NGMichroma;src:url(data:font/woff2;base64," + b("michroma-latin-400-normal.woff2") + ")}"
            "@font-face{font-family:NGInter;font-weight:100 900;src:url(data:font/woff2;base64," + b("inter-latin-wght-normal.woff2") + ")}")


def obre(p):
    for op in ({}, {"channel": "chrome"}, {"channel": "msedge"}, {"executable_path": "/usr/bin/google-chrome"}):
        try:
            return p.chromium.launch(**op)
        except Exception as e:
            err = e
    sys.exit(f"No trobo cap navegador Chromium: {err}")


def main():
    a = argparse.ArgumentParser(); a.add_argument("--estil", default="neo"); a.add_argument("--plantilla"); a.add_argument("--peca")
    a.add_argument("--sortida"); a.add_argument("--comprova", action="store_true"); a = a.parse_args()
    arrel = pathlib.Path(a.sortida) if a.sortida else AQUI.parent / a.estil
    peces = json.loads((AQUI / "peces.json").read_text(encoding="utf-8")); origen = {}; n = 0; canvis = []
    with sync_playwright() as p:
        nav = obre(p); g = nav.new_page(viewport={"width": 1920, "height": 1920})
        g.on("pageerror", lambda e: print("ERROR de motor.js:", e))
        g.set_content(f"<style>{css_fonts()}*{{margin:0}}html,body{{background:transparent}}svg{{display:block}}</style><div id=d></div>")
        g.add_script_tag(content=(AQUI / "motor.js").read_text(encoding="utf-8") + ";window.NG=NG")
        g.evaluate("i=>NG.setIcons(i)", json.loads((AQUI / "icones.json").read_text(encoding="utf-8")))
        g.evaluate("async()=>{for(const f of ['400 40px NGMichroma','500 40px NGInter','600 40px NGInter','700 40px NGInter','800 40px NGInter'])await document.fonts.load(f);await document.fonts.ready}")
        meta = g.evaluate("()=>Object.fromEntries(Object.entries(NG.TP).map(([k,v])=>[k,{mides:v.mides,camps:v.camps.map(c=>[c[0],c[2]]),clar:!!v.clar}]))")
        for tp, m in meta.items():
            if a.plantilla and tp != a.plantilla: continue
            carp = CARPETA[tp]; jpg = not carp.startswith("discord/")
            for nom, dades in (peces.get(tp) or {"": {}}).items():
                if a.peca and nom != a.peca: continue
                for W, H, suf in m["mides"]:
                    g.evaluate("([t,e,W,H,d])=>{document.getElementById('d').innerHTML=NG.render(t,e,W,H,d)}", [tp, a.estil, W, H, dades])
                    im = Image.open(io.BytesIO(g.screenshot(clip={"x": 0, "y": 0, "width": W, "height": H}, omit_background=m["clar"])))
                    fitxer = NOM_FIX.get(tp) or "-".join(x for x in (nom, suf) if x) or tp
                    fitxer += ".jpg" if jpg else ".png"; desti = arrel / carp / fitxer; n += 1
                    if a.comprova:
                        if not desti.exists(): canvis.append((str(desti.relative_to(arrel)), "falta")); continue
                        dif = diferencia(Image.open(desti), Image.open(io.BytesIO(codifica(im, jpg))))
                        if dif > LLINDAR: canvis.append((str(desti.relative_to(arrel)), f"canvi de {dif} sobre 255"))
                        continue
                    desti.parent.mkdir(parents=True, exist_ok=True)
                    desti.write_bytes(codifica(im, jpg))
                    origen.setdefault(carp, {})[fitxer] = {"plantilla": tp, "estil": a.estil, "mida": [W, H], "dades": {k: dades.get(k, v) for k, v in m["camps"] if k not in ("foto", "img1", "img2")}}
        nav.close()
    for carp, o in origen.items():
        f = arrel / carp / "_origen.json"; ant = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        ant.update(o); f.write_text(json.dumps(ant, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.comprova:
        print(f"{n} imatges revisades, {len(canvis)} amb canvis"); [print("  ", *c) for c in canvis]; sys.exit(1 if canvis else 0)
    print(f"{n} imatges a {arrel}")


main()
