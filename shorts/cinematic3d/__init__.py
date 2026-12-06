"""Cinematic 3D explainer engine (owner request, 6 Dec 2026): Blender (headless, `bpy`) scenes with a director layer on top of the channel's existing narration, timing and FFmpeg composition.

What is here
  styles.py     topic -> visual identity (space, science, history, technology, myth busting, nature), seeded so two videos never share a composition
  director.py   narration timeline -> shot list (camera grammar, layout, beats on the words, transitions) with a repetition ledger (data/cinematic3d/history.json)
  quality.py    checks before a render is called finished: size, duration, black or frozen frames, smoothness, narration sync, repetition
  transitions.py FFmpeg `xfade` chains between scene clips
  audio.py      narration envelope (for lip-sync and beat timing) from the existing narration WAV
  blender/      the Blender Python library: core (render settings), camera rigs, lighting, materials, fx, avatar, diagrams, scene builders
  render.py     headless render of one scene spec (preview or final), frames -> FFmpeg
  build.py / run.py  plan -> narration (existing TTS) -> shot list -> scenes -> composition (never uploads: publishing stays a manual step, like shorts.cinematic)

Hardware: no GPU is assumed. Eevee needs an OpenGL context (it works with Mesa software rendering but slowly), Cycles runs on the CPU with a low sample count and the built-in denoiser;
`render.choose_engine` picks the cheaper one that works on the machine. Previews are tiny and sparse; finals are 720x1280 (scaled to 1080x1920 by FFmpeg).
Install and usage: shorts/cinematic3d/README.md and the skills in .claude/skills/ (cinematic-director, blender-animation, 2d-motion-graphics, cinematic-lighting, camera-choreography, visual-effects, scene-storytelling).
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HISTORY = ROOT / "data" / "cinematic3d" / "history.json"
