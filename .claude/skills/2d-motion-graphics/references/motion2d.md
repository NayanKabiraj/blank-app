# Notes
- Frame generators are pure functions (t in seconds -> PIL image) so they are testable without FFmpeg.
- Keep fps at 24 to match the 3D renders, otherwise the xfade join resamples.
- Use `-pix_fmt yuv420p` and even dimensions for compatibility.
- A Short's safe zone: top 140 px, bottom 260 px, sides 64 px are covered by YouTube UI.
