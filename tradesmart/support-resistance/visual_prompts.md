# Visual prompts (VideoExpress image-to-video, 16:9)

Shared look sentence (put it in every prompt): "Dark navy financial studio with clean professional graphics, gold highlights, green bullish and red bearish candles, soft cool lighting, crisp modern look."
Presenter identity tag (repeat word for word wherever he appears): "an Indian man in his mid-thirties, short black hair, trimmed beard, navy blazer over a light shirt, calm confident expression, neat professional appearance".
Charts are NOT drawn by the image model: the charts in `charts/` (matplotlib, SIMULATED, labelled) are composited over the presenter clips or shown full screen, so no price, candle or number is ever invented by a generator. Text on screen is drawn by libass/Pillow (Devanagari shaping), never by the model.

| Scene | Image prompt | Video prompt |
|---|---|---|
| 2 Intro | Medium shot of [presenter tag] standing in a dark navy financial studio beside a large blank translucent glass panel, gold rim light, soft depth of field, every sign and screen blank. | He gestures gently toward the glass panel once, then returns his hand; a slow push-in. Only a quiet studio room tone is heard. |
| 3 Support | Over-the-shoulder view of [presenter tag] facing a large blank dark monitor wall in a navy studio, gold highlights on the desk. | A slow pan across the monitor wall; he nods slightly. No one speaks. |
| 4 Resistance | Close-up of [presenter tag] looking at a blank panel, thoughtful, navy studio. | A small head turn toward the panel and back; a slow push-in. No one speaks. |
| 6 Mistakes | Medium shot of [presenter tag] with a calm serious expression, blank red-edged card shapes floating behind him, navy studio. | He raises one finger, then lowers it; the camera drifts slowly. No one speaks. |
| 7 Summary | Medium shot of [presenter tag] smiling slightly, five blank gold-edged cards in an arc behind him. | He turns his palm up in an open gesture; a slow pull-out. No one speaks. |
| 8 CTA | Medium shot of [presenter tag] facing the camera, a blank gold subscribe-button shape beside him. | A small friendly nod; a slow push-in. No one speaks. |

Scenes 1, 3, 4, 5 and 6 are chart scenes: full-screen charts from `charts/` (scene 5: `c5_real_nifty.png`, real Nifty 50 daily data), animated by the build (candle reveal, zone fade-in, zoom to each reaction).
Never in any prompt: a real person's likeness, a broker or app logo, a real account screenshot, profit numbers.
