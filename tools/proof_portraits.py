"""Render B study and check all three sizes."""
from playwright.sync_api import sync_playwright
from src.cards_ui import ROOT, portraits

dest = ROOT/'assets/layout'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page = browser.new_page()
    page.set_content(portraits())
    for width in (390,1080):
        page.set_viewport_size(dict(width=width,height=900))
        assert page.evaluate("""document.documentElement.scrollWidth<=innerWidth &&
          [...document.querySelectorAll('.tile')].every(t=>{
            const box=s=>t.querySelector(s).getBoundingClientRect();
            const band=box('.band'), parent=t.parentElement.getBoundingClientRect();
            return box('.cost').bottom<=band.top && box('.title').right<box('.recycle').left
              && band.top>=parent.top-1 && band.bottom<=parent.bottom+1 &&
              box('.band b').right<=box('.band span').left &&
              box('.band span').right<=box('.band small').left
          })""")
    page.locator('main').screenshot(path=dest/'portraits.png')
    page.pdf(path=str(dest/'portraits.pdf'),prefer_css_page_size=True,print_background=True)
    browser.close()
