import os
import threading
from pathlib import Path
import pytest
from aethereconomics.workbench import LocalServer

@pytest.mark.browser
def test_native_browser_workflow(tmp_path):
    try:
        from playwright.sync_api import sync_playwright, expect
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
                external=[]
                def route(r):
                    if r.request.url.startswith(f"http://127.0.0.1:{server.server_port}/"):
                        r.continue_()
                    else:
                        external.append(r.request.url)
                        r.abort()
                page.route("**/*",route)
                page.on("pageerror",lambda e: errors.append(str(e)))
                page.goto(f"http://127.0.0.1:{server.server_port}/")
                expect(page.locator("#health")).to_contain_text("connected",timeout=15000)
                page.locator("#run").click()
                expect(page.locator("#job-status")).to_contain_text("completed",timeout=15000)
                assert page.locator("#results svg").count()>=2
                assert "17.5" in page.locator("#results").inner_text()
                page.locator("#project-name").fill("market-test")
                page.locator("#save-project").click()
                expect(page.locator("#message")).to_contain_text("Saved atomic revision",timeout=15000)
                page.locator("#saved-projects").select_option("market-test")
                page.locator("#load-saved").click()
                expect(page.locator("#message")).to_contain_text("Loaded saved experiment",timeout=15000)
                page.locator("#pin-baseline").click()
                page.locator("#param-tax").fill("20")
                page.locator("#compare-metric").select_option("quantity")
                page.locator("#compare").click()
                expect(page.locator("#job-status")).to_contain_text("compare · completed",timeout=15000)
                assert "-2.5" in page.locator("#results").inner_text()
                with page.expect_download() as downloaded:
                    page.locator("#results a",has_text="Download research ZIP").first.click()
                from aethereconomics.bundles import replay_bundle
                assert replay_bundle(downloaded.value.path())["semantic_match"]
                artifacts=os.environ.get("AETHER_QUALIFICATION_ARTIFACTS")
                if artifacts:
                    page.screenshot(path=str(Path(artifacts)/"workbench.png"),full_page=True)
                # Explicit user CSV mapping, raw-byte identity, bindings and SDK parity.
                import hashlib, json
                from aethereconomics import run
                from aethereconomics.contracts import Result, canonical
                page.locator("#model-search").fill("linear_regression")
                page.get_by_role("button",name="Linear Regression",exact=True).click()
                page.get_by_text("Import and map columns",exact=True).click()
                raw=b"\xef\xbb\xbfx,y\n0,1\n1,3\n2,5\n3,7\n4,9\n5,11\n"
                page.locator("#csv-file").set_input_files({"name":"fixture.csv","mimeType":"text/csv","buffer":raw})
                page.locator("#read-headers").click()
                page.get_by_label("Type for x",exact=True).select_option("number")
                page.get_by_label("Type for y",exact=True).select_option("number")
                page.locator("#import-data").click()
                expect(page.locator("#message")).to_contain_text("Imported 6 rows",timeout=15000)
                assert (tmp_path/"raw"/hashlib.sha256(raw).hexdigest()).read_bytes()==raw
                page.get_by_text("Bind dataset columns to model parameters",exact=True).click()
                page.locator("#bind-parameter").select_option("x")
                page.locator("#bind-dataset").select_option("data")
                page.locator("#bind-columns").select_option("x")
                page.locator("#bind-orientation").select_option("rows")
                page.locator("#add-binding").click()
                page.locator("#bind-parameter").select_option("y")
                page.locator("#bind-dataset").select_option("data")
                page.locator("#bind-columns").select_option("y")
                page.locator("#bind-orientation").select_option("vector")
                page.locator("#add-binding").click()
                page.locator("#run").click()
                expect(page.locator("#job-status")).to_contain_text("run · completed",timeout=15000)
                with page.expect_download() as downloaded_json:
                    page.locator("#results a",has_text="Download result JSON").first.click()
                actual=Result.model_validate_json(Path(downloaded_json.value.path()).read_bytes())
                assert actual.status=="ok",actual.warnings
                assert actual.values["coefficients"]==pytest.approx([1,2])
                assert canonical(actual)==canonical(run(actual.input))
                if artifacts:
                    page.screenshot(path=str(Path(artifacts)/"workbench-data.png"),full_page=True)
                assert not external,external
                assert not errors,errors
                browser.close()
        finally:
            server.shutdown();thread.join()
