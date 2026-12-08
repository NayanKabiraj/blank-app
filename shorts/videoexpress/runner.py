"""Playwright driver for the VideoExpress workflow (system prompt sections 1-3, 6-8). It signs in with the owner's e-mail and password from the repository secrets USERVE and PASSVE (or reuses a
stored Playwright session), and stops at 2FA, CAPTCHA, an upgrade or purchase prompt, and writes a screenshot after every step to output_videoexpress/shots/.

UNTESTED against the live site: the locators in selectors.json are placeholders from the prompt's wording. A failing step raises StepError with the step name, what was tried and a screenshot,
so the first run is a calibration run (dry_run=false, one 10 s job)."""
from __future__ import annotations

import json
import re
import logging
import os
import time
import urllib.request
from pathlib import Path

log = logging.getLogger("videoexpress")
HERE = Path(__file__).resolve().parent
START_URL = os.environ.get("VIDEOEXPRESS_URL", "https://app.videoexpress.ai/")
OUT = Path(os.environ.get("VIDEOEXPRESS_OUT", "output_videoexpress"))


class StepError(RuntimeError):
    pass


class Blocked(RuntimeError):
    """Needs the owner: login, 2FA, CAPTCHA, an upgrade or purchase prompt."""


class Runner:
    def __init__(self, page, selectors: dict):
        self.page, self.sel, self.n = page, selectors, 0
        (OUT / "shots").mkdir(parents=True, exist_ok=True)

    def shot(self, name: str) -> str:
        self.n += 1
        p = OUT / "shots" / f"{self.n:02d}_{name}.png"
        try:
            self.page.screenshot(path=str(p), full_page=False)
        except Exception:  # noqa: BLE001
            pass
        return str(p)

    def dump(self, why: str):
        """Log what the page shows (URL, title, inputs, buttons, links, frames, a text excerpt) so a failed locator can be fixed from the job log. Never prints input values."""
        try:
            info = self.page.evaluate("""() => {
              const t = (e) => (e.innerText || e.value || '').trim().slice(0, 40);
              const attrs = (e) => ({tag: e.tagName.toLowerCase(), type: e.type || '', name: e.name || '', id: e.id || '', ph: e.placeholder || '', ac: e.autocomplete || '', cls: (e.className || '').toString().slice(0, 40)});
              return {url: location.href, title: document.title,
                inputs: [...document.querySelectorAll('input,textarea,select')].slice(0, 30).map(attrs),
                buttons: [...document.querySelectorAll('button,[role=button]')].slice(0, 40).map(e => t(e)),
                links: [...document.querySelectorAll('a')].slice(0, 40).map(e => t(e) + ' -> ' + (e.getAttribute('href') || '').slice(0, 60)),
                frames: [...document.querySelectorAll('iframe')].map(e => (e.src || '').slice(0, 80)),
                visible: [...document.querySelectorAll('body *')].filter(e => e.children.length === 0 && (e.innerText || '').trim() && e.offsetParent !== null && e.getBoundingClientRect().width > 0).slice(0, 150).map(e => e.tagName.toLowerCase() + '.' + (e.className || '').toString().slice(0, 25) + ':' + t(e)),
                text: document.body ? document.body.innerText.replace(/\s+/g, ' ').slice(0, 1500) : ''};
            }""")
            log.error("PAGE DUMP (%s): %s", why, json.dumps(info, ensure_ascii=False)[:12000])
        except Exception as e:  # noqa: BLE001
            log.error("PAGE DUMP failed: %s", e)

    def present(self, key: str, timeout: int = 1500) -> bool:
        for loc in self.sel.get(key, []):
            try:
                self.page.locator(loc).first.wait_for(state="visible", timeout=timeout)
                return True
            except Exception:  # noqa: BLE001
                continue
        return False

    def find(self, key: str, timeout: int = 8000):
        tried = []
        for loc in self.sel.get(key, []):
            tried.append(loc)
            try:
                el = self.page.locator(loc).first
                el.wait_for(state="visible", timeout=timeout)
                return el
            except Exception:  # noqa: BLE001
                continue
        self.dump(key)
        raise StepError(f"step {key!r}: no visible element for {tried}; screenshot {self.shot('fail_' + key)}")

    def click(self, key: str, **kw):
        el = self.find(key, **kw)
        try:                                                    # this site reacts to real mouse events (a plain element click did nothing): hover, then click the centre
            el.scroll_into_view_if_needed(timeout=2000)
            b = el.bounding_box()
            if not b:
                raise RuntimeError("no box")
            self.page.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
            self.page.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
        except Exception:  # noqa: BLE001
            el.click()
        self.page.wait_for_timeout(2500)
        self.dismiss_popups()
        self.guard()
        self.shot(key)

    def guard(self):
        """Stop the run (never work around) when the account needs the owner."""
        if self.present("captcha", 300):
            raise Blocked(f"CAPTCHA shown: complete it in a signed-in browser, refresh the stored session. {self.shot('captcha')}")
        if self.present("login_page", 300):
            raise Blocked(f"login or 2FA page shown: the stored session expired, export a fresh one. {self.shot('login')}")
        if self.present("upgrade_prompt", 300):
            raise Blocked(f"an upgrade or purchase prompt is showing; this workflow never buys anything. {self.shot('upgrade')}")

    def set_toggle(self, key: str, want_on: bool):
        el = self.find(key)
        try:
            box = el.locator("xpath=ancestor-or-self::*[self::label or self::div][.//input[@type='checkbox']][1]//input[@type='checkbox']").first
            if box.count():
                if box.is_checked() != want_on:
                    box.click(force=True)
                return
        except Exception:  # noqa: BLE001
            pass
        log.warning("toggle %s: could not read its state, left unchanged (check the screenshot)", key)

    def download(self, url_or_path: str, dest: Path) -> Path:
        if os.path.exists(url_or_path):
            return Path(url_or_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(url_or_path, dest)          # a public image URL given in the job
        return dest

    # ---- the production flow
    def login(self):
        """Sign in with the account's e-mail and password from the environment (repository secrets USERVE and PASSVE). They are typed into the page and never logged or screenshotted
        unmasked; 2FA or a CAPTCHA after the click stops the run (Blocked) because only the owner can complete them."""
        user, pwd = os.environ.get("USERVE", ""), os.environ.get("PASSVE", "")
        if not user or not pwd:
            raise Blocked("the login page is showing and the secrets USERVE and PASSVE are not both set")
        self.find("login_user").fill(user)
        self.find("login_password").fill(pwd)
        try:
            self.page.screenshot(path=str(OUT / "shots" / "login_filled.png"), mask=[self.page.locator("input")])
        except Exception:  # noqa: BLE001
            pass
        self.find("login_submit").click()
        deadline = time.time() + 40
        while time.time() < deadline:
            if self.present("captcha", 300):
                raise Blocked(f"CAPTCHA after sign-in: only the owner can complete it. {self.shot('captcha')}")
            if self.present("home_ready", 500):
                self.dismiss_popups()
                return
            if self.present("two_factor", 300):
                self.dump("two_factor_detected")
                raise Blocked(f"a 2FA code is requested: this account needs the stored-session route instead (VIDEOEXPRESS_STORAGE_STATE). {self.shot('twofactor')}")
            time.sleep(1)
        self.dump("login_failed")
        raise Blocked(f"sign-in did not reach the home page (wrong e-mail or password?). {self.shot('login_failed')}")

    def probe(self, why: str):
        """Log what a click changed: open pages/tabs and modal-like containers with their visibility and text."""
        try:
            pages = [p.url for p in self.page.context.pages]
            info = self.page.evaluate("""() => [...document.querySelectorAll('.modal,[role=dialog],.offcanvas,[class*=modal],[class*=dialog],[class*=panel],[class*=popup],[class*=drawer]')].slice(0, 40).map(e => {
              const cs = getComputedStyle(e), r = e.getBoundingClientRect();
              return {id: e.id, cls: (e.className || '').toString().slice(0, 60), display: cs.display, vis: cs.visibility, w: Math.round(r.width), h: Math.round(r.height), txt: (e.innerText || '').replace(/\s+/g, ' ').slice(0, 120)};
            })""")
            log.error("PROBE (%s): pages=%s containers=%s", why, pages, json.dumps(info, ensure_ascii=False)[:8000])
        except Exception as e:  # noqa: BLE001
            log.error("PROBE failed: %s", e)

    def dismiss_popups(self):
        """Close the notification / promo popup the home page shows ('Not today' declines it; 'Turn on' is never clicked)."""
        for text in ("Not today",):
            try:
                b = self.page.locator(f"button:has-text('{text}'):visible").first
                if b.count():
                    b.click(timeout=1500)
            except Exception:  # noqa: BLE001
                pass

    def open_creator(self, ratio: str, job: dict | None = None, workdir: Path | None = None):
        self.page.goto(START_URL, wait_until="domcontentloaded")
        if self.present("login_page", 4000):
            self.login()
        self.dismiss_popups()
        self.guard()
        if not self.present("home_ready", 15000):
            raise Blocked(f"the VideoExpress home page did not load as signed in. {self.shot('home')}")
        if job and job.get("use_references"):
            self.import_media(job, workdir or OUT / "refs")
        try:
            html = self.page.evaluate("""() => { const s = [...document.querySelectorAll('span')].find(e => e.innerText.trim() === 'Create with AI'); if (!s) return 'no span'; let n = s; for (let i = 0; i < 3 && n.parentElement; i++) n = n.parentElement; return n.outerHTML.slice(0, 1200); }""")
            log.error("CREATE_WITH_AI HTML: %s", html)
            box = self.page.locator("span:text-is('Create with AI')").first.bounding_box()
            log.error("CREATE_WITH_AI box: %s", box)
        except Exception as e:  # noqa: BLE001
            log.error("html probe failed: %s", e)
        self.click("create_with_ai")
        try:                                                    # a real mouse click at the item's centre, in case the page listens on a parent
            b = self.page.locator("span:text-is('Create with AI')").first.bounding_box()
            if b:
                self.page.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
        except Exception:  # noqa: BLE001
            pass
        self.page.wait_for_timeout(3000)
        self.dump("after_create_with_ai")
        self.probe("after_create_with_ai")
        try:
            info = self.page.evaluate("""() => { const h = [...document.querySelectorAll('h3')].find(e => e.innerText.trim() === 'Create Video From Prompt'); if (!h) return 'no h3'; const out = []; let n = h; for (let i = 0; i < 4 && n; i++, n = n.parentElement) { const r = n.getBoundingClientRect(); out.push({tag: n.tagName, cls: (n.className || '').toString().slice(0, 80), id: n.id, onclick: n.getAttribute('onclick'), data: [...n.attributes].filter(a => a.name.startsWith('data-')).map(a => a.name + '=' + a.value.slice(0, 40)), box: [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]}); } return out; }""")
            log.error("CARD CHAIN: %s", json.dumps(info)[:3000])
        except Exception as e:  # noqa: BLE001
            log.error("card probe failed: %s", e)
        # the card that lists Image to Video + Consistent Character (owner: use the image-to-video option); only a click on its lower body opens it, not the title strip
        card = self.page.locator("xpath=//h3[normalize-space()='Create Video From Prompt']/ancestor::div[contains(@class,'panel') or contains(@class,'card') or contains(@class,'col')][1]").first
        card.wait_for(state="visible", timeout=8000)
        for attempt in range(3):                                 # the 2FA-reminder popup can swallow a click: dismiss it and click again until the form's prompt box shows
            try:
                self.page.locator("button[class*='two-factor-reminder__dis']").first.click(timeout=2500)
            except Exception:  # noqa: BLE001
                pass
            b = card.bounding_box()
            self.page.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] * 0.7)
            self.page.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] * 0.7)
            try:
                self.page.locator("#opt_prompt").wait_for(state="visible", timeout=4000)
                break
            except Exception:  # noqa: BLE001
                log.error("prompt form not open after click %d", attempt + 1)
        self.dump("after_create_video_from_prompt")
        self.probe("after_create_video_from_prompt")
        self.set_ratio(ratio)
        self.modal_dump("form_open")
        try:                                                    # reveal the reference-photo area (image-to-video route) and log it
            self.click("reference_photo_button")
            self.modal_dump("after_reference_photo")
        except Exception as e:  # noqa: BLE001
            log.error("reference photo probe failed: %s", e)

    def modal_dump(self, why: str):
        """Log the open dialog completely (text, selects with options, buttons, inputs) so the form can be filled by name."""
        try:
            info = self.page.evaluate("""() => {
              const m = (() => { let n = document.querySelector('#opt_prompt'); for (let k = 0; n && k < 8 && !n.querySelector('button, [role=button]'); k++) n = n.parentElement; for (let k = 0; n && k < 3 && n.parentElement && n.parentElement !== document.body; k++) n = n.parentElement; return n || document.body; })();
              return {text: m.innerText.replace(/\\s+/g, ' ').slice(0, 2500),
                selects: [...m.querySelectorAll('select')].map(e => ({name: e.name, opts: [...e.options].map(o => o.value + ':' + o.text.trim().slice(0, 30))})),
                buttons: [...m.querySelectorAll('button,[role=button],label,.btn')].map(e => (e.innerText || '').trim().slice(0, 40) + '|' + (e.className || '').toString().slice(0, 40)),
                files: [...m.querySelectorAll('input[type=file]')].map(e => ({name: e.name, id: e.id, accept: e.accept})),
                inputs: [...m.querySelectorAll('input,textarea')].map(e => e.type + ':' + e.name + ':' + (e.value || '').slice(0, 20))};
            }""")
            log.error("MODAL (%s): %s", why, json.dumps(info, ensure_ascii=False)[:9000])
        except Exception as e:  # noqa: BLE001
            log.error("MODAL dump failed: %s", e)

    def set_ratio(self, ratio: str):
        self.click("ratio_916" if ratio == "9:16" else "ratio_169")      # re-checked before every submission: the dialog can reset to 9:16

    def import_media(self, job: dict, workdir: Path):
        """Put the character reference images into the account's media library (Import Media panel); the reference-photo picker only lists library files."""
        paths = [self.download(c["image"], workdir / f"{c['name']}.png") for c in job["characters"]]
        self.click("import_media_nav")
        self.page.wait_for_timeout(2500)
        self.dump("import_media_panel")
        try:
            html = self.page.evaluate("""() => { const s = [...document.querySelectorAll('span')].find(e => e.innerText.trim() === 'Import media'); if (!s) return 'no span'; let n = s; for (let i = 0; i < 3 && n.parentElement; i++) n = n.parentElement; return n.outerHTML.replace(/\\s+/g, ' ').slice(0, 3500); }""")
            log.error("IMPORT HTML: %s", html)
        except Exception as e:  # noqa: BLE001
            log.error("import html probe failed: %s", e)
        with self.page.expect_file_chooser(timeout=15000) as fc:
            self.click("import_media_item")
        fc.value.set_files([str(p) for p in paths])
        self.page.wait_for_timeout(12000)
        self.shot("imported")
        self.dump("after_import")
        self.page.keyboard.press("Escape")

    def upload_reference(self, key: str, path: Path):
        """The reference-photo button opens the site's media-library picker; the file goes in through its upload control."""
        self.click(key)
        self.page.wait_for_timeout(3000)
        self.click("picker_images_folder")
        self.page.wait_for_timeout(2500)
        try:
            thumbs = self.page.evaluate("""() => [...document.querySelectorAll('img')].filter(e => e.offsetParent !== null).slice(0, 40).map(e => (e.alt || '') + '|' + (e.title || '') + '|' + (e.src || '').split('/').pop().slice(0, 60) + '|' + (e.parentElement.className || '').toString().slice(0, 40))""")
            log.error("PICKER thumbs: %s", json.dumps(thumbs))
        except Exception as e:  # noqa: BLE001
            log.error("thumb probe failed: %s", e)
        self.dump("reference_picker")
        raise StepError(f"picker calibration stop (nothing chosen yet). {self.shot('picker')}")

    def configure(self, job: dict, workdir: Path):
        if job.get("use_references"):                            # reference photos need the media library (calibration pending); default route describes the characters in the prompts
            a, b = job["characters"]
            self.set_toggle("consistent_character_toggle", True)
            self.page.wait_for_timeout(1500)
            for key, c in (("reference_photo_1_button", a), ("reference_photo_2_button", b)):
                self.upload_reference(key, self.download(c["image"], workdir / f"{c['name']}.png"))
        try:
            self.page.locator("select.select-type").first.select_option("3d")      # image style: 3D (storybook)
        except Exception as e:  # noqa: BLE001
            log.error("image type select failed: %s", e)
        for key, want in (("enhance_image_prompt_toggle", False), ("creative_mode_toggle", False), ("advanced_mode_toggle", False), ("public_gallery_toggle", False)):
            self.set_toggle(key, want)
        self.shot("configured")

    def set_length(self, seconds: int):
        self.set_toggle("manual_length_toggle", True)
        self.page.evaluate("""(v) => { const r = document.querySelector('#opt_video_duration'); r.value = v; r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})); }""", seconds)

    def wait_done(self, label: str, minutes: int = 25):
        """Poll for the finished state; an unknown status is checked again, never resubmitted."""
        end = time.time() + minutes * 60
        while time.time() < end:
            self.guard()
            if self.present("my_ai_videos", 500) or self.present("download_button", 500):
                return
            time.sleep(15)
        raise StepError(f"{label}: not finished after {minutes} min. {self.shot('timeout_' + label)}")

    def wait_image(self, label: str, minutes: int = 6):
        """Wait until a generated image appears in the form's slide strip; logs the strip state every minute."""
        end = time.time() + minutes * 60
        n = 0
        while time.time() < end:
            self.guard()
            try:
                st = self.page.evaluate("""() => { const sl = [...document.querySelectorAll('.swiper-slide')]; return {slides: sl.length, imgs: sl.filter(e => e.querySelector('img,canvas,video')).length, del_hidden: !!document.querySelector('.button-delete-slide.hidden'), srcs: sl.map(e => ((e.querySelector('img') || {}).src || '').slice(-60)).slice(0, 4)}; }""")
            except Exception:  # noqa: BLE001
                st = {}
            if n % 6 == 0:
                log.error("IMAGE WAIT %ds: %s", n * 10, json.dumps(st))
            if st.get("imgs"):
                return
            n += 1
            time.sleep(10)
        self.modal_dump("image_timeout")
        raise StepError(f"{label}: no image after {minutes} min. {self.shot('timeout_' + label)}")

    def clip_from_library(self, i: int) -> str:
        """The finished clip is saved in the library's My AI Videos folder: open it and read the item's URL (the library calls show up as NET lines)."""
        try:
            self.click("form_close")
        except Exception:  # noqa: BLE001
            pass
        self.click("media_library_nav")
        self.page.wait_for_timeout(3000)
        self.dump("library_panel")
        self.click("library_my_ai_videos")
        self.page.wait_for_timeout(4000)
        self.shot("library_videos")
        cats = self.page.evaluate("""async () => (await (await fetch('/library/get_categories/4', {credentials: 'same-origin'})).json())""")
        cat = next((c for c in cats.get("data", []) if "video" in str(c.get("title", "")).lower() and "ai" in str(c.get("title", "")).lower()), None)
        log.error("LIBRARY categories: %s", json.dumps([(c.get("id"), c.get("name"), c.get("title")) for c in cats.get("data", [])]))
        if not cat:
            raise StepError("the My AI Videos category was not found in the library")
        res = self.page.evaluate("""async (id) => (await (await fetch('/api/library/get_media/4?categoryId=' + id + '&page=1&start=0&limit=5&query=&orderBy=id&orderDir=desc&filter=', {credentials: 'same-origin'})).json())""", cat["id"])
        item = (res.get("results") or [None])[0]
        if not item:
            raise StepError("My AI Videos is empty")
        slim = {k: (str(v)[:120] if not isinstance(v, (dict, list)) else "<%s>" % type(v).__name__) for k, v in item.items() if k != "mediaInfo"}
        log.error("LIBRARY item: %s", json.dumps(slim))
        base = "https://app.videoexpress.ai"
        fid, fname, ext = item.get("id"), item.get("fileName"), item.get("extension", "mp4")
        cands = [f"/api/library/download/{fid}", f"/library/download/{fid}", f"/api/library/get_file/{fid}", f"/library/get_file/{fid}", f"/library/media/{fid}", f"/media/{fname}.{ext}", f"/uploads/{fname}.{ext}", f"/files/{fname}.{ext}", f"/library/file/{fname}.{ext}", f"/api/library/media/{fid}/download"]
        for c in cands:
            try:
                resp = self.page.context.request.get(base + c, max_redirects=3)
                log.error("CAND %s -> %s %s %s", c, resp.status, resp.headers.get("content-type", ""), resp.headers.get("content-length", ""))
                if resp.status == 200 and ("video" in resp.headers.get("content-type", "") or int(resp.headers.get("content-length", "0") or 0) > 100000):
                    dest = OUT / "library_clip.mp4"
                    dest.write_bytes(resp.body())
                    return str(dest)
            except Exception as e:  # noqa: BLE001
                log.error("CAND %s failed: %s", c, str(e)[:100])
        raise StepError(f"library calibration stop: no download URL pattern matched yet; see LIBRARY item and CAND lines. {self.shot('library_stop')}")

    def wait_video(self, i: int, start: int, minutes: int = 12) -> str:
        """The socket announces a finished clip with a bare 'image2video' frame; the clip itself is then a <video> in the form. Returns its URL."""
        end = time.time() + minutes * 60
        n = 0
        seen = False
        while time.time() < end:
            self.guard()
            if not seen and any(fr.strip() == "image2video" or ".mp4" in fr for fr in WS_FRAMES[start:]):
                seen = True
                log.error("VIDEO announced by the socket after about %d s", n * 10)
                self.page.wait_for_timeout(4000)
            if seen:
                return self.clip_from_library(i)
            elif n % 6 == 0:
                log.error("VIDEO WAIT %ds: %d new frames", n * 10, len(WS_FRAMES) - start)
            n += 1
            time.sleep(10)
            if seen and n > 30:
                break
        raise StepError(f"video{i}: no clip URL found in the page after the socket announced it ({'announced' if seen else 'never announced'}). {self.shot('timeout_video' + str(i))}")

    def make_scene(self, i: int, scene: dict, ratio: str):
        self.set_ratio(ratio)
        self.find("image_prompt_box").fill(scene["image_prompt"])
        self.click("create_image_button")                         # image-to-video route: first the still image, then the video animates it
        self.wait_image(f"image{i}")
        self.shot(f"image{i}_ready")
        self.find("video_prompt_box").fill(scene["video_prompt"])
        if i == 1:
            try:
                self.set_length(int(scene.get("seconds", 10)))
            except Exception as e:  # noqa: BLE001
                log.error("manual video length not set (calibration pending): %s", str(e)[:200])
                self.modal_dump("length_missing")
        self.click("create_video_button")
        self.shot(f"video{i}_submitted")
        setattr(self, f"clip_start_{i}", len(WS_FRAMES))
        self.page.wait_for_timeout(8000)
        self.modal_dump(f"after_create_video_{i}")
        self.dump(f"after_create_video_{i}")

    def collect_clips(self, job: dict) -> Path:
        """Wait for each scene's clip, download it from its result URL and return the first file (a one-scene job is a finished video)."""
        out = []
        start = 0
        for i in range(1, len(job["scenes"]) + 1):
            url = self.wait_video(i, getattr(self, "clip_start_" + str(i), 0) or 0, 15)
            log.error("CLIP %d: %s", i, re.sub(r"[?].*", "", url))
            if url.startswith(("/", "output")) or not url.startswith("http"):
                out.append(Path(url))                          # already saved by clip_from_library
                continue
            dest = OUT / f"clip{i}.mp4"
            urllib.request.urlretrieve(url, str(dest))
            out.append(dest)
        if not out or out[0].stat().st_size < 10000:
            raise StepError("the clip file is missing or empty")
        return out[0]

    def assemble_and_export(self, job: dict) -> Path:
        self.click("my_ai_videos")
        for i in range(len(job["scenes"])):
            cards = self.page.locator(f"text={job['title']} — S{i + 1}")
            if cards.count() == 0:
                raise StepError(f"scene {i + 1} clip not found by title in My AI Videos. {self.shot('missing_clip')}")
            cards.first.click(button="right")
            self.click("add_to_timeline")
        self.click("auto_align")
        self.click("save_project")
        self.click("export_video")
        self.click("export_mp4")
        self.click("export_confirm")
        self.wait_done("export", 30)
        with self.page.expect_download(timeout=120000) as dl:
            self.click("download_button")
        dest = OUT / f"{job['title'].replace(' ', '_')}_{job['length']}s.mp4"
        dl.value.save_as(str(dest))
        if not dest.exists() or dest.stat().st_size < 10000:
            raise StepError("the exported file is missing or empty")
        return dest


WS_FRAMES: list = []          # text frames the site's notification socket delivered (image previews, video progress and results)
SENSITIVE = re.compile(r"pass|token|auth|secret|cookie|csrf|session|key|otp|card", re.I)
STATIC = re.compile(r"\.(png|jpe?g|gif|svg|webp|ico|css|woff2?|ttf|map|mp4|webm|mp3|js)(\?|$)|google|facebook|doubleclick|analytics|hotjar|sentry|clarity|onesignal|gtag", re.I)


def _redact(obj, depth=0):
    """Shape of a JSON body for the job log: keys kept, long or sensitive values cut. Never prints credentials."""
    if depth > 4:
        return "..."
    if isinstance(obj, dict):
        return {k: ("<redacted>" if SENSITIVE.search(str(k)) else _redact(v, depth + 1)) for k, v in list(obj.items())[:40]}
    if isinstance(obj, list):
        return [_redact(v, depth + 1) for v in obj[:3]] + (["...%d more" % (len(obj) - 3)] if len(obj) > 3 else [])
    if isinstance(obj, str):
        return obj[:80]
    return obj


def attach_network_log(page, store: list):
    """Record the site's own API calls (fetch/XHR, no static files) so the flow can later be replayed as direct API requests instead of clicking."""
    def on_response(resp):
        try:
            req = resp.request
            if req.resource_type not in ("fetch", "xhr", "document") or STATIC.search(req.url) or len(store) > 400:
                return
            entry = {"m": req.method, "url": re.sub(r"([?&][^=&]+)=[^&]{20,}", r"\1=<long>", req.url)[:200], "status": resp.status}
            body = req.post_data
            if body:
                try:
                    entry["req"] = _redact(json.loads(body))
                except Exception:  # noqa: BLE001
                    entry["req_form_keys"] = [p.split("=")[0] for p in body.split("&")][:30] if "=" in body and len(body) < 4000 else f"<{len(body)} bytes>"
            ct = resp.headers.get("content-type", "")
            entry["ct"] = ct[:40]
            if "json" in ct:
                try:
                    entry["resp"] = _redact(resp.json())
                except Exception:  # noqa: BLE001
                    pass
            store.append(entry)
            log.error("NET %s", json.dumps(entry, ensure_ascii=False)[:1500])
        except Exception:  # noqa: BLE001
            pass
    page.on("response", on_response)

    def on_ws(ws):
        log.error("WS open %s", re.sub(r"[?].*", "", ws.url)[:150])
        def frame(direction):
            def h(payload):
                try:
                    txt = payload if isinstance(payload, str) else "<%d bytes>" % len(payload)
                    if direction == "<-" and isinstance(payload, str):
                        WS_FRAMES.append(payload)
                    log.error("WS %s %s", direction, re.sub(r"(?i)(token|pass|auth|csrf|cookie)[\"':= ]+[^\"',& ]+", r"\1=<redacted>", txt)[:400])
                except Exception:  # noqa: BLE001
                    pass
            return h
        ws.on("framereceived", frame("<-"))
        ws.on("framesent", frame("->"))
    page.on("websocket", on_ws)


def run(job: dict, storage_state: str = "", headless: bool = True) -> Path:
    from playwright.sync_api import sync_playwright          # imported here so validation works without Playwright
    sel = json.loads((HERE / "selectors.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        kw = {"storage_state": storage_state} if storage_state and os.path.exists(storage_state) else {}
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True, **kw)
        page = ctx.new_page()
        net: list = []
        attach_network_log(page, net)
        r = Runner(page, sel)
        try:
            r.open_creator(job["ratio"], job, OUT / "refs")
            if storage_state:                    # keep the signed-in session so the next run does not log in again (the site rate-limits sign-ins)
                try:
                    ctx.storage_state(path=storage_state)
                except Exception:  # noqa: BLE001
                    pass
            r.configure(job, OUT / "refs")
            for i, sc in enumerate(job["scenes"], 1):
                r.make_scene(i, sc, job["ratio"])
            if not job.get("assemble"):                          # direct route: take each finished clip from the socket's result URL
                return r.collect_clips(job)
            r.wait_done("videos", 20)
            return r.assemble_and_export(job)
        finally:
            r.shot("final")
            try:
                (OUT / "network.json").write_text(json.dumps(net, ensure_ascii=False, indent=1))
            except Exception:  # noqa: BLE001
                pass
            if storage_state:
                try:
                    ctx.storage_state(path=storage_state)
                except Exception:  # noqa: BLE001
                    pass
            ctx.close()
            browser.close()
