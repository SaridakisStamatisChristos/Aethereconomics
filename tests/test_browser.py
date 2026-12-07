import os
import threading
import pytest
from aethereconomics.workbench import LocalServer

@pytest.mark.browser
def test_native_browser_workflow(tmp_path):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        if os.environ.get("AETHER_BROWSER_REQUIRED")=="1":
            pytest.fail("native browser dependency required")
        pytest.skip("optional browser qualification")
    with LocalServer(tmp_path,0) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True)
                page=browser.new_page(viewport={"width":1280,"height":920})
                errors=[]
                page.on("pageerror",lambda e: errors.append(str(e)))
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                page.wait_for_function("document.querySelector('#health').textContent.includes('connected')")
                page.locator("#run").click()
                page.wait_for_function("document.querySelector('#job-status').textContent.includes('completed')")
                assert page.locator("#results svg").count()>=2
                assert "17.5" in page.locator("#results").inner_text()
                page.locator("#project-name").fill("market-test")
                page.locator("#save-project").click()
                page.wait_for_function("document.querySelector('#message').textContent.includes('Saved atomic revision')")
                page.locator("#saved-projects").select_option("market-test")
                page.locator("#load-saved").click()
                page.wait_for_function("document.querySelector('#message').textContent.includes('Loaded saved experiment')")
                page.locator("#pin-baseline").click()
                page.locator("#param-tax").fill("20")
                page.locator("#compare-metric").select_option("quantity")
                page.locator("#compare").click()
                page.wait_for_function("document.querySelector('#job-status').textContent.includes('compare · completed')")
                assert "-2.5" in page.locator("#results").inner_text()
                assert not errors,errors
                browser.close()
        finally:
            server.shutdown();thread.join()
