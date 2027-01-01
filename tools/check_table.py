"""Browser smoke test for the local C2 table."""
from http.server import ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright
from src.table import Handler, ROOT, DECK, card, CSS


class Quiet(Handler):
    def log_message(self,*args):
        pass


with ThreadingHTTPServer(('127.0.0.1',0),Quiet) as server, sync_playwright() as p:
    Thread(target=server.serve_forever,daemon=True).start()
    browser = p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page = browser.new_page()
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    for width in (1280,390):
        page.set_viewport_size(dict(width=width,height=900))
        page.set_content(f'<style>{CSS}</style><div class="grid">'+''.join(map(card,DECK))+'</div>')
        assert page.locator('.face').count()==200
        assert page.evaluate("""Array.from(document.querySelectorAll('.face')).every(f=>{
          const box=s=>f.querySelector(s).getBoundingClientRect();
          return box('.cost').bottom <= box('.band').top && box('.title').right < box('.recycle').left
        })""")
        page.goto(f'http://127.0.0.1:{server.server_port}/?seed=42')
        assert page.locator('.entry').count()==7
        if width==1280:
            assert page.locator(".entry").evaluate_all("els=>new Set(els.map(e=>e.offsetTop)).size===1")
            page.screenshot(path=ROOT/'assets/layout/play.png',full_page=True)
        page.locator('.zoom').first.click()
        page.locator('.pin').click()
        page.locator('.zoom').nth(1).click()
        assert page.locator('dialog .tile').count()==2
        page.keyboard.press('Escape')
        for i in range(150):
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
            if '対戦終了' in page.locator('body').inner_text():
                break
            page.evaluate("Array.from(document.querySelectorAll('[name=keep]')).slice(0,3).forEach(b=>b.click())")
            with page.expect_navigation(wait_until='domcontentloaded'):
                page.locator('button[name=move]').first.evaluate('b=>b.click()')
        else:
            raise AssertionError('Game incomplete')
        assert page.locator('.stack article').count()>0
        print(width,i,page.locator('h2').inner_text())
    assert not errors,errors
    browser.close()
    server.shutdown()
