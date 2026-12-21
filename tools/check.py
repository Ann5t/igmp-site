"""Check a local GitHub Pages build or an existing hosted copy with Chromium."""
from argparse import ArgumentParser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import re
from threading import Thread
from urllib.parse import urldefrag, urljoin
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / 'docs'
ALBUMS = {
    "https://c418.bandcamp.com/album/minecraft-volume-alpha",
    "https://music.apple.com/us/album/remix-rumble-original-soundtrack-from-teamfight-tactics/1834244806",
}


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        # Chrome uses byte ranges to decide whether an MP3 is seekable.
        path = Path(self.translate_path(self.path)).resolve()
        match = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if not match or path.suffix != ".mp3" or not path.is_file() or not path.is_relative_to(ROOT):
            return super().do_GET()
        data = path.read_bytes()
        start = int(match[1])
        end = min(int(match[2] or len(data)-1), len(data)-1)
        if start > end:
            self.send_error(416)
            return
        self.send_response(206)
        self.send_header("Content-Type", "audio/mpeg")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{len(data)}")
        self.send_header("Content-Length", str(end-start+1))
        self.end_headers()
        try:
            self.wfile.write(data[start:end+1])
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass

    def copyfile(self, source, dest):
        try:
            super().copyfile(source, dest)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # A scene change or navigation can cancel media requests.
            pass


def check_recovery(browser, base):
    """Seek before metadata, switch away from a loading clip and retry a failure."""
    page = browser.new_page()
    errors = []
    page.on("pageerror",lambda error: errors.append(str(error)))
    page.goto(base)
    assert page.evaluate("audio.readyState === 0 && audio.paused")
    # Seek again once metadata is available, before the player's queued seek runs.
    position = page.locator("#position")
    position.evaluate("""slider => {
        audio.addEventListener('loadedmetadata', () => {
            slider.value = 16;
            slider.dispatchEvent(new Event('input'));
        }, {capture: true, once: true});
    }""")
    position.press("PageUp")
    page.wait_for_function("audio.currentTime > 0 && !audio.seeking", timeout=5000)
    assert page.evaluate("audio.paused && Math.abs(audio.currentTime - 16) < .1"), "stale seek won"

    waiting = []
    page.route("**/media/lake.mp3", lambda route: waiting.append(route), times=1)
    page.goto(base)
    page.click("#play")
    page.wait_for_selector('#play[aria-busy="true"]', timeout=5000)
    assert waiting and page.evaluate("audio.readyState === 0 && !audio.paused")
    position.press("PageUp")
    position.press("PageUp")
    target = float(position.input_value())
    assert target > 5 and page.evaluate("!audio.paused"), "seek interrupted play"
    waiting.pop().continue_()
    page.wait_for_function("t => !audio.paused && audio.currentTime > t + .2", arg=target, timeout=5000)
    assert not page.locator("#message").inner_text()

    page.route("**/media/night.mp3", lambda route: waiting.append(route))
    page.click("#next")
    page.wait_for_selector('#play[aria-busy="true"]',timeout=5000)
    assert waiting and page.locator("#message").inner_text()
    position.press("PageUp")
    page.click("#next")
    page.wait_for_function("audio.currentSrc.endsWith('rain.mp3') && !audio.paused && audio.currentTime > 0")
    for route in waiting:
        route.abort()
    page.wait_for_function("audio.currentTime > .25")
    assert page.evaluate("audio.currentTime < 3"), "seek carried over to the next preview"
    assert not page.locator("#message").inner_text()
    page.route("**/media/remix.mp3",lambda route: route.abort())
    page.click("[data-demo=remix]")
    page.wait_for_function("!!audio.error")
    page.wait_for_selector("#message:not(:empty)")
    page.unroute("**/media/remix.mp3")
    page.click("#play")
    page.wait_for_function("audio.currentSrc.endsWith('remix.mp3') && audio.currentTime > .05")
    assert not page.locator("#message").inner_text()
    assert not errors, errors
    print("Slow seek, cancelled request and failed clip retry OK.",flush=True)
    page.close()


def check_fallback(browser, base):
    """Keyboard navigation must not reach the covered page in windowed fullscreen."""
    for path, script in [
        ("", "Element.prototype.requestFullscreen = () => Promise.reject(new Error('denied'))"),
        ("en.html", "Object.defineProperty(document, 'fullscreenEnabled', {value: false})"),
    ]:
        page = browser.new_page()
        page.add_init_script(script)
        page.goto(urljoin(base, path))
        page.locator("footer").evaluate("el => el.inert = true")
        page.click("#full")
        page.wait_for_selector("#listen.immersed", timeout=5000)
        for edge, key in [("#position", "Tab"), (".brand", "Shift+Tab")]:
            page.locator(edge).press(key)
            # Chromium may focus browser chrome for one step at a document boundary.
            if page.evaluate("document.activeElement === document.body"):
                page.keyboard.press(key)
            assert page.locator("#listen :focus").count(), (path, key, "focus escaped")
        page.keyboard.press("Escape")
        assert not page.locator("#listen.immersed").count()
        assert page.locator("#full:focus").count()
        page.locator(".brand").press("Shift+Tab")
        assert page.locator(".skip:focus").count()
        assert page.locator("footer").evaluate("el => el.inert")
        page.click("#full")
        page.wait_for_selector("#listen.immersed", timeout=5000)
        page.click(".source-note a")
        page.wait_for_url("**#soundtracks")
        page.locator("[data-demo=rain]").focus()
        assert page.locator("[data-demo=rain]:focus").count()
        page.close()
    print("Fullscreen unavailable or denied, keyboard boundaries and focus restoration OK.", flush=True)


def check_downloads(page, en, published):
    """Check the destination of each visible action, even when two links trade places."""
    release = "https://github.com/Ann5t/IGMP/releases"
    section = page.locator("#download")
    label = section.locator(".edition").inner_text().split(" · ")[-1]
    assert re.fullmatch(r"\d+\.\d+\.\d+-preview\.\d+", label), label
    download = f"{release}/download/v{label}"
    package = f"{download}/IGMP-{label.split('-')[0]}-"
    info = {
        "Release notes" if en else "版本说明": f"{release}/tag/v{label}",
        "Source bundle" if en else "配套源码": package + "Source.zip",
        "SHA-256": download + "/SHA256SUMS.txt",
    }
    refs = section.locator(".release-info a").all()
    assert len(refs) == len(info)
    assert all(a.is_visible() for a in refs), label
    assert {a.inner_text(): a.get_attribute("href") for a in refs} == info, label
    targets = {
        ("Android", "ARM64 APK"): "Android-arm64-v8a.apk",
        ("Android", "x86_64 APK"): "Android-x86_64.apk",
        ("Windows", "Setup" if en else "安装程序"): "Windows-x64-Setup.exe",
        ("Windows", "Portable ZIP" if en else "便携 ZIP"): "Windows-x64.zip",
        ("Linux", "DEB"): "Linux-amd64.deb",
        ("Linux", "tar.gz"): "Linux-x86_64.tar.gz",
    }
    assert section.locator(".package").count() == len(targets)
    assert section.locator(".platform a.package[href]").count() == len(targets)
    if published is not None:
        assert published["isDraft"] is False and published["tagName"] == f"v{label}", label
        sizes = {a["url"]: a["size"] for a in published["assets"]}
        for url in (package + "Source.zip", download + "/SHA256SUMS.txt"):
            assert sizes.get(url, 0) > 0, url
    verb = "Download" if en else "下载"
    for row in section.locator(".platform").all():
        platform = row.locator("h3").inner_text()
        for link in row.locator(".package").all():
            name = link.locator("span").inner_text()
            key = (platform, name)
            assert key in targets, key
            url = package + targets.pop(key)
            assert link.get_attribute("href") == url, (key, url)
            size = link.locator("small").inner_text()
            assert link.get_attribute("aria-label") == f"{verb} {platform} · {name} · {size}", key
            if published is not None:
                assert sizes.get(url, 0) > 0 and size == f"{sizes[url] / 2**20:.1f} MiB", (key, size)
    assert not targets, targets


def check_guide(page, path, published):
    """Catch outdated player steps even when all the links still work."""
    en = "en" in path
    feedback = page.locator('footer a[href="https://github.com/Ann5t/IGMP/issues"]')
    assert feedback.count() == 1 and feedback.is_visible(), (path, "missing feedback link")
    if path.startswith("terms"):
        return
    if path.startswith("privacy"):
        network = page.locator("#text").inner_text()
    else:
        notice = "Original demo · No game audio" if en else "原创示例，非游戏原声"
        assert page.locator("#demo-note").text_content() == notice
        assert page.locator("#play").get_attribute("aria-describedby") == "demo-note"
        assert page.locator("#list .list-head small").text_content() == notice
        assert set(page.locator("#soundtracks a[rel=noreferrer]").evaluate_all(
            "els=>els.map(a=>a.href)")) == ALBUMS
        guide = page.locator("#soundtracks").inner_text()
        for term in (("terms", "Build from source", "stems") if en else ("使用条款", "从源码构建", "分轨")):
            assert term in guide, (path, term)
        check_downloads(page, en, published)
        assert ("Ambience only" if en else "仅漫游") in page.locator(".lake").inner_text()
        assert ("eight players" if en else "八名玩家") in page.locator("#tft").inner_text()
        download = page.locator("#download").inner_text()
        assert ("Confirm and play" if en else "确认并播放") in download
        assert "0.1.23" in download and "r13" in download
        assert ("even offline" if en else "离线也能听") in download
        assert ("one APK" if en else "一个 APK") in download
        assert ("64-bit phones" if en else "64 位手机") in download
        assert page.locator(".mast .get-app").get_attribute("href") == "#download"
        assert ("No game recordings" if en else "不含游戏录音") in page.locator("#download").inner_text()
        steps = page.locator("#tft ol").inner_text()
        for label in (("Local library", "Soundscapes", "Play", "Next match") if en else
                      ("本机声景库", "更换声景", "播放", "下一局")):
            assert label in steps, (path, label)
        shot = page.locator("#tft figure img").first
        assert shot.get_attribute("src") == f"media/library-{'en' if en else 'zh'}.png"
        shot.scroll_into_view_if_needed()
        assert shot.evaluate("async img => { await img.decode(); return img.naturalWidth === 390 && img.naturalHeight === 844 }")
        network = page.locator("#about details").last.text_content()
    promise = "never requests Minecraft audio" if en else "不会请求 Minecraft 音频"
    assert promise in network and "--offline" in network, path


def check_scene_links(page, base):
    # A shared link selects a preview. Only pressing Play may fetch audio.
    for path, value, expected in [
        ("", "rain", "rain"),
        ("en.html", "remix", "remix"),
        ("", "../other", "lake"),
    ]:
        page.goto(urljoin(base, path + "?scene=" + value))
        row = page.locator('.row[aria-pressed="true"]')
        assert row.get_attribute("data-scene") == expected, (path, value)
        assert page.locator("#song").text_content() == row.locator("b").text_content()
        assert page.locator("#audio").get_attribute("src") == f"media/{expected}.mp3"
        assert page.evaluate("audio.paused && audio.currentTime === 0")
        page.wait_for_function("""key => document.querySelector('.art picture:last-child img')
            .currentSrc.endsWith('/'+key+'.webp')""", arg=expected)


def check(browser, base, published):
    page = browser.new_page(reduced_motion="reduce", viewport={"width": 1366, "height": 768})
    page.set_default_timeout(45000 if base.startswith("https:") else 12000)
    errors = []
    urls = set()
    page.on("request", lambda r: urls.add(r.url))
    page.on("response", lambda r: errors.append((r.url, r.status)) if r.status >= 400 else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    check_scene_links(page, base)
    anchors = {}
    internal_links = set()
    for path in ["privacy.html", "terms.html", "privacy-en.html", "terms-en.html", "en.html", "index.html", ""]:
        url = urljoin(base, path)
        response = page.goto(url)
        assert response.ok, (url, response.status)
        anchors[url] = set(page.locator("[id]").evaluate_all("els => els.map(el => el.id)"))
        page.evaluate("document.fonts.ready")
        assert page.evaluate("document.fonts.check('24px Lake')")
        assert page.locator("h1").count() == 1
        if path in ("", "en.html"):
            assert page.locator('#about a[href="https://github.com/Ann5t/IGMP"]').count() == 1
        assert page.locator("html").get_attribute("lang") == ("en" if "en" in path else "zh-CN")
        check_guide(page, path, published)
        for link in page.locator("a").evaluate_all("els=>els.map(e=>e.href)"):
            if link.startswith(base):
                internal_links.add(link)
            else:
                assert link in ALBUMS or link.startswith(("https://github.com/Ann5t", "https://docs.github.com/")), link
        for w,h in [(320,568),(390,844),(740,360),(900,1200),(1280,720),(1440,900)]:
            page.set_viewport_size({"width":w,"height":h})
            assert page.evaluate("document.body.scrollWidth <= innerWidth"), (path,w,h)
            if path in ("", "en.html"):
                page.evaluate("window.scrollTo(0, 0)")
                for link in page.locator("#download .package").all():
                    assert link.is_visible() and link.bounding_box()["height"] >= 44
                for item in ("#play", "#demo-note", ".source-note a", ".get-app"):
                    assert page.locator(item).evaluate("""el => {
                        const r = el.getBoundingClientRect();
                        return r.width && r.height && r.top >= 0 && r.bottom <= innerHeight
                            && el.contains(document.elementFromPoint(r.x+r.width/2, r.y+r.height/2));
                    }"""), (item, path, w, h)
    for link in sorted(internal_links):
        url, target = urldefrag(link)
        assert url in anchors and (not target or target in anchors[url]), link
    assert not [x for x in urls if ".mp3" in x], "audio must be requested only on interaction"
    page.evaluate("window.scrollTo(0, 0)")
    assert page.locator("#audio").evaluate("a=>a.paused")
    print("Both languages, internal links and six viewport sizes OK. No autoplay or speculative audio.",flush=True)
    page.locator("#play").click()
    page.wait_for_function("audio.currentTime>.05 && !audio.paused")
    page.locator("#play").click()
    assert page.locator("#audio").evaluate("a=>a.paused")
    page.locator("#mute").click()
    assert page.evaluate("audio.muted")
    page.locator("#mute").click()
    assert not page.evaluate("audio.muted")
    page.locator("#volume").press("ArrowLeft")
    assert page.evaluate("Math.abs(audio.volume-.64)<.01")
    page.locator("#position").press("End")
    page.wait_for_function("audio.currentTime>45")
    page.locator("#next").click()
    assert page.evaluate("audio.paused")
    page.locator("#position").press("PageUp")
    page.wait_for_function("audio.currentTime > 3")
    assert page.evaluate("audio.paused"), "seeking while paused started playback"
    page.locator("#prev").click()
    assert page.locator("#song").inner_text()=="Golden Hour"
    page.locator("#open-list").click()
    page.keyboard.press("Escape")
    assert not page.locator("#list").is_visible()
    assert page.locator("#open-list").evaluate("el=>el===document.activeElement")
    print("Pause, seek, mute, volume, transport and dialog focus OK.",flush=True)
    scenes = page.locator(".row").evaluate_all("els=>els.map(e=>e.dataset.scene)")
    assert len(scenes) == 7
    for key in scenes:
        page.locator("#open-list").click()
        page.locator(f'.row[data-scene="{key}"]').click()
        page.wait_for_function("""key => audio.currentSrc.endsWith('/'+key+'.mp3') &&
            audio.currentTime>0.05 && !audio.paused &&
            document.querySelector('.art img:last-child') &&
            document.querySelector('.art picture:last-child img').currentSrc.endsWith('/'+key+'.webp')""",arg=key)
        assert page.evaluate("Math.abs(audio.duration-Number(document.getElementById('position').max))<.15"), key
        assert not page.locator("#message").inner_text()
    page.locator("#full").click()
    page.wait_for_selector("#full.on")
    page.wait_for_selector("#listen.quiet",state="attached")
    page.mouse.move(240,147)
    page.wait_for_selector("#listen.quiet",state="detached")
    page.locator("#full").click()
    page.wait_for_selector("#full.on",state="detached")
    page.locator("#full").click()
    page.wait_for_selector("#full.on")
    page.locator(".source-note a").click()
    page.wait_for_selector("#full.on",state="detached")
    page.wait_for_url("**#soundtracks")
    assert page.locator("#soundtracks-title").evaluate("e=>e.getBoundingClientRect().top < innerHeight")
    page.locator('#soundtracks a[href="#listen"]').click()
    page.wait_for_url("**#listen")
    page.locator("[data-demo=rain]").click()
    page.wait_for_function("audio.currentSrc.endsWith('/rain.mp3') && !audio.paused && audio.currentTime>0")
    page.locator("[data-demo=remix]").click()
    page.wait_for_function("audio.currentSrc.endsWith('/remix.mp3') && !audio.paused && audio.currentTime>0")
    assert not errors, errors
    assert all(url.startswith(base) for url in urls), urls
    print("All seven clips and landscapes OK. Fullscreen, idle, wake, and guide links OK.",flush=True)
    page.close()
    mobile = browser.new_page(has_touch=True,is_mobile=True,viewport={"width":390,"height":844})
    mobile.set_default_timeout(45000 if base.startswith("https:") else 12000)
    mobile.on("pageerror",lambda e: errors.append(str(e)))
    mobile.goto(urljoin(base,"en.html"))
    mobile.tap(".source-note a")
    mobile.wait_for_url("**#soundtracks")
    mobile.tap('#soundtracks a[href="#listen"]')
    mobile.wait_for_url("**#listen")
    assert mobile.evaluate("audio.paused && audio.currentTime === 0")
    mobile.tap("#open-list")
    mobile.tap('[data-scene="rain"].row')
    mobile.wait_for_function("audio.currentTime>.05 && !audio.paused && document.querySelector('.art picture:last-child img').currentSrc.endsWith('rain-tall.webp')")
    mobile.tap("#play")
    assert mobile.evaluate("audio.paused")
    mobile.set_viewport_size({"width":844,"height":390})
    mobile.wait_for_function("document.querySelector('.art picture:last-child img').currentSrc.endsWith('rain.webp')")
    mobile.tap("#next")
    mobile.tap("#play")
    mobile.wait_for_function("audio.currentTime>0 && !audio.paused")
    mobile.tap("#mute")
    assert mobile.evaluate("audio.muted")
    assert not errors, errors
    print("Demo labels, soundtrack links, touch controls and rotation OK.",flush=True)
    mobile.close()


if __name__ == "__main__":
    parser=ArgumentParser()
    parser.add_argument("--url",help="base URL of the published site, with trailing slash")
    parser.add_argument("--release",type=Path,help="GitHub release JSON with tagName, isDraft and assets")
    args=parser.parse_args()
    published = None
    if args.release:
        published = json.loads(args.release.read_text(encoding="utf-8-sig"))
        if not isinstance(published, dict):
            parser.error("--release expects a GitHub release object")
    server=None
    if not args.url:
        server=ThreadingHTTPServer(("127.0.0.1",0),partial(Handler,directory=str(ROOT)))
        Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch()
            base = args.url or f"http://127.0.0.1:{server.server_port}/"
            if server:
                check_recovery(browser, base)
            check_fallback(browser, base)
            check(browser, base, published)
            browser.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
