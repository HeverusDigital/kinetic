#!/usr/bin/env python3
"""Verificação do site KINETIC em navegador real."""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROME = "/home/administrator/.hermes/tools/chromium-1254/chrome-linux64/chrome"
BASE = Path("/home/administrator/Sites/Kinetic")
URL = (BASE / "index.html").as_uri()
SHOTS = Path("/tmp/kn")
SHOTS.mkdir(exist_ok=True)
ERROS = []


def info(pg, nome):
    d = pg.evaluate("""() => ({
      cards: document.querySelectorAll('.card').length,
      sizes: document.querySelectorAll('.size').length,
      reviews: document.querySelectorAll('.review').length,
      faq: document.querySelectorAll('.faq details').length,
      count: document.getElementById('cd-s').textContent,
      star: document.getElementById('cartCount').textContent,
      overflow: document.documentElement.scrollWidth - window.innerWidth,
      imgsQuebradas: [...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.getAttribute('src')).map(i => i.currentSrc),
      docH: document.documentElement.scrollHeight,
      ld: JSON.parse(document.querySelector('script[type="application/ld+json"]').textContent)['@graph'].map(x => x['@type'])
    })""")
    print(f"[{nome}]", json.dumps(d, ensure_ascii=False))
    return d


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"])
        pg = b.new_page(viewport={"width": 1440, "height": 950})
        pg.on("pageerror", lambda e: ERROS.append("pageerror: " + str(e)))
        pg.on("console", lambda m: ERROS.append("console: " + m.text) if m.type == "error" else None)
        pg.add_init_script("window.__opened=null; window.open=(u)=>{window.__opened=u};")
        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(1800)
        info(pg, "desktop")
        pg.screenshot(path=str(SHOTS / "d-topo.png"))

        # adicionar sem escolher tamanho
        pg.click("[data-add='k-01-volt']")
        pg.wait_for_timeout(300)
        print("sem tamanho:", pg.inner_text("[data-add='k-01-volt']"), "| sacola:", pg.inner_text("#cartCount"))

        # escolher 42 e adicionar
        pg.click("#k-01-volt .size[data-tam='42']")
        pg.wait_for_timeout(200)
        pg.click("[data-add='k-01-volt']")
        pg.wait_for_timeout(600)
        print("add:", pg.evaluate("(() => ({aberto: document.getElementById('drawer').classList.contains('is-on'), n: document.getElementById('cartCount').textContent, total: document.getElementById('total').textContent, itens: document.querySelectorAll('.ci').length}))()"))

        # + quantidade
        pg.click("[data-mais='0']")
        pg.wait_for_timeout(300)
        print("qtd+:", pg.inner_text("#total"), "| count:", pg.inner_text("#cartCount"))

        # adicionar segundo produto
        pg.click("#closeCart")
        pg.wait_for_timeout(300)
        pg.click("#k-03-ice .size[data-tam='40']")
        pg.click("[data-add='k-03-ice']")
        pg.wait_for_timeout(500)
        print("dois itens:", pg.inner_text("#total"), "| itens:", pg.evaluate("document.querySelectorAll('.ci').length"))
        print("frete:", pg.inner_text("#shipTxt"))

        # checkout
        pg.click("#checkout")
        pg.wait_for_timeout(400)
        url = pg.evaluate("window.__opened || ''")
        print("checkout:", url[:80], "| wa.me:", "wa.me" in url, "| total na msg:", "Total" in url)

        pg.screenshot(path=str(SHOTS / "d-sacola.png"))
        pg.click("#closeCart")
        pg.wait_for_timeout(400)

        # FAQ
        pg.click(".faq details:nth-child(2) summary")
        pg.wait_for_timeout(300)
        print("faq aberto:", pg.evaluate("document.querySelectorAll('.faq details')[1].open"))

        # screenshots de seções
        pg.evaluate("document.querySelectorAll('.reveal').forEach(e=>e.classList.add('in'))")
        pg.wait_for_timeout(500)
        for y in range(0, 9000, 700):
            pg.evaluate(f"window.scrollTo(0,{y})")
            pg.wait_for_timeout(80)
        for sel, nome in [("#drop", "d-drop"), ("#tecnologia", "d-tech"), ("#avaliacoes", "d-rev"), ("#kit", "d-kit"), ("#faq", "d-faq")]:
            top = pg.evaluate(f"document.querySelector('{sel}').offsetTop")
            pg.evaluate(f"window.scrollTo(0,{top}-10)")
            pg.wait_for_timeout(600)
            pg.screenshot(path=str(SHOTS / f"{nome}.png"))
        pg.evaluate("window.scrollTo(0,0)")
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(SHOTS / "d-full.png"), full_page=True)

        # mobile
        m = b.new_page(viewport={"width": 390, "height": 844}, is_mobile=True)
        m.on("pageerror", lambda e: ERROS.append("mobile pageerror: " + str(e)))
        m.goto(URL, wait_until="load")
        m.wait_for_timeout(1600)
        info(m, "mobile")
        m.screenshot(path=str(SHOTS / "m-topo.png"))
        m.click("#burger")
        m.wait_for_timeout(400)
        print("menu:", m.evaluate("document.getElementById('nav').classList.contains('open')"))
        m.screenshot(path=str(SHOTS / "m-menu.png"))
        m.click("#burger")
        m.wait_for_timeout(300)
        top = m.evaluate("document.querySelector('#drop').offsetTop")
        m.evaluate(f"window.scrollTo(0,{top}-10)")
        m.wait_for_timeout(600)
        m.screenshot(path=str(SHOTS / "m-drop.png"))
        b.close()

    # SEO: arquivos e JSON-LD
    for f in ["robots.txt", "sitemap.xml", "llms.txt", "og-image.jpg"]:
        print(f"{f}:", "ok" if (BASE / f).exists() else "FALTANDO")

    print("ERROS:", ERROS or "nenhum")
    return 1 if ERROS else 0


if __name__ == "__main__":
    sys.exit(main())
