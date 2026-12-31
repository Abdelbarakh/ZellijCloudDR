from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
from functools import partial
import os,json,tempfile
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=root/"dist"))
Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"),args=["--no-sandbox"])
  for width,mode in [(1440,"light"),(1440,"dark"),(390,"light"),(320,"dark")]:
   page=b.new_page(viewport={"width":width,"height":920},accept_downloads=True)
   errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   page.goto(f"http://127.0.0.1:{server.server_port}/")
   page.locator("#theme").wait_for()
   if mode=="light":page.locator("#theme").click()
   page.locator("#sample").click();page.locator("#backup").click()
   page.locator("#snapshot-download").wait_for();page.wait_for_function("!document.querySelector('#snapshot-download').disabled")
   with page.expect_download() as e:page.locator("#snapshot-download").click()
   snap_path=e.value.path();snap=json.loads(Path(snap_path).read_text());assert len(snap["files"])==3
   page.locator("#source-file").set_input_files({"name":"inventory.txt","mimeType":"text/plain","buffer":b"new synthetic inventory"})
   page.wait_for_function("document.querySelector('.metrics').textContent.includes('67%')")
   page.locator("#backup").click();page.wait_for_function("document.querySelector('.metrics').textContent.includes('100%')")
   page.locator("#snapshot-file").set_input_files(str(snap_path))
   page.wait_for_function("document.querySelector('.metrics').textContent.includes('67%')")
   page.locator("#drill").click();page.locator("#result").wait_for()
   assert "3 files recovered" in page.locator("#result").inner_text()
   assert "1 current source" in page.locator("#result").inner_text()
   with page.expect_download() as e:page.get_by_role("button",name="Download",exact=True).first.click()
   assert Path(e.value.path()).read_bytes()==b"id,quantity\nA12,3\nB42,7\n"
   with page.expect_download() as e:page.locator("#export").click()
   report=json.loads(Path(e.value.path()).read_text());assert report["drill"]["recoveredFiles"]==3 and "restored" not in report["drill"]
   page.evaluate("window.scrollTo(0,0)")
   if os.getenv("CAPTURE") and width!=320:page.screenshot(path=root/"assets"/("dashboard-"+("mobile" if width==390 else mode)+".png"),full_page=True)
   page.locator("#failback").click();page.wait_for_function("document.querySelector('.routing').textContent.includes('Primary selected')")
   snap["files"][0]["data"]="AAAA"
   page.locator("#snapshot-file").set_input_files({"name":"corrupt.json","mimeType":"application/json","buffer":json.dumps(snap).encode()})
   page.get_by_role("alert").wait_for();assert "mismatch" in page.get_by_role("alert").inner_text()
   page.locator("#search").fill("never-matches-xyz");assert page.locator("#records tbody tr").count()==0
   page.locator("#search").fill("")
   for lang in ["en","de","fr","ar","es","pt-BR","zh-CN","ja","ko","hi","tr"]:
    page.locator("#language").select_option(lang)
    assert page.locator("html").get_attribute("dir")==("rtl" if lang=="ar" else "ltr")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+2"),(width,lang)
   page.reload();assert page.locator("#language").input_value()=="tr";assert not errors,errors
   page.close()
  b.close()
finally:server.shutdown();server.server_close()
print("4 viewport/theme combinations × 11 locale selections; file version coverage, exact byte download, restore drill, failback, rejected tampering, report export passed")
