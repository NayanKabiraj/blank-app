"""Small client for a local ComfyUI server."""
import time
import uuid

import requests


class ComfyError(RuntimeError):
    pass


class Comfy:
    def __init__(self, url: str, timeout: float = 900, retries: int = 2, session=None, sleep=time.sleep):
        self.url, self.timeout, self.retries, self.s, self.sleep, self.id = url.rstrip("/"), timeout, retries, session or requests, sleep, uuid.uuid4().hex

    def alive(self) -> bool:
        try:
            return self.s.get(self.url + "/system_stats", timeout=3).status_code == 200
        except requests.RequestException:
            return False

    def checkpoints(self) -> list[str]:
        r = self.s.get(self.url + "/object_info/CheckpointLoaderSimple", timeout=15).json()
        return r["CheckpointLoaderSimple"]["input"]["required"]["ckpt_name"][0]

    def check(self, name: str) -> None:
        have = self.checkpoints()
        if name not in have:
            raise ComfyError(f"ComfyUI has no checkpoint '{name}'. Put the file in ComfyUI/models/checkpoints, or set generation.checkpoint to one of: {', '.join(have) or 'none installed'}")

    def queue(self) -> dict:
        q = self.s.get(self.url + "/queue", timeout=10).json()
        return {"running": len(q.get("queue_running", [])), "waiting": len(q.get("queue_pending", []))}

    def run(self, workflow: dict) -> bytes:
        last = None
        for k in range(self.retries + 1):
            try:
                return self._once(workflow)
            except requests.RequestException as e:           # the server was away for a moment; a refused workflow is not repeated
                last = e
                self.sleep(3 * (k + 1))
        raise ComfyError(f"ComfyUI did not answer: {last}")

    def _once(self, workflow: dict) -> bytes:
        r = self.s.post(self.url + "/prompt", json={"prompt": workflow, "client_id": self.id}, timeout=30)
        if r.status_code != 200:
            raise ComfyError(f"ComfyUI refused the workflow: {r.text[:400]}")
        pid, t = r.json()["prompt_id"], time.monotonic()
        while time.monotonic() - t < self.timeout:
            h = self.s.get(f"{self.url}/history/{pid}", timeout=30).json().get(pid)
            if h:
                if h.get("status", {}).get("status_str") == "error":
                    raise ComfyError(f"the generation failed in ComfyUI: {str(h['status'].get('messages'))[-400:]}")
                for o in h.get("outputs", {}).values():
                    for im in o.get("images", []):
                        v = self.s.get(self.url + "/view", params={k: im.get(k, "") for k in ("filename", "subfolder", "type")}, timeout=60)
                        v.raise_for_status()
                        return v.content
                raise ComfyError("ComfyUI finished without a picture")
            self.sleep(1)
        self.s.post(self.url + "/interrupt", timeout=10)
        raise ComfyError(f"no picture after {self.timeout:.0f} s; the job was stopped")
