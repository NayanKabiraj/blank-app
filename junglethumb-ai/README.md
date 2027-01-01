# JungleThumb AI

Makes five different YouTube thumbnails from one wildlife documentary script, scores them and writes a comparison page. Open-source libraries only. No API key, no account, no login. It never publishes anything.

```bash
python main.py --title "The Leopard of Rudraprayag" --script input/documentary.md --animal leopard --location "Rudraprayag, India"
python main.py serve        # the same in the browser: http://127.0.0.1:8000
```

What one run does: reads the script, looks up other videos on the subject, measures their thumbnails, picks five ideas that the script supports, gets a picture for each, adds light and lettering, scores them, tries weak ones again (at most three times) and saves `output/<number>-<title>/` with the JPGs (1280x720), `report.html`, `result.json`, `research.json` and a ZIP. Every try is kept in `data/junglethumb.sqlite`.

Useful options: `--frames FOLDER` (take the pictures from the film's own clips), `--language hi`, `--headline 3="HE WAS FOLLOWED"`, `--backend comfyui|diffusers|frames`, `--dry-run` (no network, no models, test cards only). Exit code 0 = five thumbnails, 2 = fewer than five, 1 = stopped with a reason.

## Where the pictures come from

| Source | What it needs | Notes |
|---|---|---|
| `frames` | a folder with clips or stills, `ffmpeg` | Truest to the film: OpenCLIP and YOLO find the moment that fits each idea. A few minutes on a processor the first time, then only new clips are measured. |
| `comfyui` | a running ComfyUI with a checkpoint | Best for new pictures. See below. |
| `diffusers` | about 5 GB of free disk and 8 GB of memory | Downloads an open Stable Diffusion 1.5 model by itself. Works without a graphics card, in minutes per picture; clearly weaker anatomy than SDXL. |

`auto` takes `frames` when a folder is given, else ComfyUI when it answers, else `diffusers`.

## Research without a key

The video list comes from YouTube's public results page (yt-dlp). If the environment has the YouTube access this repository already uses for its uploads (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`, set as GitHub secrets), the exact numbers, dates, likes and channel sizes are read through it, at about 2 quota units per 50 videos. Without it those fields stay empty. Results are cached for 24 hours. If YouTube does not answer, the run goes on and the report says so.

## Install on Windows 11

1. Install Python 3.11 or newer from python.org (tick "Add to PATH") and ffmpeg (`winget install Gyan.FFmpeg`).
2. In this folder:
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu124   # NVIDIA card; leave the address out for processor only
   pip install -r requirements.txt
   python main.py serve
   ```
3. The first run downloads the models (OpenCLIP 600 MB, YOLOv8 6 MB, EasyOCR 100 MB) from public addresses.

Linux and macOS: the same with `python3 -m venv .venv && . .venv/bin/activate`.

## ComfyUI

1. Download the portable Windows build from github.com/comfyanonymous/ComfyUI/releases, unpack it, start `run_nvidia_gpu.bat`. It answers at `http://127.0.0.1:8188`.
2. Put `sd_xl_base_1.0.safetensors` (huggingface.co/stabilityai/stable-diffusion-xl-base-1.0, 6.9 GB, no login) in `ComfyUI/models/checkpoints`.
3. Set `generation.checkpoint` and, for SDXL, `generation.size: [1344, 768]` in `config.yaml`. For another graph export it with "Save (API format)" and set `generation.workflow`.

Memory for the card: SD 1.5 from 4 GB, SDXL from 8 GB, Flux from 12 GB. With less, the program uses low-memory mode or says that it can not run.

## The score

Yellow parts are measured in the picture (subject, contrast, composition, size on a phone, letters). Blue parts (emotion, fit to the story) are the opinion of OpenCLIP. The score ranks the five against each other. It does not predict click-through rate, and views of other videos are not click-through rate either.

`analysis.layout_record` points to small copies of the channel's earlier thumbnails: a new one with the same layout is refused and tried again.

## Limits

- YOLOv8 was trained without tigers and leopards, so it finds "an animal" and OpenCLIP names it. Odd poses can be missed.
- The story reader works with word lists (English and Hindi), not with a language model. Lines that start with `Picture:` under a sentence help it a lot. It only uses sentences of the script; if the script has no meeting between animal and person, the third idea says so and shows none.
- Look at the five before you use one: a model can not judge anatomy or taste reliably.

## When something goes wrong

| Message | Do this |
|---|---|
| `ComfyUI does not answer` | start ComfyUI, or use `--backend diffusers` |
| `ComfyUI has no checkpoint` | put the file in `models/checkpoints` or change `generation.checkpoint` |
| `no further still of the film suits this idea` | give more clips, or your own headline and another backend |
| `the script never mentions a ...` | check `--animal` |
| `Hindi letters need Pillow with libraqm` | `pip install --upgrade pillow` |
| YouTube answers nothing | wait an hour (rate limit); the run works without research |

## Tests

`python -m pytest -q tests` uses stand-ins for YouTube, the models and ComfyUI, so it proves the logic, not the quality of a picture model.

## Your own words and picture ideas

`--brief brief.json` takes words and pictures written by a person (all keys optional; the numbers are the five ideas):

```json
{"words": {"small": "...", "a": "125 मौतें", "b": "8 साल", "english": "LEOPARD OF RUDRAPRAYAG", "chip": "1925"},
 "words_for": {"3": {"a": "आदमख़ोर", "b": "पीछे था"}},
 "promises": {"1": "text on the red brush stroke"},
 "pictures": {"3": "what the picture shows, in English"}}
```

Without a brief the program takes the words from the script and from `research/text_research.py`: which hooks (number, place, man-eater, name) the videos that ran ahead use, and what people type into YouTube's search.
