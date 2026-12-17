# Production checklist

- [ ] `python -m shorts.histdoc check doc.json` passes
- [ ] SEO: `seo-research.yml` (hl=hi, gl=IN) on the topic's search phrases; tags and title hashtags from it
- [ ] VideoExpress: `ve_*.json` dispatched ONCE to `videoexpress.yml` (`job_files`, `publish` false); one frame per clip checked
- [ ] Videosly: clips not needed; narration videos of at most 30 lines each, one segment per line, no passage, voice `hin-advait-male`, captions none, music none, sound effects off, 16:9; scene durations read with `videosly_open_video`
- [ ] `python -m shorts.histdoc film doc.json durations.json <narration links>` writes film.json
- [ ] `python -m shorts.histdoc thumbs doc.json` draws thumbnail versions B; the picked one is thumbnail.jpg
- [ ] `docfilm.yml` (film = film.json, yt_channel storybook): build, freeze gate, upload, release slot; read video_id and release
- [ ] If the thumbnail is refused: verify the channel, then `docfilm.yml` with `thumbnail_for`
