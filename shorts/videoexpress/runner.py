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

from .plan import full_video_prompt, outro_scene, CLOSING_LINE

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
        opened = False
        for rnd in range(1, 4):                                  # the form sometimes does not open on the first job after a fresh sign-in: reload the page and try again (up to 3 rounds)
            if rnd > 1:
                log.error("prompt form still closed: reloading the page (round %d)", rnd)
                self.page.goto(START_URL, wait_until="domcontentloaded")
                self.present("home_ready", 15000)
                self.page.wait_for_timeout(3000)
            self.dismiss_popups()
            self.click("create_with_ai")
            try:                                                # a real mouse click at the item's centre, in case the page listens on a parent
                bb = self.page.locator("span:text-is('Create with AI')").first.bounding_box()
                if bb:
                    self.page.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2)
            except Exception:  # noqa: BLE001
                pass
            self.page.wait_for_timeout(3000)
            # the card that lists Image to Video + Consistent Character (owner: use the image-to-video option); only a click on its lower body opens it, not the title strip
            card = self.page.locator("xpath=//h3[normalize-space()='Create Video From Prompt']/ancestor::div[contains(@class,'panel') or contains(@class,'card') or contains(@class,'col')][1]").first
            try:
                card.wait_for(state="visible", timeout=8000)
            except Exception:  # noqa: BLE001
                log.error("the Create with AI cards did not show (round %d)", rnd)
                continue
            for attempt, frac in enumerate((0.7, 0.55, 0.85), 1):   # the 2FA-reminder popup can swallow a click: dismiss it and click again until the form's prompt box shows
                try:
                    self.page.locator("button[class*='two-factor-reminder__dis']").first.click(timeout=2500)
                except Exception:  # noqa: BLE001
                    pass
                b = card.bounding_box()
                self.page.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] * frac)
                self.page.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] * frac)
                try:
                    self.page.locator("#opt_prompt").wait_for(state="visible", timeout=5000)
                    opened = True
                    break
                except Exception:  # noqa: BLE001
                    log.error("prompt form not open after click %d (round %d)", attempt, rnd)
            if opened:
                break
        if not opened:
            self.dump("form_never_opened")
            raise StepError(f"the Create Video From Prompt form did not open after 3 rounds. {self.shot('form_not_open')}")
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
        self.job = job
        self.image_type = job.get("image_type")
        if self.image_type:                                      # set separately by the job: Creative mode greys the image type out, so it goes OFF first (owner, 8 Dec 2026)
            self.set_named("image_creative_mode", False)
            try:
                self.page.locator("select.select-type").first.select_option(self.image_type)
            except Exception as e:  # noqa: BLE001
                log.error("image type select failed: %s", e)
        # otherwise Creative mode stays ON and the (greyed out) image type is NOT touched
        self.apply_form_state()
        self.shot("configured")

    # The form exactly as the owner showed it (8 Dec 2026 screenshot, plus the owner's later request to use both enhance options): every box is set by its field name and verified.
    CHECKBOXES = (                                   # the owner's screenshot of 8 Dec 2026 (evening), exactly
        ("use_consistent_character", False),         # identity stays consistent through repeated tags in every prompt instead
        ("image_creative_mode", True),               # Use Creative mode (OFF only when the job sets image_type separately)
        ("auto_enhance_prompt", True),               # Automatically enhance my image prompt
        ("talking_video", False),                    # Lipsync HD Video
        ("narration_video", False),                  # the site's Narration Video needs the account\'s own audio and a voice API key; the narrator is the repository\'s own voice mixed in afterwards (owner 8 Dec 2026: the site narration was slow, odd and short of the clip)
        ("shared", True),                            # Share this in the public gallery
        ("advanced_mode", True),
        ("enhance_video_prompt", True),              # Automatically enhance my video prompt
        ("manual_video_length", True),               # ON: every clip is set to the length of its narration (3-10 s) so the voice fills the clip
    )

    def checkbox_states(self) -> dict:
        return self.page.evaluate("() => Object.fromEntries([...document.querySelectorAll('input[type=checkbox]')].filter(e => e.name).map(e => [e.name, e.checked]))")

    def set_named(self, name: str, want: bool) -> bool:
        box = self.page.locator(f"input[type=checkbox][name='{name}']").first
        try:
            box.set_checked(want, force=True, timeout=4000)
        except Exception:  # noqa: BLE001
            try:                                                 # custom checkbox: click its label
                if box.is_checked() != want:
                    self.page.locator(f"label:has(input[name='{name}'])").first.click(timeout=3000)
            except Exception:  # noqa: BLE001
                pass
        try:
            return box.is_checked() == want
        except Exception:  # noqa: BLE001
            return False

    def apply_form_state(self, narration: bool = False):
        creative = not getattr(self, "image_type", None)
        for name, want in self.CHECKBOXES:                       # advanced mode first matters: it reveals the video options
            if name == "advanced_mode":
                self.set_named(name, want)
        drama = (getattr(self, "job", None) or {}).get("kind") == "drama"
        for name, want in self.CHECKBOXES:
            if name == "image_creative_mode":
                want = creative
            if drama and name in ("shared", "auto_enhance_prompt", "enhance_video_prompt"):
                want = False                             # the Mini Drama playbook: the gallery box off, both enhance options off (the character lines are never rewritten)
            if name != "advanced_mode":
                self.set_named(name, want)
        log.error("FORM CHECKBOXES: %s", json.dumps(self.checkbox_states()))

    def set_length(self, seconds: int):
        """Drag the manual-length slider to `seconds` (3-10)."""
        self.page.evaluate("""(v) => { const r = document.querySelector('#opt_video_duration'); if (!r) return; r.value = Math.min(v, r.max || v); r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})); }""", seconds)
        log.error("LENGTH slider now %s", self.page.evaluate("() => (document.querySelector('#opt_video_duration') || {}).value"))

    def wait_done(self, label: str, minutes: int = 25):
        """Poll for the finished state; an unknown status is checked again, never resubmitted."""
        end = time.time() + minutes * 60
        while time.time() < end:
            self.guard()
            if self.present("my_ai_videos", 500) or self.present("download_button", 500):
                return
            time.sleep(15)
        raise StepError(f"{label}: not finished after {minutes} min. {self.shot('timeout_' + label)}")

    def slide_count(self) -> int:
        try:
            return int(self.page.evaluate("() => [...document.querySelectorAll('.swiper-slide')].filter(e => e.querySelector('img,canvas,video')).length"))
        except Exception:  # noqa: BLE001
            return 0

    def wait_image(self, label: str, before: int = 0, minutes: int = 6):
        """Wait until a NEW generated image appears in the form's slide strip (more slides than `before`)."""
        end = time.time() + minutes * 60
        n = 0
        while time.time() < end:
            self.guard()
            cnt = self.slide_count()
            if n % 6 == 0:
                log.error("IMAGE WAIT %ds: %d slides (before %d)", n * 10, cnt, before)
            if cnt > before:
                return
            n += 1
            time.sleep(10)
        self.modal_dump("image_timeout")
        raise StepError(f"{label}: no new image after {minutes} min. {self.shot('timeout_' + label)}")

    def library_clips(self, count: int) -> list[Path]:
        """Download the `count` newest clips of the library's My AI Videos folder (oldest first = scene order) from /library/download/<id>."""
        if count <= 0:                                           # every clip kept from earlier runs: nothing new to take
            return []
        try:
            self.click("form_close")
        except Exception:  # noqa: BLE001
            pass
        cats = self.page.evaluate("""async () => (await (await fetch('/library/get_categories/4', {credentials: 'same-origin'})).json())""")
        cat = next((c for c in cats.get("data", []) if c.get("name") == "my_ai_videos"), None)
        if not cat:
            raise StepError("the My AI Videos category was not found in the library")
        res = self.page.evaluate("""async (a) => (await (await fetch('/api/library/get_media/4?categoryId=' + a[0] + '&page=1&start=0&limit=' + a[1] + '&query=&orderBy=id&orderDir=desc&filter=', {credentials: 'same-origin'})).json())""", [cat["id"], count])
        items = (res.get("results") or [])[:count][::-1]
        log.error("LIBRARY clips: %s", json.dumps([(it.get("id"), it.get("status"), it.get("duration"), it.get("frameSize")) for it in items]))
        out = []
        for k, it in enumerate(items, 1):
            resp = self.page.context.request.get(f"https://app.videoexpress.ai/library/download/{it['id']}", max_redirects=3)
            if resp.status != 200:
                raise StepError(f"download of clip {it['id']} failed: HTTP {resp.status}")
            dest = OUT / f"clip{k}.mp4"
            dest.write_bytes(resp.body())
            log.error("CLIP %d: id %s, %d bytes", k, it["id"], dest.stat().st_size)
            out.append(dest)
        return out

    def download_ids(self, ids: list, prefix: str = "kept") -> list[Path]:
        """Download library clips by id (clips kept from an earlier run)."""
        out = []
        for k, cid in enumerate(ids, 1):
            resp = self.page.context.request.get(f"https://app.videoexpress.ai/library/download/{cid}", max_redirects=3)
            if resp.status != 200:
                raise StepError(f"download of kept clip {cid} failed: HTTP {resp.status}")
            dest = OUT / f"{prefix}{k}.mp4"
            dest.write_bytes(resp.body())
            log.error("KEPT CLIP %s: %d bytes", cid, dest.stat().st_size)
            out.append(dest)
        return out

    def library_done(self, count: int) -> int:
        """How many of the `count` newest clips in My AI Videos are finished (the library is the truth when a socket frame is lost)."""
        try:
            cats = self.page.evaluate("""async () => (await (await fetch('/library/get_categories/4', {credentials: 'same-origin'})).json())""")
            cat = next((c for c in cats.get("data", []) if c.get("name") == "my_ai_videos"), None)
            if not cat:
                return 0
            res = self.page.evaluate("""async (a) => (await (await fetch('/api/library/get_media/4?categoryId=' + a[0] + '&page=1&start=0&limit=' + a[1] + '&query=&orderBy=id&orderDir=desc&filter=', {credentials: 'same-origin'})).json())""", [cat["id"], count])
            items = (res.get("results") or [])[:count]
            log.error("LIBRARY poll: %s", json.dumps([(it.get("id"), it.get("status"), it.get("isPending"), it.get("duration")) for it in items]))
            return sum(1 for it in items if not it.get("isPending") and it.get("duration"))
        except Exception as e:  # noqa: BLE001
            log.error("library poll failed: %s", e)
            return 0

    def wait_clips(self, count: int, minutes: int = 45):
        """Each finished clip is announced on the notification socket by a bare 'image2video' frame; wait for `count` of them."""
        end = time.time() + minutes * 60
        n = 0
        while time.time() < end:
            self.guard()
            done = sum(1 for fr in WS_FRAMES if fr.strip() == "image2video")
            if n % 6 == 0:
                log.error("CLIP WAIT %ds: %d of %d announced", n * 10, done, count)
            if done >= count:
                self.page.wait_for_timeout(5000)
                return
            if n % 6 == 5 and self.library_done(count) >= count:       # every minute: the library knows even when a socket frame was lost
                log.error("CLIP WAIT: the library shows all %d clips finished", count)
                return
            n += 1
            time.sleep(10)
        raise StepError(f"only {sum(1 for fr in WS_FRAMES if fr.strip() == 'image2video')} of {count} clips finished after {minutes} min. {self.shot('timeout_clips')}")

    POST_JS = """async (a) => { const r = await fetch(a[0], {method: 'POST', credentials: 'same-origin', headers: {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8', 'X-Requested-With': 'XMLHttpRequest'}, body: new URLSearchParams(a[1])}); const t = await r.text(); try { return {status: r.status, json: JSON.parse(t)}; } catch (e) { return {status: r.status, text: t.slice(0, 300)}; } }"""
    WS_JS = """async (a) => new Promise(res => { const ws = new WebSocket('wss://ws.talkingphotos.ai/'); const fr = []; const t = setTimeout(() => { ws.close(); res({ok: false, frames: fr}); }, a[1]); ws.onopen = () => ws.send(JSON.stringify({recipient_uuid: a[0], message: 'connected'})); ws.onmessage = e => { const d = String(e.data); fr.push(d.slice(0, 160)); if (a[2] === 'image' && d.includes('.jpg')) { clearTimeout(t); ws.close(); res({ok: true, frames: fr}); } }; if (a[2] === 'video') { window.__vx = window.__vx || []; window.__vx.push(ws); clearTimeout(t); res({ok: true, frames: fr}); } })"""

    def csrf_token(self) -> str:
        tok = self.page.evaluate("""() => { const i = document.querySelector('input[name="_csrf_token"],input[name="csrf_token"],input[name="_csrf"]'); if (i && i.value) return i.value; const m = document.querySelector('meta[name*="csrf" i]'); if (m && m.content) return m.content; return (window.csrf_token || window._csrf_token || window.csrfToken || ''); }""")
        return tok or CSRF.get("t", "")

    def post(self, path: str, fields: dict) -> dict:
        res = self.page.evaluate(self.POST_JS, [f"https://app.videoexpress.ai{path}", fields])
        log.error("DIRECT %s -> %s", path, json.dumps({k: (v if k != "json" else {kk: (str(vv)[:60]) for kk, vv in (v or {}).items()}) for k, v in res.items()}, ensure_ascii=False)[:400])
        if res.get("status") != 200 or not (res.get("json") or {}).get("success"):
            raise StepError(f"direct call {path} refused: {json.dumps(res, ensure_ascii=False)[:300]}")
        return res["json"]

    def direct_scene(self, i: int, scene: dict, ratio: str):
        """The same three calls the form makes, sent straight to the site: enhance the image prompt, generate the image, make the video from it (all settings as in the form)."""
        from .plan import full_video_prompt
        tok = self.csrf_token()
        if not tok:
            raise StepError("no CSRF token on the page yet")
        itype = getattr(self, "image_type", None)
        base = {"_csrf_token": tok}
        drama = (getattr(self, "job", None) or {}).get("kind") == "drama"
        try:
            if drama:
                raise StepError("drama: the image prompt is used exactly as written (enhance off)")
            enh = self.post("/ai/api/extend_prompt/image", {**base, "prompt": scene["image_prompt"], "imageType": itype or "human"}).get("prompt") or scene["image_prompt"]
        except StepError as e:
            log.error("DIRECT enhance failed (%s): the original image prompt is used", e)
            enh = scene["image_prompt"]
        img = self.post("/ai/api/generate_image", {**base, "prompt": enh, "enhancePrompt": "0", "type": itype or "creative", "uuid": "", "mediaId": "0", "seed": "", "aspect": ratio, "generatorName": "create_from_prompt"})["uuid"]
        got = self.page.evaluate(self.WS_JS, [img, 240000, "image"])
        if not got.get("ok"):
            raise StepError(f"direct: the image {img} did not arrive: {got.get('frames')}")
        log.error("DIRECT image %d ready", i)
        self.page.wait_for_timeout(1500)
        vid = {**base, "type": itype or "human", "imagePrompt": enh, "prompt": full_video_prompt(scene, getattr(self, "voice", "own")), "uuid": img, "mediaId": "0", "audioMediaId": "0",
               "isShared": "0" if drama else "1", "aspect": ratio, "videoLength": str(int(scene.get("seconds") or 10)), "enhanceHumanFace": "0", "isTalkingVideoFromText": "0", "isNarrationVideo": "0",
               "enhanceVideoPrompt": "0" if drama else "1", "videoOnly": "0", "speed": "", "generatorName": "create_from_prompt", "faceImageMediaId": "0", "faceSwap": "0", "mode": ""}
        for wait_try in range(12):                                 # the site allows only a few videos in flight: wait and ask again (nothing was created by the refusal)
            try:
                v = self.post("/ai/api/image2video", vid)
                break
            except StepError as e:
                if "wait until your existing videos" not in str(e) or wait_try == 11:
                    raise
                log.error("DIRECT video %d: the site is busy with earlier videos, waiting 30 s (try %d)", i, wait_try + 1)
                self.page.wait_for_timeout(30000)
        self.page.evaluate(self.WS_JS, [v["uuid"], 5000, "video"])   # keep a socket open for this clip: its 'image2video' frame arrives in WS_FRAMES
        log.error("DIRECT video %d submitted (length %s s)", i, vid["videoLength"])

    def make_scene(self, i: int, scene: dict, ratio: str):
        from .plan import full_video_prompt
        if os.environ.get("VX_DIRECT", "1") != "0":
            try:
                return self.direct_scene(i, scene, ratio)
            except Exception as e:  # noqa: BLE001
                log.error("DIRECT route failed for scene %d (%s): using the form", i, e)
        self.set_ratio(ratio)
        self.find("image_prompt_box").fill(scene["image_prompt"])
        before = self.slide_count()
        for attempt in range(1, 5):                               # the site sometimes ignores a click: click again until a generate_image request is answered
            n_req = len(IMG_REQS)
            self.click("create_image_button")                     # image-to-video route: first the still image, then the video animates it
            self.page.wait_for_timeout(20000)
            if len(IMG_REQS) > n_req or self.slide_count() > before:
                break
            log.error("create image not accepted on try %d (scene %d)", attempt, i)
            try:
                log.error("CREATE IMAGE BUTTON: %s", self.page.evaluate("""() => [...document.querySelectorAll('button')].filter(b => /Create Image/.test(b.innerText)).map(b => [b.disabled, b.className.slice(0, 60), b.offsetParent !== null])"""))
                log.error("TOASTS: %s", json.dumps(self.page.evaluate("""() => [...document.querySelectorAll('[class*=toast],[class*=alert],[class*=swal],[role=alert],[class*=noty]')].filter(e => e.offsetParent !== null && (e.innerText || '').trim()).slice(0, 6).map(e => e.innerText.replace(/\\s+/g, ' ').slice(0, 200))""")))
            except Exception as e:  # noqa: BLE001
                log.error("diag failed: %s", e)
            if attempt == 2:                                     # still ignored: open a fresh form (the site's form can stay locked after a video request)
                log.error("create image: reopening the prompt form for scene %d", i)
                self.open_creator(ratio)
                self.configure(getattr(self, "job", {}) or {}, OUT / "refs")
                self.set_ratio(ratio)
                before = self.slide_count()
            self.find("image_prompt_box").fill(scene["image_prompt"])
        self.wait_image(f"image{i}", before)
        self.shot(f"image{i}_ready")
        self.find("video_prompt_box").fill(full_video_prompt(scene, getattr(self, "voice", "own")))
        self.set_named("narration_video", False)                  # own voice: see CHECKBOXES
        self.set_named("talking_video", False)
        self.set_named("manual_video_length", True)
        self.set_length(int(scene.get("seconds") or 10))          # the clip is as long as its narration (3-10 s)
        self.set_named("enhance_video_prompt", True)               # owner: use the enhance options; set right before the click and verified in the log
        self.set_named("auto_enhance_prompt", True)
        st = self.checkbox_states()
        log.error("ENHANCE STATE before Create Video (scene %d): image=%s video=%s narration=%s lipsync=%s", i, st.get("auto_enhance_prompt"), st.get("enhance_video_prompt"), st.get("narration_video"), st.get("talking_video"))
        self.page.wait_for_timeout(12000)                         # the new picture needs a moment before the site accepts a video request for it
        for attempt in range(1, 5):                               # the site silently ignores an early click: click again after a pause until the request is accepted
            LAST_I2V.clear()
            self.click("create_video_button")
            self.page.wait_for_timeout(10000)
            if LAST_I2V.get("success"):
                log.error("ENHANCE VIDEO PROMPT for scene %d accepted with the box %s", i, "ON" if self.checkbox_states().get("enhance_video_prompt") else "OFF")
                break
            log.error("image2video not accepted on try %d (%s)", attempt, json.dumps(LAST_I2V))
            try:
                toasts = self.page.evaluate("""() => [...document.querySelectorAll('[class*=toast],[class*=alert],[class*=notif],[class*=swal],[class*=noty],[role=alert],[class*=snack],[class*=error],[class*=warning]')].filter(e => e.offsetParent !== null && (e.innerText || '').trim()).slice(0, 8).map(e => (e.className || '').toString().slice(0, 30) + ': ' + (e.innerText || '').replace(/\\s+/g, ' ').slice(0, 200))""")
                log.error("TOASTS: %s", json.dumps(toasts))
            except Exception:  # noqa: BLE001
                pass
            log.error("FORM CHECKBOXES at try %d: %s", attempt, json.dumps(self.checkbox_states()))
            self.set_named("talking_video", False)
            self.set_named("narration_video", False)
            if attempt == 3:                                     # still ignored: last resort, enhance video prompt off for this clip, logged
                log.error("ENHANCE VIDEO PROMPT: switching it off for scene %d because the site does not accept Create Video with it on", i)
                self.set_named("enhance_video_prompt", False)
            self.page.wait_for_timeout(8000 * attempt)
        else:
            self.modal_dump(f"video{i}_not_submitted")
            self.dump(f"video{i}_not_submitted")
            try:
                txt = self.page.evaluate("() => document.body.innerText.replace(/\\s+/g, ' ')")
                kw = [m for m in re.findall(r"[^.!?]{0,80}(?:limit|credit|quota|queue|wait|too many|upgrade|plan|wallet|balance|pending|try again|error|failed)[^.!?]{0,80}", txt, re.I)][:12]
                log.error("SITE MESSAGES: %s", json.dumps(kw))
                pend = self.page.evaluate("""async () => { try { const c = await (await fetch('/library/get_categories/4', {credentials: 'same-origin'})).json(); const v = c.data.find(x => x.name === 'my_ai_videos'); const r = await (await fetch('/api/library/get_media/4?categoryId=' + v.id + '&page=1&start=0&limit=8&query=&orderBy=id&orderDir=desc&filter=', {credentials: 'same-origin'})).json(); return (r.results || []).map(x => [x.id, x.status, x.isPending, x.datetime]); } catch (e) { return String(e); } }""")
                log.error("LIBRARY newest: %s", json.dumps(pend))
            except Exception as e:  # noqa: BLE001
                log.error("diag failed: %s", e)
            raise StepError(f"scene {i}: the site did not accept the video request after 4 tries ({json.dumps(LAST_I2V)}). {self.shot('video_refused')}")
        self.set_named("enhance_video_prompt", True)             # owner: the enhance options stay on; the next scene tries again
        self.shot(f"video{i}_submitted")
        self.modal_dump(f"after_create_video_{i}")

    def collect_clips(self, job: dict) -> Path:
        """Wait for every scene's clip, download them from the library, join them (ffmpeg) into one video and return it."""
        n = len(job["scenes"])
        keep = {int(k): v for k, v in (job.get("keep_clips") or {}).items()}
        self.wait_clips(n - len(keep))
        new = iter(self.library_clips(n - len(keep)))                 # the newly made clips, oldest first = scene order
        kept = dict(zip(sorted(keep), self.download_ids([keep[k] for k in sorted(keep)], "kept")))
        clips = [kept[i] if i in kept else next(new) for i in range(1, n + 1)]
        if len(clips) < n or any(c.stat().st_size < 10000 for c in clips):
            raise StepError("a clip file is missing or empty")
        if job.get("clips_only"):                                # hand the clips over as they are (scene order): <title>_clip01_final.mp4 ... so the workflow keeps them for the outside editor
            named = []
            for k, c in enumerate(clips, 1):
                dest = OUT / f"{job['title'].replace(' ', '_')}_clip{k:02d}_final.mp4"
                dest.write_bytes(c.read_bytes())
                named.append(dest)
            log.error("CLIPS ONLY: %d clips saved, no joining, no narration", len(named))
            try:                                                 # topic memory for the research (a clips-only video is assembled and posted in Videosly, so nothing else records it)
                import datetime as _dt
                from .publish import _remember
                _remember(job, job.get("channel") or "storybook", {"route": "videosly clips-only"}, _dt.date.today().isoformat())
            except Exception as e:  # noqa: BLE001
                log.error("history record failed: %s", e)
            return named[-1]
        if job.get("kind") == "drama" and not job.get("ambient"):      # an ambient Short keeps every clip whole
            clips = self.trim_drama(job, clips)
        final = OUT / f"{job['title'].replace(' ', '_')}_final.mp4"
        raw = OUT / "joined_nomusic.mp4"
        if n == 1:
            raw.write_bytes(clips[0].read_bytes())
            return self.finish_audio(raw, final, job, clips)
        lst = OUT / "clips.txt"
        lst.write_text("".join(f"file '{c.name}'\n" for c in clips))
        import subprocess
        p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "160k", str(raw)], capture_output=True, text=True)
        if p.returncode != 0 or not raw.exists():
            raise StepError("joining the clips failed: " + p.stderr[-300:])
        return self.finish_audio(raw, final, job, clips)

    def trim_drama(self, job: dict, clips: list[Path]) -> list[Path]:
        """The playbook's default dead-air trim (it cannot judge motion from here): a silent 4 s clip loses its first 0.5 s and last 1.0 s (keeps 2.5 s), a 5 s clip with a line loses 0.3 s and 0.6 s
        (keeps 4.1 s); the closing clip is kept whole. Audio and picture are cut together and re-encoded so the joins stay clean."""
        import subprocess
        out = []
        for k, c in enumerate(clips):
            sc = job["scenes"][k] if k < len(job["scenes"]) else None
            if not sc or not sc.get("seconds") or sc.get("narration") == CLOSING_LINE:      # the closing clip is kept whole
                out.append(c)
                continue
            head, tail = (0.3, 0.6) if sc.get("line") else (0.5, 1.0)
            o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(c)], capture_output=True, text=True).stdout.strip()
            keep = max(1.5, float(o or 0) - head - tail)
            dest = c.with_name(c.stem + "_trim.mp4")
            p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{head}", "-i", str(c), "-t", f"{keep:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "160k", str(dest)], capture_output=True, text=True)
            if p.returncode != 0 or not dest.exists():
                raise StepError(f"trimming clip {k + 1} failed: " + p.stderr[-200:])
            log.error("TRIM clip %d: %.1f s -> %.1f s", k + 1, float(o or 0), keep)
            out.append(dest)
        return out

    def finish_audio(self, raw: Path, final: Path, job: dict, clips: list[Path]) -> Path:
        """The sound of the finished video: the clips' own ambient sound (quiet), the narration (the repository's own Chatterbox voice, one line per clip, starting just after the clip starts)
        and an original background track (shorts/music.py) ducked under the voice. `"music": false` turns the music off, a mood name picks the style."""
        import subprocess
        def dur(p: Path) -> float:
            o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip()
            return float(o or 0)
        total = dur(raw)
        starts, t = [], 0.0
        for c in clips:
            starts.append(t)
            t += dur(c)
        inputs = ["-i", str(raw)]
        parts = []
        narr = getattr(self, "narr", [])
        narr_in = [(k, e) for k, e in enumerate(narr) if e is not None]      # a drama has a narrator line only on the closing clip
        if narr_in:
            for j, (k, (wav, d)) in enumerate(narr_in):
                inputs += ["-i", str(wav)]
                delay = int((starts[k] + 0.35) * 1000) if k < len(starts) else int(total * 1000)
                parts.append(f"[{j + 1}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={delay}|{delay}[n{j}]")
            parts.append("".join(f"[n{j}]" for j in range(len(narr_in))) + f"amix=inputs={len(narr_in)}:duration=longest:normalize=0,apad[nv]")
        narr = narr_in
        mood = job.get("music")
        want_music = mood is not False
        if want_music:
            mood = mood if isinstance(mood, str) and mood else ("inspiring" if job.get("kind") == "explainer" else "calm")
            from .. import music
            ambient = bool(job.get("ambient"))                          # an ambient Short: soft evolving pads (no beat), quiet under the sounds
            wav = (music.synthesize_ambient if ambient else music.synthesize)(mood, total + 1, OUT / "music.wav")
            inputs += ["-i", str(wav)]
            mi = len(narr) + 1
            parts.append(f"[{mi}:a]aresample=44100,aformat=channel_layouts=stereo,volume={job.get('music_volume', 0.5 if ambient else 0.20)},afade=t=in:d=1.5,afade=t=out:st={max(total - 1.5, 0):.2f}:d=1.5[mu]")
        ambient = bool(job.get("ambient"))
        native = job.get("native_volume", 0.35) if ambient else (1.0 if job.get("kind") == "drama" else 0.30)     # a drama keeps the site's own sound at full level; an ambient Short turns it down under the rain and music
        rain_in = None
        if ambient and job.get("rain", True):                           # the site's rain is not natural: a rain bed made in code goes under it (shorts/rain.py)
            from .. import rain as rain_mod
            inputs += ["-i", str(rain_mod.synthesize_rain(total + 1, OUT / "rain.wav", thunder=bool(job.get("thunder"))))]
            rain_in = len(narr) + 1 + (1 if want_music else 0)
            parts.append(f"[{rain_in}:a]aresample=44100,aformat=channel_layouts=stereo,volume={job.get('rain_volume', 1.0)}[rn]")
        parts.append(f"[0:a]aresample=44100,aformat=channel_layouts=stereo,volume={native}[amb]")
        mix = ["[amb]"]
        if rain_in is not None:
            mix.append("[rn]")
        if narr:
            parts.append("[nv]asplit=2[vo][sc]" if want_music else "[nv]anull[vo]")
            mix.append("[vo]")
        if want_music:
            if narr:
                parts.append("[mu][sc]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=400[duck]")
                mix.append("[duck]")
            else:
                mix.append("[mu]")
        parts.append("".join(mix) + f"amix=inputs={len(mix)}:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false[a]")      # the limiter keeps the peaks under about -1.5 dB after loudnorm
        p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(parts), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", "-movflags", "+faststart", str(final)], capture_output=True, text=True)
        if p.returncode != 0 or not final.exists():
            raise StepError("mixing the narration and music failed: " + p.stderr[-400:])
        log.error("AUDIO: %d narration lines, music %s, %.1f s", len(narr), mood if want_music else "off", total)
        return self.burn_text(final, job, starts, [dur(c) for c in clips])

    def burn_text(self, video: Path, job: dict, starts: list[float], durs: list[float]) -> Path:
        """Subtitles (the narration, a few words at a time, timed inside each clip) and the scene labels (quantities, heat, time) burned into the picture with ffmpeg/libass,
        in a large high-contrast font placed for a phone screen. The AI pictures cannot spell, so everything written on the video comes from here."""
        import subprocess
        scenes = job.get("scenes", [])
        narr = getattr(self, "narr", [])
        pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", str(video)], capture_output=True, text=True).stdout.strip()
        try:
            W, H = (int(v) for v in pr.split("x"))
        except Exception:  # noqa: BLE001
            W, H = 1080, 1920
        land = W > H
        scl = H / 1920 if not land else H / 1080                # font scale: the sizes below are designed for 1080x1920 (portrait) and 1920x1080 (landscape)
        def t(x: float) -> str:
            h, m, sec = int(x // 3600), int(x % 3600 // 60), x % 60
            return f"{h}:{m:02d}:{sec:05.2f}"
        ev = []
        for k, sc in enumerate(scenes):
            if k >= len(starts):
                break
            a, b = starts[k], starts[k] + durs[k]
            if sc.get("label"):
                lab = wrap_label(sc["label"])
                ev.append(f"Dialogue: 1,{t(a + 0.2)},{t(b - 0.2)},Label,,0,0,0,,{lab}")
            if sc.get("chapter"):
                ev.append(f"Dialogue: 2,{t(a + 0.3)},{t(min(b - 0.2, a + 4.3))},Chapter,,0,0,0,,{sc['chapter']}")
            if sc.get("source"):
                ev.append(f"Dialogue: 1,{t(a + 0.2)},{t(b - 0.2)},Source,,0,0,0,,{sc['source']}")
            if sc.get("line"):                                   # a drama: the spoken line as a subtitle
                ev.append(f"Dialogue: 0,{t(a + 0.1)},{t(b - 0.05)},Sub,,0,0,0,,{sc['line']}")
            words = (sc.get("narration") or "").split()
            if words and k < len(narr) and narr[k] is not None:
                nd = narr[k][1]
                chunks = [words[i:i + 4] for i in range(0, len(words), 4)]
                total_chars = sum(len(" ".join(c)) for c in chunks) or 1
                cur = a + 0.35
                for c in chunks:
                    d = nd * len(" ".join(c)) / total_chars
                    ev.append(f"Dialogue: 0,{t(cur)},{t(cur + d)},Sub,,0,0,0,,{' '.join(c)}")
                    cur += d
        if not ev:
            return video
        ass = OUT / "text.ass"
        sub_sz, lab_sz, ch_sz, src_sz = (int(v * scl) for v in ((54, 54, 40, 30) if land else (64, 54, 46, 34)))
        sub_mv, lab_mv, ch_mv, src_mv = (int(v * H) for v in ((0.09, 0.14, 0.04, 0.025) if land else (0.156, 0.12, 0.177, 0.13)))     # margins as fractions of the height: subtitles above the source line, label under the chapter row
        ass.write_text(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\n\n[V4+ Styles]\n"
                       "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
                       f"Style: Sub,DejaVu Sans,{sub_sz},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,60,60,{sub_mv},1\n"
                       f"Style: Label,DejaVu Sans,{lab_sz},&H0000D7FF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,6,2,8,60,60,{lab_mv},1\n"
                       f"Style: Chapter,DejaVu Sans,{ch_sz},&H00FFFFFF,&H000000FF,&H00000000,&H90000000,-1,0,0,0,100,100,4,0,1,4,2,7,60,60,{ch_mv},1\n"
                       f"Style: Source,DejaVu Sans,{src_sz},&H00DDDDDD,&H000000FF,&H00000000,&H90000000,0,1,0,0,100,100,0,0,1,3,1,1,60,60,{src_mv},1\n\n"
                       "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + "\n".join(ev) + "\n", encoding="utf-8")
        out = video.with_name(video.stem + "_text.mp4")
        p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf", f"ass={ass}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "copy", "-movflags", "+faststart", str(out)], capture_output=True, text=True)
        if p.returncode != 0 or not out.exists():
            raise StepError("burning the subtitles failed: " + p.stderr[-300:])
        out.replace(video)
        log.error("TEXT: %d subtitle/label events burned in", len(ev))
        return video

    def prepare_narration(self, job: dict, scenes: list[dict]) -> None:
        """Speak every scene's narration with the repository's own voice (shorts/tts.py, Chatterbox 'calm', CLAUDE.md rule 9; strict, no other voice) BEFORE the browser work, so each
        clip can be made exactly as long as its line (3-10 s). A line longer than 9.4 s is sped up by at most 18 %, else the job is refused (shorten the narration)."""
        import subprocess
        from .. import tts
        d = OUT / "narration"
        d.mkdir(parents=True, exist_ok=True)
        self.narr = []
        for k, sc in enumerate(scenes, 1):
            wav = d / f"scene{k}.wav"
            secs = tts.synthesize(sc["narration"], wav, "en")
            if secs > 9.4:
                tempo = secs / 9.4
                if tempo > 1.18:
                    raise StepError(f"scene {k}: the narration takes {secs:.1f} s, too long for a 10 s clip; shorten it")
                fast = d / f"scene{k}_fit.wav"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-af", f"atempo={tempo:.3f}", str(fast)], check=True)
                wav, secs = fast, tts.wav_duration(fast)
            sc["seconds"] = max(3, min(10, int(secs + 0.9 + 0.999)))
            self.narr.append((wav, secs))
            log.error("NARRATION %d: %.1f s -> clip length %d s", k, secs, sc["seconds"])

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


CSRF: dict = {}              # the page's CSRF token (value never logged)
IMG_REQS: list = []          # one entry per answered /ai/api/generate_image call
LAST_I2V: dict = {}           # the latest answer of /ai/api/image2video (success flag and message)
WS_FRAMES: list = []          # text frames the site's notification socket delivered (image previews, video progress and results)
def wrap_label(label: str, width: int = 26) -> str:
    """Break an on-screen label into short lines (ASS \\N) at its ' · ' separators so a quantity is never split across lines and every line fits a phone screen."""
    import textwrap
    out = []
    for line in label.split("\n"):
        cur = ""
        for tok in line.split(" · "):
            cand = tok if not cur else f"{cur} · {tok}"
            if cur and len(cand) > width:
                out.append(cur)
                cur = tok
            else:
                cur = cand
        out += textwrap.wrap(cur, width) or [cur]
    return "\\N".join(out)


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
            if resp.status >= 400:                                # any failing request (images included): path only, plus the start of the answer
                try:
                    body = resp.text()[:200].replace("\n", " ")
                except Exception:  # noqa: BLE001
                    body = ""
                log.error("HTTP %s %s %s -> %s", resp.status, resp.request.method, re.sub(r"[?].*", "", resp.url)[:200], body)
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
                    if "/ai/api/" in req.url and "_csrf_token=" in body:   # the page's own token, kept for the direct route
                        from urllib.parse import parse_qsl as _pq
                        CSRF["t"] = dict(_pq(body, keep_blank_values=True)).get("_csrf_token", CSRF.get("t", ""))
                    if "/ai/api/" in req.url and "=" in body:           # calibration for the direct route: the form values of the generation calls (the CSRF token cut, long text shortened)
                        from urllib.parse import parse_qsl
                        entry["req_form"] = {k: ("<csrf>" if "csrf" in k else v[:300]) for k, v in parse_qsl(body, keep_blank_values=True)}
            ct = resp.headers.get("content-type", "")
            entry["ct"] = ct[:40]
            if "json" in ct:
                try:
                    body_json = resp.json()
                    if req.url.endswith("/ai/api/generate_image"):
                        IMG_REQS.append(1)
                    if req.url.endswith("/ai/api/image2video") and isinstance(body_json, dict):
                        LAST_I2V.clear()
                        LAST_I2V.update({k: body_json.get(k) for k in ("success", "message", "error")})
                    entry["resp"] = _redact(body_json)
                except Exception:  # noqa: BLE001
                    pass
            store.append(entry)
            log.error("NET %s", json.dumps(entry, ensure_ascii=False)[:4500])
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

    def on_dialog(d):
        log.error("DIALOG (%s): %s", d.type, d.message[:400])
        try:
            d.accept()
        except Exception:  # noqa: BLE001
            pass
    page.on("dialog", on_dialog)
    page.on("console", lambda m: log.error("CONSOLE %s: %s", m.type, m.text[:300]) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: log.error("PAGEERROR: %s", str(e)[:300]))


def probe(job: dict, storage_state: str, headless: bool = True) -> None:
    """Read-only look at the signed-in site: every short label in the menus and what the Media Library, Audio and Music entries show. Creates nothing."""
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    sel = json.loads((HERE / "selectors.json").read_text(encoding="utf-8"))
    LABELS = """() => [...new Set([...document.querySelectorAll('a,button,li,span,div,label,h1,h2,h3,h4')].filter(e => e.offsetParent !== null && e.children.length < 3).map(e => (e.innerText || '').replace(/\\s+/g, ' ').trim()).filter(t => t && t.length <= 40))].slice(0, 400)"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        kw = {"storage_state": storage_state} if storage_state and os.path.exists(storage_state) else {}
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, **kw)
        page = ctx.new_page()
        r = Runner(page, sel)
        try:
            page.goto(START_URL, wait_until="domcontentloaded")
            if r.present("login_page", 4000):
                r.login()
            r.dismiss_popups()
            page.wait_for_timeout(4000)
            log.error("PROBE home labels: %s", json.dumps(page.evaluate(LABELS), ensure_ascii=False))
            for label in job.get("probe_clicks", ["Media Library", "Music", "Audio", "Sound", "Library", "Editor", "Create with Editor", "Audio Library", "Music Library"]):
                try:
                    loc = page.locator(f"text=/^{label}$/i").first
                    if loc.count() == 0 or not loc.is_visible():
                        log.error("PROBE %s: not visible on this screen", label)
                        continue
                    loc.click(timeout=4000)
                    page.wait_for_timeout(3500)
                    log.error("PROBE after clicking %s: url=%s labels=%s", label, page.url, json.dumps(page.evaluate(LABELS), ensure_ascii=False)[:2500])
                    r.shot("probe_" + re.sub(r"\W+", "_", label))
                except Exception as e:  # noqa: BLE001
                    log.error("PROBE %s failed: %s", label, str(e)[:150])
        finally:
            ctx.close()
            browser.close()


def t2v_probe(job: dict, storage_state: str, headless: bool = True) -> Path:
    """TEXT-TO-VIDEO through the site's Text To Video card (owner, 29 Dec 2026): no image step. `prompt` (one clip, saved as <title>_sample.mp4) or `prompts` (a list of
    {"name", "prompt", "seconds"}: several clips in one sign-in, saved as <name>_final.mp4 so the keep step can put them on videoexpress-out). Several requests may be in flight; when the
    site says to wait the request is repeated. Logs the requests (NET lines), toasts and library state. Raises Blocked at the end (nothing is exported or published)."""
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    sel = json.loads((HERE / "selectors.json").read_text(encoding="utf-8"))
    ratio = job.get("ratio", "16:9")
    items = job.get("prompts") or [{"name": job["title"].replace(" ", "_") + "_sample", "prompt": job["prompt"], "seconds": job.get("seconds", 10), "sample": True}]
    LIB = """async (n) => { const c = await (await fetch('/library/get_categories/4', {credentials: 'same-origin'})).json(); const v = c.data.find(x => x.name === 'my_ai_videos'); if (!v) return []; const r = await (await fetch('/api/library/get_media/4?categoryId=' + v.id + '&page=1&start=0&limit=' + n + '&query=&orderBy=id&orderDir=desc&filter=', {credentials: 'same-origin'})).json(); return (r.results || []).map(i => [i.id, i.isPending, i.duration, i.status]); }"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        kw = {"storage_state": storage_state} if storage_state and os.path.exists(storage_state) else {}
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True, **kw)
        page = ctx.new_page()
        net: list = []
        attach_network_log(page, net)
        r = Runner(page, sel)

        def open_dialog():
            page.goto(START_URL, wait_until="domcontentloaded")
            if r.present("login_page", 4000):
                r.login()
            r.dismiss_popups()
            r.guard()
            if not r.present("home_ready", 15000):
                raise Blocked(f"the VideoExpress home page did not load as signed in. {r.shot('home')}")
            r.click("create_with_ai")
            page.wait_for_timeout(3000)
            head = page.locator("xpath=//*[normalize-space(text())='Text to Video']").first          # the dialog's own heading (the card says 'Text To Video')
            card = page.locator("xpath=//*[normalize-space(text())='Text To Video']/ancestor::div[contains(@class,'panel') or contains(@class,'card') or contains(@class,'col') or contains(@class,'item')][1]").first
            card.wait_for(state="visible", timeout=25000)
            for frac in (0.7, 0.55, 0.85, 0.4):
                for sel_close in ("button[class*='two-factor-reminder__dis']", "xpath=//*[contains(normalize-space(.),'Latest News and Updates')]//button[normalize-space()='Close']", "button:has-text('Not today')"):
                    try:
                        page.locator(sel_close).first.click(timeout=2000)
                        page.wait_for_timeout(1200)
                    except Exception:  # noqa: BLE001
                        pass
                bb = card.bounding_box()
                page.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] * frac)
                try:
                    head.wait_for(state="visible", timeout=5000)
                    return
                except Exception:  # noqa: BLE001
                    log.error("T2V form not open after click at %.2f", frac)
            r.dump("t2v_form_never_opened")
            raise StepError("the Text To Video form did not open. " + r.shot("t2v_not_open"))

        def fill_and_click(prompt: str, seconds: int) -> None:
            try:
                page.get_by_text("Advanced", exact=True).first.click(timeout=3000)     # the dialog opens on the Simple tab (two actors): the Advanced tab has the single prompt box
            except Exception as e:  # noqa: BLE001
                log.error("T2V Advanced tab click failed: %s", str(e)[:120])
            try:
                if ratio == "16:9":
                    page.get_by_text("Landscape 16:9", exact=False).last.click(timeout=3000)
            except Exception:  # noqa: BLE001
                pass
            ta = page.locator("textarea[placeholder*='Jack and Jill']").first
            ta.wait_for(state="visible", timeout=8000)
            root = ta.locator("xpath=ancestor::*[.//button[contains(normalize-space(.),'Create Video')]][1]")
            ta.fill(prompt)
            BOXES_JS = """() => { const m = [...document.querySelectorAll('input[type=checkbox]')].filter(e => e.offsetParent !== null || (e.closest('label') && e.closest('label').offsetParent !== null)); return m.map((e, i) => ({i, on: e.checked, text: ((e.closest('label') || e.parentElement || {}).innerText || '').trim().slice(0, 50)})); }"""
            SET_JS = """([i, want]) => { const m = [...document.querySelectorAll('input[type=checkbox]')].filter(e => e.offsetParent !== null || (e.closest('label') && e.closest('label').offsetParent !== null)); const e = m[i]; if (e.checked !== want) { (e.closest('label') || e).click(); } }"""
            boxes: list = []
            try:                                                                   # a real mouse click on the words: the options below only appear after the page's own click handler ran
                page.get_by_text("Advanced Mode", exact=True).last.click(timeout=4000)
                page.wait_for_timeout(1500)
            except Exception as e:  # noqa: BLE001
                log.error("T2V Advanced Mode click failed: %s", str(e)[:120])
            for word, want in (("public gallery", False), ("Advanced Mode", True), ("enhance my video prompt", bool(job.get("enhance", False))), ("Manual Video Length", True)):   # Advanced Mode first: it reveals the video options
                boxes = page.evaluate(BOXES_JS)
                for bx in boxes:
                    if word.lower() in (bx["text"] or "").lower():
                        page.evaluate(SET_JS, [bx["i"], want])
                page.wait_for_timeout(700)
            boxes = page.evaluate(BOXES_JS)
            page.wait_for_timeout(600)
            page.evaluate("""(v) => { const r = [...document.querySelectorAll('input[type=range]')].filter(e => e.offsetParent !== null).pop(); if (r) { r.disabled = false; r.value = Math.min(v, r.max || v); r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})); } }""", int(seconds or 10))
            log.error("T2V form: slider %s, boxes %s", page.evaluate("() => { const r = [...document.querySelectorAll('input[type=range]')].filter(e => e.offsetParent !== null).pop(); return r ? [r.value, r.disabled] : null; }"),
                      json.dumps([(b['text'][:20], b['on']) for b in boxes], ensure_ascii=False))
            r.shot("t2v_form_filled")
            try:
                log.error("T2V DIALOG HTML: %s", root.inner_html()[:3500])
            except Exception:  # noqa: BLE001
                pass
            root.locator("button:has-text('Create Video')").first.click(timeout=5000)

        def home():
            page.goto(START_URL, wait_until="domcontentloaded")
            if r.present("login_page", 4000):
                r.login()
            r.dismiss_popups()
            r.guard()
            if not r.present("home_ready", 25000):
                raise Blocked(f"the VideoExpress home page did not load as signed in. {r.shot('home')}")

        try:
            ids: list[int] = []
            CSRF.pop("t", None)                                                     # the page's token is only known after one of its own /ai/api calls: the first clip goes through the dialog, the rest are sent directly (captured call, 29 Dec 2026)
            for k, it in enumerate(items, 1):
                top = None
                for attempt in range(1, 13):
                    if job.get("direct", True) and CSRF.get("t"):
                        if top is None:
                            top = max([b[0] for b in page.evaluate(LIB, 8)] + ([max(ids)] if ids else []) + [0])
                        try:
                            r.post("/ai/api/generate_text2video_dialog", {"_csrf_token": CSRF["t"], "prompt": it["prompt"], "aspect": ratio, "isShared": "0", "generatorName": "video_from_text",
                                                                           "mode": "advanced", "videoLength": str(int(it.get("seconds") or 10)), "enhanceVideoPrompt": "1" if job.get("enhance", False) else "0"})
                        except StepError as e:
                            log.error("T2V direct call %d refused (try %d): %s", k, attempt, str(e)[:200])
                            if "csrf" in str(e).lower():
                                CSRF.pop("t", None)                                 # the token is stale: this clip goes through the dialog again, which brings a fresh one
                                continue
                            page.wait_for_timeout(30000)                            # the site is busy with earlier videos (or a hiccup): wait and ask again
                            continue
                        new = []
                        for _ in range(6):
                            page.wait_for_timeout(2500)
                            new = [i for i in page.evaluate(LIB, 8) if i[0] > top]
                            if new:
                                break
                        toasts = []
                    else:
                        for reopen in range(1, 5):                                  # the home page sometimes loads slowly: open the dialog again (up to 4 times)
                            try:
                                open_dialog()
                                break
                            except (StepError, Blocked):
                                raise
                            except Exception as e:  # noqa: BLE001
                                log.error("T2V open dialog failed (try %d): %s", reopen, str(e)[:160])
                                page.wait_for_timeout(8000)
                        else:
                            raise StepError("the Text To Video dialog did not open after 4 tries. " + r.shot("t2v_open_failed"))
                        if top is None:
                            top = max([b[0] for b in page.evaluate(LIB, 8)] + ([max(ids)] if ids else []) + [0])
                        fill_and_click(it["prompt"], it.get("seconds", 10))
                        page.wait_for_timeout(9000)
                        new = [i for i in page.evaluate(LIB, 8) if i[0] > top]
                        toasts = []
                    log.error("T2V submit %d/%d try %d: new ids %s", k, len(items), attempt, json.dumps([n[0] for n in new]))
                    if new:
                        ids.append(min(n[0] for n in new))
                        it["id"] = ids[-1]
                        break
                    page.wait_for_timeout(20000)
                else:
                    raise StepError(f"T2V clip {k}: the site did not accept the request after 12 tries. " + r.shot("t2v_refused"))
            end = time.time() + int(job.get("wait_minutes", 14 + 3 * len(items))) * 60
            saved = 0
            while time.time() < end and saved < len(items):
                lib = {i[0]: i for i in page.evaluate(LIB, max(8, len(items) + 4))}
                for it in items:
                    if it.get("done") or it.get("id") not in lib:
                        continue
                    row = lib[it["id"]]
                    if not row[1] and row[2]:
                        resp = page.context.request.get(f"https://app.videoexpress.ai/library/download/{it['id']}", max_redirects=3)
                        dest = OUT / (it["name"] + ("" if it.get("sample") else "_final") + ".mp4")
                        dest.write_bytes(resp.body())
                        it["done"] = True
                        saved += 1
                        log.error("T2V SAVED %s: library id %s, %.1f s, %d bytes", dest.name, it["id"], row[2] / 1000, dest.stat().st_size)
                log.error("T2V waiting: %d of %d saved", saved, len(items))
                if saved < len(items):
                    time.sleep(20)
            if saved < len(items):
                raise StepError(f"T2V: only {saved} of {len(items)} clips finished in time. " + r.shot("t2v_timeout"))
            raise Blocked(f"text-to-video: {saved} clip(s) saved ({'artifact videoexpress-output only' if items[0].get('sample') else 'named *_final.mp4'}); nothing is exported or published")
        finally:
            r.shot("final")
            try:
                (OUT / "network.json").write_text(json.dumps(net, ensure_ascii=False, indent=1))
            except Exception:  # noqa: BLE001
                pass
            ctx.close()
            browser.close()


def tts_run(job: dict, storage_state: str, headless: bool = True) -> Path:
    """NARRATION through the site's Import Media > Text to Speech panel (owner, 1 Jan 2027): {"kind": "tts", "language": "Hindi (India)", "voice": "Kunal", "speed": 1, "pitch": 0,
    "lines": [{"name", "text"}]}. The first line goes through the panel, and the request the page sends is learned; the other lines repeat that request directly with their own text.
    Every line is saved as <name>_voice.mp3 (kept on videoexpress-out). Raises Blocked at the end: nothing is exported or published."""
    from urllib.parse import parse_qsl
    from playwright.sync_api import sync_playwright
    OUT.mkdir(parents=True, exist_ok=True)
    sel, lines = json.loads((HERE / "selectors.json").read_text(encoding="utf-8")), job["lines"]
    PANEL = """() => [...document.querySelectorAll('select')].filter(e => e.options.length).map(e => ({id: e.id, name: e.name, n: e.options.length, now: (e.selectedOptions[0] || {}).text, opts: [...e.options].slice(0, 400).map(o => [o.value.slice(0, 60), o.text.trim().slice(0, 40)]).filter(o => /hindi|hi-in|kunal/i.test(o.join(' ')))}))"""
    PICK = """([want]) => { const w = want.toLowerCase(); for (const s of document.querySelectorAll('select')) for (const o of s.options) if (o.text.trim().toLowerCase().startsWith(w)) { s.value = o.value; s.dispatchEvent(new Event('input', {bubbles: true})); s.dispatchEvent(new Event('change', {bubbles: true})); if (window.jQuery) window.jQuery(s).trigger('change'); return [s.id || s.name, o.value, o.text.trim()]; } return null; }"""
    seen: list = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        kw = {"storage_state": storage_state} if storage_state and os.path.exists(storage_state) else {}
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True, **kw)
        page = ctx.new_page()
        net: list = []
        attach_network_log(page, net)
        r = Runner(page, sel)

        def learn(resp):
            q = resp.request
            if q.method == "POST" and q.post_data and resp.url.startswith("https://app.videoexpress.ai"):
                try:
                    seen.append((q.url, q.headers.get("content-type", ""), q.post_data, resp.status, resp.text()))
                except Exception:  # noqa: BLE001
                    pass

        def save(name: str, answer: str) -> bool:
            """The audio of an answer: a link in it, or the library id of the new item."""
            log.error("TTS ANSWER %s: %s", name, answer[:1500])
            m = re.findall(r'https?:[^"\\s]*?\.(?:mp3|wav|ogg|m4a)[^"\\s]*', answer.replace("\\/", "/"))
            m += ["https://app.videoexpress.ai" + u for u in re.findall(r'"(/[^"]+?\.(?:mp3|wav|ogg|m4a)[^"]*)"', answer.replace("\\/", "/"))]
            m += [f"https://app.videoexpress.ai/library/download/{i}" for i in re.findall(r'"(?:mediaId|media_id|id)"\s*:\s*"?(\d{3,})', answer)]
            for u in m:
                a = page.context.request.get(u, max_redirects=3)
                b = a.body()
                log.error("TTS TRY %s -> HTTP %s, %d bytes, %s", re.sub(r"[?].*", "", u)[:160], a.status, len(b), a.headers.get("content-type", ""))
                if a.status == 200 and len(b) > 3000 and b[:1] not in (b"<", b"{"):
                    (OUT / f"{name}_voice.mp3").write_bytes(b)
                    log.error("TTS SAVED %s_voice.mp3: %d bytes", name, len(b))
                    return True
            return False
        try:
            page.goto(START_URL, wait_until="domcontentloaded")
            if r.present("login_page", 4000):
                r.login()
            r.dismiss_popups()
            r.guard()
            if not r.present("home_ready", 25000):
                raise Blocked(f"the VideoExpress home page did not load as signed in. {r.shot('home')}")
            for close in ("button[class*='two-factor-reminder__dis']", "xpath=//*[contains(normalize-space(.),'Latest News and Updates')]//button[normalize-space()='Close']", "button:has-text('Not today')"):
                try:
                    page.locator(close).first.click(timeout=1500)
                except Exception:  # noqa: BLE001
                    pass
            CARD = """() => { const side = [...document.querySelectorAll('a')].find(a => /Import Media/.test(a.innerText)); const c = [...document.querySelectorAll('body *')].filter(e => e.offsetParent !== null && !side.contains(e) && e.children.length === 0 && (e.innerText || '').trim() === 'Text to Speech').map(e => { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2, r.width]; }).filter(r => r[2] > 0); return c[0] || null; }"""
            for attempt in range(4):                               # the sidebar button toggles the panel: click it only while the panel's own card is not there
                spot = page.evaluate(CARD)
                if spot:
                    page.mouse.click(spot[0], spot[1])
                    page.wait_for_timeout(3000)
                    if page.locator("textarea[placeholder*='Enter text']").locator("visible=true").count():
                        break
                bb = page.locator("a:has-text('Import Media')").first.bounding_box()
                if not page.evaluate(CARD) and bb:
                    page.mouse.click(bb["x"] + bb["width"] / 2, bb["y"] + 20)
                    page.wait_for_timeout(3000)
                r.shot(f"tts_open_{attempt}")
            box = page.locator("textarea[placeholder*='Enter text']").locator("visible=true").first
            if not box.count():
                r.dump("tts_panel_missing")
                raise StepError("the Text to Speech panel did not open. " + r.shot("tts_not_open"))
            log.error("TTS SELECTS before: %s", json.dumps(page.evaluate(PANEL), ensure_ascii=False)[:3000])
            log.error("TTS LANGUAGE %s", page.evaluate(PICK, [job.get("language", "Hindi (India)")]))
            page.wait_for_timeout(3500)
            log.error("TTS VOICE %s", page.evaluate(PICK, [job.get("voice", "Kunal")]))
            page.wait_for_timeout(1500)
            log.error("TTS SELECTS after: %s", json.dumps(page.evaluate(PANEL), ensure_ascii=False)[:3000])
            try:
                log.error("TTS PANEL HTML: %s", re.sub(r"<option.*?</option>", "", box.locator("xpath=ancestor::*[.//button][1]").inner_html(), flags=re.S)[:6000])
            except Exception:  # noqa: BLE001
                pass
            box.fill(lines[0]["text"])
            r.shot("tts_filled")
            page.on("response", learn)
            page.locator("button:has-text('Import Speech'), a:has-text('Import Speech')").locator("visible=true").first.click(timeout=6000)
            key, end = lines[0]["text"][:25], time.time() + 120
            hit = None
            while time.time() < end and not hit:
                page.wait_for_timeout(1500)
                for s in seen:
                    form = dict(parse_qsl(s[2], keep_blank_values=True)) if "json" not in s[1] else {}
                    field = next((k for k, v in form.items() if key in v), None)
                    if field or ("json" in s[1] and key in json.dumps(json.loads(s[2]), ensure_ascii=False)) or key in s[2]:
                        hit = (*s, form, field)
            r.shot("tts_after_import")
            if not hit:
                log.error("TTS other posts: %s", [(x[0], x[3]) for x in seen])
                raise StepError("no request with the text was seen after Import Speech. " + r.shot("tts_no_request"))
            url, ctype, _, status, answer, form, field = hit
            log.error("TTS LEARNED %s (%s) status %s, text field %r, form %s", url, ctype, status, field, json.dumps({k: ("<csrf>" if "csrf" in k or "token" in k else v[:60]) for k, v in form.items()}, ensure_ascii=False))
            ok = save(lines[0]["name"], answer)
            if not ok:
                page.wait_for_timeout(8000)
                log.error("TTS later answers: %s", [(x[0][:120], x[3], x[4][:300]) for x in seen[-5:]])
            for it in lines[1:] if field and ok else []:
                res = page.evaluate(Runner.POST_JS.replace("text: t.slice(0, 300)", "text: t.slice(0, 3000)"), [url, {**form, field: it["text"]}])
                if not save(it["name"], json.dumps(res.get("json") or res.get("text") or res, ensure_ascii=False)):
                    raise StepError(f"direct speech call for {it['name']} gave no audio")
            n = len(list(OUT.glob("*_voice.mp3")))
            raise (Blocked if n == len(lines) else StepError)(f"text to speech: {n} of {len(lines)} lines saved as *_voice.mp3; nothing is exported or published")
        finally:
            r.shot("final")
            (OUT / "network.json").write_text(json.dumps(net, ensure_ascii=False, indent=1))
            try:
                ctx.storage_state(path=storage_state) if storage_state else None
            except Exception:  # noqa: BLE001
                pass
            ctx.close()
            browser.close()


def run(job: dict, storage_state: str = "", headless: bool = True) -> Path:
    from playwright.sync_api import sync_playwright          # imported here so validation works without Playwright
    OUT.mkdir(parents=True, exist_ok=True)
    if job.get("kind") == "probe":
        probe(job, storage_state, headless)
        raise Blocked("probe finished (read-only): read the PROBE lines in the log")
    if job.get("kind") == "tts":
        return tts_run(job, storage_state, headless)
    if job.get("kind") == "t2v":
        return t2v_probe(job, storage_state, headless)
    scenes = list(job["scenes"]) + ([outro_scene(job)] if job.get("outro", True) else [])
    scenes = [dict(sc) for sc in scenes]
    voice = job.get("voice", "own")
    narrator = Runner.__new__(Runner)
    narrator.narr = []
    if job.get("kind") == "drama":
        voice = "native"                                       # dialogue and sound come from the site; only the closing line is the repository's own voice
        if job.get("outro", True):
            narrator.prepare_narration(job, [scenes[-1]])
            narrator.narr = [None] * (len(scenes) - 1) + narrator.narr
    elif job.get("clips_only"):                                # clips for an outside editor (Videosly): no narration here, every clip the site's longest (10 s) so a longer voiceover fits
        for sc in scenes:
            sc["seconds"] = 10
    elif voice == "own":
        narrator.prepare_narration(job, scenes)               # speaks every line first, sets each clip's length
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
        r.narr, r.voice = narrator.narr, voice
        try:
            r.open_creator(job["ratio"], job, OUT / "refs")
            if storage_state:                    # keep the signed-in session so the next run does not log in again (the site rate-limits sign-ins)
                try:
                    ctx.storage_state(path=storage_state)
                except Exception:  # noqa: BLE001
                    pass
            r.configure(job, OUT / "refs")
            job = dict(job, scenes=scenes)
            keep = {int(k): v for k, v in (job.get("keep_clips") or {}).items()}     # scene number -> library id of a clip already made: only the other scenes are made again
            if keep:
                for i, sc in enumerate(scenes, 1):
                    if i in keep:
                        log.error("KEEP scene %d: library clip %s", i, keep[i])
                    else:
                        r.make_scene(i, sc, job["ratio"])
            elif job.get("reuse_library"):                         # the clips were already made (a run that stopped after submitting them): take the newest ones from the library, make nothing new
                log.error("REUSE: making no clips, taking the %d newest clips of the library", len(scenes))
            else:
                for i, sc in enumerate(scenes, 1):
                    r.make_scene(i, sc, job["ratio"])
            if not job.get("assemble"):                          # direct route: take each finished clip from the socket's result URL
                if job.get("recipe"):
                    from . import recipe as R
                    (OUT / f"{job['title'].replace(' ', '_')}_recipe.md").write_text(R.card_markdown(job["recipe"]), encoding="utf-8")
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
