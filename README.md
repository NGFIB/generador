# Generador visual de NG-FIB

Eina web per crear les imatges de NG-FIB eSports: tries una plantilla i la mida, escrius els textos i descarregues el PNG.

**Web:** https://ngfib.github.io/generador/

També funciona sense connexió: baixa `index.html` i obre'l amb el navegador. Els textos es recorden al teu navegador i les fotos no surten del teu ordinador.

## Què hi ha

| Camí | Contingut |
| --- | --- |
| `index.html` | El generador, en un sol fitxer. **No s'edita a mà**: es munta a partir de `codi/` |
| `codi/motor.js` | Estils i plantilles. És l'única font del dibuix |
| `codi/peces.json` | Textos de les peces del kit |
| `codi/generador_plantilla.html` | La pàgina: formulari i previsualització |
| `codi/munta_generador.py` | Refà `index.html` |
| `codi/genera.py` | Genera el kit complet d'imatges i comprova si alguna ha canviat |
| `logo/` | Logo en vectorial i imatge de perfil (`ngfib-avatar.png`) |
| `imatges/` | Imatges que fan servir altres serveis per URL. **No es mouen ni es reanomenen**: Koya carrega `benvinguda-koya.png` des d'aquí |

## Fer un canvi

1. `pip install playwright pillow` i tenir Chrome, Edge o `playwright install chromium`.
2. Abans de tocar res: `python codi/genera.py`. Crea `neo/` amb les imatges actuals, que serviran de referència.
3. Fes el canvi a `codi/`.
4. `python codi/genera.py --comprova` diu quines imatges sortirien diferents. Només hi han de sortir les que volies canviar.
5. `python codi/munta_generador.py` refà `index.html`. En pujar-ho a `main`, la web s'actualitza sola.

## Estil

L'estil oficial és **`neo`**. Els altres quatre es conserven com a alternativa.

- **Colors:** fons `#070914`, blau `#2f7bff`, lila `#a24bff`. El degradat va sempre de blau (esquerra) a lila (dreta). Text blanc, secundari `#b7b9dc`, destacat `#c79bff`.
- **Lletra:** Michroma per a títols, noms i xifres, en majúscules. Inter per a la resta.
- **Logo:** el traçat `LP` de `motor.js` no es redibuixa ni es deforma.
- **Idioma:** català, mantenint els anglicismes habituals del gaming.
- **Riot:** les peces de la UPC League porten al peu que no és una competició oficial. No es fan servir logos ni art de Riot.
- **Dades:** els equips, jugadors, dates i marcadors que surten d'entrada són d'exemple.

| Ús | Píxels |
| --- | --- |
| Capçalera de canal | 1200 × 300 |
| Portada d'esdeveniment de Discord | 1600 × 640 |
| Anunci o partit a Discord | 1200 × 675 |
| Publicació d'Instagram | 1080 × 1350 |
| Història, Reel o TikTok | 1080 × 1920, sense text als 250 px de dalt i de baix |
| Emoji / adhesiu de Discord | 128 × 128 / 320 × 320 |

## Llicències de tercers

Michroma i Inter: SIL Open Font License. Icones de Lucide: ISC. Els textos són a `codi/`.
