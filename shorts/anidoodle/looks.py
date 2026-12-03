"""List the looks of the chalk-library films, newest first (rule 29: vary the look; read this before choosing tomorrow's looks).

    python3 -m shorts.anidoodle.looks
"""
import subprocess

from shorts import anidoodle


def main() -> None:
    films = [d.name for d in sorted(anidoodle.FILMS.iterdir()) if (d / "film.ts").exists()]
    def last_commit(fid: str) -> str:
        r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(anidoodle.film_dir(fid))], capture_output=True, text=True)
        return r.stdout.strip() or "uncommitted"
    for fid in sorted(films, key=last_commit, reverse=True):
        print(f"{last_commit(fid):12} {fid:36} look: {anidoodle.film_look(fid) or '(no LOOK header)'}")
    libs = sorted(p.name for p in (anidoodle.ROOT / "anidoodle" / "chalklib").glob("*.ts")) if hasattr(anidoodle, "ROOT") else []
    if libs:
        print("library:", ", ".join(libs), "(index: anidoodle/LIBRARY.md)")


if __name__ == "__main__":
    main()
