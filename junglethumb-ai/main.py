"""python main.py --title "The Leopard of Rudraprayag" --script input/documentary.md --animal leopard --location "Rudraprayag, India"
python main.py serve        opens the dashboard at http://127.0.0.1:8000"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import settings                                              # noqa: E402


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["serve"]:
        import uvicorn
        p = argparse.ArgumentParser()
        p.add_argument("--host", default="127.0.0.1")
        p.add_argument("--port", type=int, default=8000)
        a = p.parse_args(argv[1:])
        uvicorn.run("app.api:app", host=a.host, port=a.port)
        return 0
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--title", required=True)
    p.add_argument("--script", required=True, help="Markdown or text file with the narration")
    p.add_argument("--animal", default="")
    p.add_argument("--location", default="")
    p.add_argument("--background", default="", help="text file with the story background")
    p.add_argument("--frames", help="folder with the film's own clips or stills: the pictures are taken from there")
    p.add_argument("--backend", choices=["auto", "frames", "comfyui", "diffusers"])
    p.add_argument("--language", choices=["en", "hi"])
    p.add_argument("--headline", action="append", default=[], metavar="N=TEXT", help="your own headline for idea N")
    p.add_argument("--brief", help="JSON with your own words, promises and picture ideas (see README)")
    p.add_argument("--config")
    p.add_argument("--dry-run", action="store_true", help="no network, no models: test cards instead of pictures")
    a = p.parse_args(argv)
    cfg = settings.load(a.config, **{"generation.backend": a.backend, "language": a.language})
    import pipeline
    try:
        r = pipeline.run(a.title, Path(a.script).read_text(encoding="utf-8"), cfg, a.animal, a.location, Path(a.background).read_text(encoding="utf-8") if a.background else "", a.frames,
                         {int(k): v.strip() for k, v in (h.split("=", 1) for h in a.headline)}, a.dry_run, brief=json.loads(Path(a.brief).read_text(encoding="utf-8")) if a.brief else None)
    except (ValueError, RuntimeError, OSError) as e:
        print(f"STOPPED: {e}", file=sys.stderr)
        return 1
    for t in r["thumbnails"]:
        print(f"{t['rank']}. {t['name']}: {t['total']} of 100, \"{t['headline']}\", {t['source']}" + (f" [{'; '.join(t['problems'])}]" if t["problems"] else ""))
    print(f"{r['status']}: {len(r['thumbnails'])} thumbnails from '{r['backend']}' in {r['folder']}\nreport: {r['report']}")
    return 0 if r["status"] == "done" else 2


if __name__ == "__main__":
    raise SystemExit(main())
