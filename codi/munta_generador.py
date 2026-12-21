"""Refà el generador a partir de generador_plantilla.html + motor.js + icones.json + fonts.
Escriu ../index.html si existeix (repositori web) o ../generador.html (carpeta local)."""
import pathlib, re
import base64
A = pathlib.Path(__file__).resolve().parent; r = lambda n: (A / n).read_text(encoding="utf-8")
b = lambda n: base64.b64encode((A / "fonts" / n).read_bytes()).decode()
css = ("@font-face{font-family:NGMichroma;src:url(data:font/woff2;base64," + b("michroma-latin-400-normal.woff2") + ")}@font-face{font-family:NGInter;font-weight:100 900;src:url(data:font/woff2;base64," + b("inter-latin-wght-normal.woff2") + ")}")
m = r("motor.js").replace("if(typeof module!=='undefined')module.exports=NG;", "")
h = r("generador_plantilla.html").replace("__MOTOR__", m).replace("__FONTS__", css).replace("__ICONS__", r("icones.json").replace("</", "<\\/")).replace("__LOGO__", re.search(r"const LP='([^']+)'", m).group(1))
desti = A.parent / ("index.html" if (A.parent / "index.html").exists() else "generador.html")
desti.write_text(h, encoding="utf-8"); print(desti.name, len(h) // 1024, "KB")
