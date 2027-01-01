"""Run python3 -m tools.proof_cards with Playwright and system Chromium."""
from playwright.sync_api import sync_playwright
from src.cards_ui import ROOT, study

dest = ROOT/'assets/layout'
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':1240,'height':900})
    page.set_content(study())
    page.locator('.study').screenshot(path=dest/'comparison.png')
    page.pdf(path=str(dest/'cards.pdf'),prefer_css_page_size=True,print_background=True)
    browser.close()
