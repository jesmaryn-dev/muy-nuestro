"""Añade enlaces comerciales sin reserializar ni sustituir el HTML original.
El cambio se limita a inserciones adyacentes a enlaces existentes, navegación y sitemap.
Ejecutar desde la raíz del repositorio.
"""
from pathlib import Path
from html.parser import HTMLParser
from html import escape
import re
import json

ROWS = json.loads(r'''[{"name":"Mi Voz","original":"https://payhip.com/b/ufLFt","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-mi-voz","Ver en Marketplace"]]},{"name":"Colección de 4 kits de pictogramas","original":"https://payhip.com/b/pVj6O","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-pictogramas","Ver en Marketplace"],["https://www.etsy.com/us-es/listing/4632963700/pictogramas-en-espanol-para-rutinas","Comprar en Etsy"]]},{"name":"Mini Kit de Pictogramas","original":"https://payhip.com/b/LHja2","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-mini-kit","Ver en Marketplace"],["https://www.etsy.com/us-es/listing/4633205728/mini-kit-de-pictogramas-en-espanol-o-24","Etsy · De pago"]]},{"name":"Te cuento — Una estrella para los Reyes","original":"https://payhip.com/b/yG1AX","extras":[["https://tienda.vivemuynuestro.com/productos/1627c3c2-8ce6-4c44-b7cd-3be5e021e779","Ver en Marketplace"]]},{"name":"Agenda 2027 — Edición Profesional","original":"https://payhip.com/b/WVA1g","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-agenda","Ver en Marketplace"],["https://www.etsy.com/us-es/listing/4632941264/agenda-2027-en-espanol-o-pdf-imprimible","Comprar en Etsy"],["https://www.amazon.com/dp/B0HXHYCDX5","Amazon · Tapa dura"]]},{"name":"Agenda Administrativa Digital para Emprendedores","original":"https://payhip.com/b/E3fWn","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-agenda-administrativa","Ver en Marketplace"]]},{"name":"365 Momentos 2027 — Edición Clásica","original":"https://payhip.com/b/oDhyd","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-clasica","Ver en Marketplace · Clásica"],["https://www.etsy.com/us-es/listing/4633185461/365-momentos-2027-edicion-clasica-o","Comprar en Etsy · Clásica"]]},{"name":"365 Momentos 2027 — Edición Color","original":"https://payhip.com/b/XJOQZ","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-color","Ver en Marketplace · Color"],["https://www.etsy.com/us-es/listing/4633318089/365-momentos-2027-edicion-color-o-libro","Comprar en Etsy · Color"]]},{"name":"Agenda para Mascotas — PDF","original":"https://payhip.com/b/QwIdO","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-mascotas-pdf","Ver en Marketplace"],["https://www.etsy.com/us-es/listing/4632956201/agenda-para-mascotas-o-pdf-imprimible-y","Comprar en Etsy"]]},{"name":"Agenda Digital para Mascotas","original":"https://payhip.com/b/1JeN7","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-mascotas-interactiva","Ver en Marketplace"],["https://www.etsy.com/us-es/listing/4633595831/agenda-para-mascotas-interactiva-en","Comprar en Etsy"]]},{"name":"Credencial para Mascotas","original":"https://credencial-mascotas-muy-nuestro.muy-nuestro-7873.chatgpt.site/","extras":[["https://payhip.com/b/6pDzl","Payhip · Gratis"],["https://tienda.vivemuynuestro.com/productos/catalog-credencial-mascotas","Ver en Marketplace"],["https://www.etsy.com/us-es/listing/4645067690/credencial-para-mascotas-en-espanol-o","Etsy · De pago"]]},{"name":"Un abrazo de Navidad","original":"https://payhip.com/b/wv815","extras":[["https://tienda.vivemuynuestro.com/productos/catalog-navidad","Ver en Marketplace"],["https://www.etsy.com/us-es/listing/4633778024/tarjeta-navidena-editable-con-fotos","Comprar en Etsy"]]}]''')
MARKER = 'id="mn-commercial-links-style"'
STYLE = """<style id="mn-commercial-links-style">
.mn-commerce-options{display:inline-flex;flex-wrap:wrap;gap:9px;align-items:center;vertical-align:middle;margin:10px 0 4px;max-width:100%}
.mn-commerce-option{display:inline-flex;align-items:center;justify-content:center;min-height:44px;max-width:100%;padding:11px 15px;border:1px solid #a59a87;border-radius:999px;background:var(--paper,#fffaf2);color:#3b2419;font-weight:700;font-size:14px;line-height:1.25;text-align:center;text-decoration:none}
.mn-commerce-option:hover{background:#eee8d9;border-color:#687052}
.mn-commerce-option:focus-visible,.mn-catalog-shortcut:focus-visible{outline:3px solid #687052;outline-offset:3px}
.project-links .mn-catalog-shortcut{background:#40543c;color:#fff;border-color:#40543c}
@media(max-width:460px){.mn-commerce-options{display:flex;width:100%;gap:8px}.mn-commerce-option{flex:1 1 auto;padding:11px 10px}}
</style>
"""
QUICK = '<a class="mn-catalog-shortcut" href="catalogo.html">Catálogo de productos · Dónde comprar</a>'
MODA = '<span class="mn-commerce-options"><a class="mn-commerce-option" href="catalogo.html#moda-accesorios">Ver artículos y enlaces directos</a></span>'
MARKET_MODA = "https://tienda.vivemuynuestro.com/moda"
SITEMAP_LOC = "https://vivemuynuestro.com/catalogo.html"

class Links(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.lines = [0] + [m.end() for m in re.finditer("\\n", source)]
        self.links = []
        self.active = None
        self.quick_at = []
        self.head_at = []
        self.feed(source)
        self.close()
    def pos(self):
        line, col = self.getpos()
        return self.lines[line-1] + col
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a":
            self.active = (attrs.get("href", ""), self.pos())
        if tag == "div" and attrs.get("aria-label") == "Novedades de Muy Nuestro" and "project-links" in attrs.get("class","").split():
            self.quick_at.append(self.pos() + len(self.get_starttag_text()))
    def handle_endtag(self, tag):
        start = self.pos()
        if tag == "a" and self.active:
            href, begin = self.active
            end = self.source.index(">", start) + 1
            self.links.append((href, begin, end))
            self.active = None
        elif tag == "head":
            self.head_at.append(start)

def one(items, description):
    if len(items) != 1:
        raise ValueError(f"Se esperaba una coincidencia única para {description}; halladas: {len(items)}.")
    return items[0]

def match(parser, href):
    return [end for url, _, end in parser.links if url.rstrip("/") == href.rstrip("/")]

def option(url, label):
    return f'<a class="mn-commerce-option" href="{escape(url, quote=True)}">{escape(label)}</a>'

def verify(source, catalog):
    parser = Links(source)
    assert source.count(MARKER) == 1
    assert source.count(QUICK) == 1 and source.count(MODA) == 1
    assert source.count('class="mn-commerce-options"') == len(ROWS) + 1
    for row in ROWS:
        one(match(parser, row["original"]), row["name"] + " enlace original")
        for url, _ in row["extras"]:
            one(match(parser,url), row["name"] + " alternativa")
    cat = Links(catalog)
    for row in ROWS:
        assert any(url.rstrip("/") == row["original"].rstrip("/") for url, _, _ in cat.links)
        for url, _ in row["extras"]:
            assert any(url == href for href, _, _ in cat.links)
    assert catalog.count('class="product"') == 24
    assert len([u for u, _, _ in cat.links if u.startswith("https://tienda.vivemuynuestro.com/productos/")]) == 24
    assert len([u for u, _, _ in cat.links if "/listing/" in u and "etsy.com" in u]) == 10
    assert len([u for u, _, _ in cat.links if u.startswith("https://payhip.com/b/")]) == 12

def patch(source, catalog):
    if MARKER in source:
        verify(source, catalog)
        return source
    parser = Links(source)
    edits = [
        (one(parser.head_at, "cierre de head"), STYLE),
        (one(parser.quick_at, "navegación de novedades"), QUICK),
        (one(match(parser, MARKET_MODA), "sección de moda"), MODA)
    ]
    for row in ROWS:
        end = one(match(parser, row["original"]), row["name"])
        for url, label in row["extras"]:
            if match(parser, url):
                raise ValueError(f"Alternativa ya presente sin marcador: {row['name']} / {url}")
        additions = '<span class="mn-commerce-options">' + "".join(option(u, l) for u,l in row["extras"]) + "</span>"
        edits.append((end, additions))
    assert len({p for p,_ in edits}) == len(edits)
    cursor = 0
    pieces = []
    for pos, addition in sorted(edits):
        pieces.extend((source[cursor:pos], addition))
        cursor = pos
    pieces.append(source[cursor:])
    result = "".join(pieces)
    # Demuestra que las únicas ediciones son inserciones: se puede recuperar exactamente el original.
    restored = result
    for _, addition in edits:
        assert restored.count(addition) == 1
        restored = restored.replace(addition, "", 1)
    assert restored == source
    verify(result,catalog)
    return result

def main():
    page = Path("index.html")
    cat = Path("catalogo.html").read_text(encoding="utf-8")
    original = page.read_bytes().decode("utf-8")
    updated = patch(original,cat)
    assert patch(updated, cat) == updated, "La segunda ejecución debe ser idempotente"
    sitemap = Path("sitemap.xml")
    oldmap = sitemap.read_bytes().decode("utf-8")
    newmap = oldmap
    if SITEMAP_LOC not in oldmap:
        if oldmap.count("</urlset>") != 1:
            raise ValueError("No se encontró cierre único de sitemap.xml")
        newmap = oldmap.replace("</urlset>", '  <url>\\n    <loc>'+SITEMAP_LOC+'</loc>\\n  </url>\\n</urlset>', 1)
    if original != updated:
        page.write_bytes(updated.encode("utf-8"))
    if oldmap != newmap:
        sitemap.write_bytes(newmap.encode("utf-8"))
    print("Verificación: 12 grupos de compra, 24 fichas Marketplace, 10 Etsy, 12 Payhip; HTML previo conservado byte por byte fuera de las inserciones.")
if __name__ == "__main__":
    main()
