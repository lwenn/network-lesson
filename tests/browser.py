"""Optional browser tests. Requires Playwright and Chromium."""
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from serve import create_server


def run(browser, url, width):
    errors, requests = [], []
    page = browser.new_page(viewport={"width": width, "height": 850})
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda r: requests.append(r.url))
    page.set_default_timeout(8000)
    page.goto(url + "#p74")
    page.wait_for_function("prevN === 158")
    assert page.locator("section").count() == 227
    assert page.locator("#list17 a").count() == 23
    assert page.locator("#nav .subs a").count() == 180
    assert page.evaluate("all('figure img').every(i=>i.complete && i.naturalWidth)")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    assert all(r.startswith((url, "data:")) for r in requests)
    page.click("#openSearch")
    page.fill("#q", "17.11.10")
    page.click("#results a")
    page.wait_for_function("prevN === 177")
    page.evaluate('jump("#eniLab")')
    page.select_option("#eniCase", "2")
    page.check("#eniMissing")
    assert "eth0" in page.inner_text("#eniResult")
    page.evaluate('jump("#grLab")')
    page.select_option("#grFault", "stale")
    assert "10.0.1.19" in page.inner_text("#grResult")
    page.evaluate('jump("#pathLab")')
    page.select_option("#pathStyle", "node")
    assert "OUTPUT" in page.inner_text("#pathResult")
    page.select_option("#pathStyle", "bpf")
    assert "connect()" in page.inner_text("#pathResult")
    page.evaluate('jump("#route-sim")')
    page.check("#with32")
    assert page.inner_text("#winner").endswith("/32")
    page.evaluate('jump("#nat-view")')
    page.select_option("#nat0", "1")
    page.select_option("#nat1", "1")
    assert "SYN+ACK" in page.inner_text("#natOut")
    if width > 1000:
        page.click("#downloads summary")
        with page.expect_download() as download:
            page.click("#download17")
        expected = ROOT / "site/downloads/linux-network-kubernetes.pdf"
        assert download.value.path().read_bytes() == expected.read_bytes()
    assert page.locator("#listA a").count()==8
    assert page.locator("#list6 .nested").count()==7
    for query, expected in [("6.4",41),("6.4.2",43),("A.4",128),("net.ipv4.tcp_fin_timeout",128),("net.netfilter.nf_conntrack_tcp_timeout_established",131)]:
        page.click("#openSearch")
        page.fill("#q",query)
        page.locator("#results a").first.click()
        page.wait_for_function("prevN === "+str(expected))
    assert page.locator("#listA [aria-current]").get_attribute("href")=="#a-7"
    page.evaluate('jump("#tcpClinic")')
    page.wait_for_function("prevN === 48")
    for i,first,second in [(0,"wire","wire"),(1,"worker","host"),(2,"peer","peer"),(3,"edge","host")]:
        page.select_option("#clinicCase",str(i))
        for j,key in enumerate([first,second]):
            if j: page.check("#clinicExtra")
            page.select_option("#clinicChoice",key)
            page.click("#clinicCheck")
            assert "正确" in page.inner_text("#clinicExplain")
            assert page.locator(page.locator("#clinicExplain a").get_attribute("href")).count()==1
    page.evaluate('jump("#s13-14")')
    page.wait_for_function("prevN===124")
    assert page.locator("#next").get_attribute("href")=="#a-1"
    page.evaluate('jump("#a-8")')
    page.wait_for_function("prevN===132")
    assert page.locator("#next").get_attribute("href")=="#p49"
    page.click("#downloads summary")
    with page.expect_download() as download:
        page.click("#downloadTcp")
    expected=ROOT / "site/downloads/linux-network-tcp-sysctl.pdf"
    assert download.value.path().read_bytes()==expected.read_bytes()
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.goto(url+"assets/stage2.html")
    assert page.locator("article").count()==21
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.click("aside a[href$='#s6-4']")
    page.wait_for_url("**/index.html#s6-4")
    page.wait_for_function("typeof prevN!=='undefined' && prevN===41")
    assert not errors, errors
    page.close()
    print("PASS: browser width", width)


if __name__ == "__main__":
    with create_server(0) as httpd, sync_playwright() as playwright:
        Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM") or None)
            for width in (1440, 390):
                run(browser, f"http://127.0.0.1:{httpd.server_port}/", width)
            browser.close()
        finally:
            httpd.shutdown()

