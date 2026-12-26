from pathlib import Path

page = Path("index.html")
original = page.read_bytes().decode("utf-8")
source = original

style = """<style id="marketplace-feature-style">
.marketplace-feature{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.75fr);align-items:center;gap:clamp(26px,5vw,64px);margin:24px auto 44px;padding:clamp(24px,4vw,48px);border:1px solid var(--line);border-radius:28px;background:linear-gradient(120deg,var(--paper) 48%,#eee4d4);box-shadow:var(--shadow);scroll-margin-top:124px}
.marketplace-feature .eyebrow{letter-spacing:.15em;margin:0 0 12px}
.marketplace-feature h2{font-size:clamp(34px,4.1vw,54px);line-height:1.09;margin:0 0 16px}
.marketplace-feature h3{font-size:clamp(24px,2.6vw,34px);margin:16px 0 8px;color:var(--olive)}
.marketplace-feature p{color:#514436;line-height:1.65;margin:0 0 16px;max-width:55ch;font-size:16px}
.marketplace-feature .marketplace-terms{background:#fffaf2;border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:20px 0;color:var(--ink)}
.marketplace-feature .marketplace-terms p{margin:0}
.marketplace-actions{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
.marketplace-actions .cta{margin:0;background:#40543c;color:#fff;text-align:center;line-height:1.3}
.marketplace-actions .cta:hover{background:#2f412b}
.marketplace-actions .marketplace-secondary{display:inline-block;padding:14px 18px;border:1px solid #a59a87;border-radius:999px;font-weight:700;color:var(--ink);text-align:center;line-height:1.3;background:var(--paper)}
.marketplace-actions .marketplace-secondary:hover{border-color:var(--olive);background:#eee8d9}
.marketplace-feature a:focus-visible{outline:3px solid var(--olive);outline-offset:4px}
.marketplace-feature figure{margin:0;min-width:0;justify-self:center;width:100%;max-width:340px}
.marketplace-feature img{width:100%;height:auto;border-radius:18px;box-shadow:0 9px 24px rgba(74,48,31,.16)}
.project-links .marketplace-quick-link{background:#40543c;border-color:#40543c;color:#fff}
.project-links .marketplace-quick-link:hover{background:#2f412b}
@media(max-width:760px){.marketplace-feature{grid-template-columns:minmax(0,1fr);margin:20px auto 34px;padding:clamp(20px,5vw,30px)}.marketplace-feature figure{max-width:320px}.marketplace-feature h2{font-size:34px}}
@media(max-width:460px){.marketplace-actions{flex-direction:column;align-items:stretch}.marketplace-actions a{width:100%}}
</style>
"""

section = """<section class="wrap marketplace-feature" id="marketplace" aria-labelledby="marketplace-title">
  <div>
    <p class="eyebrow">NUEVA SECCIÓN EN NUESTRA TIENDA</p>
    <h2 id="marketplace-title">Marketplace Muy Nuestro</h2>
    <p>Explora nuestro espacio de compras desde Puerto Rico. Encuentra recursos digitales para la familia, el hogar y el aprendizaje, además de nuestra nueva selección de prendas y accesorios.</p>
    <h3>Moda y accesorios</h3>
    <p>Descubre collares, pantallas, pulseras y conjuntos para complementar tu estilo o elegir un detalle especial.</p>
    <div class="marketplace-terms">
      <p><strong>Artículos por pedido.</strong> Antes de completar la compra confirmaremos disponibilidad y precio. Envío y manejo por correo regular a Puerto Rico y Estados Unidos: <strong>$5 por pedido.</strong></p>
    </div>
    <div class="marketplace-actions">
      <a class="cta" href="https://tienda.vivemuynuestro.com/moda">Explorar Moda y accesorios</a>
      <a class="marketplace-secondary" href="https://tienda.vivemuynuestro.com/catalogo">Ver todo el Marketplace</a>
    </div>
  </div>
  <figure>
    <img src="assets/marketplace-moda-muy-nuestro.webp" width="840" height="1050" alt="Nueva sección Moda y accesorios de Muy Nuestro: conjunto de perlas, pulsera trenzada y pulsera con medallón floral" loading="lazy" decoding="async">
  </figure>
</section>
"""

if 'id="marketplace"' not in source:
    def replace_unique(old, new):
        global source
        if source.count(old) != 1:
            raise SystemExit(f"No se encontró un punto de inserción único: {old[:80]}")
        source = source.replace(old, new, 1)
    replace_unique("</head>", style + "</head>")
    quick = '<div class="wrap project-links" aria-label="Novedades de Muy Nuestro">'
    replace_unique(quick, quick + '<a class="marketplace-quick-link" href="#marketplace">Marketplace · Moda y accesorios</a>')
    agenda = '<section class="wrap agenda-administrativa" id="agenda-administrativa"'
    replace_unique(agenda, section + agenda)
    old_desc = '<meta content="Muy Nuestro: ideas reales para el hogar, familia, mascotas, plantas, jardín y recursos para una vida cotidiana más bonita y sencilla." name="description"/>'
    replace_unique(old_desc, '<meta content="Muy Nuestro: recursos para el hogar, familia, mascotas, comunicación y aprendizaje. Explora nuestro Marketplace de Puerto Rico, moda y accesorios." name="description"/>')
    old_caption = '<p class="renew-caption">Productos digitales · Compra en Payhip · Detalles antes de elegir</p>'
    replace_unique(old_caption, '<p class="renew-caption">Recursos digitales · Compra en Payhip · Marketplace Muy Nuestro</p>')

assert source.count('id="marketplace"') == 1
assert source.count('id="marketplace-feature-style"') == 1
assert source.count('href="#marketplace"') == 1
assert source.count('href="https://tienda.vivemuynuestro.com/moda"') == 1
assert 'href="https://tienda.vivemuynuestro.com/catalogo"' in source
assert source.count('src="assets/marketplace-moda-muy-nuestro.webp"') == 1
assert Path("assets/marketplace-moda-muy-nuestro.webp").is_file()
assert source.endswith(original[-500:])
if source != original:
    page.write_bytes(source.encode("utf-8"))
    print("Espacio del Marketplace añadido de forma segura.")
else:
    print("La sección ya existe; no se duplicó.")
