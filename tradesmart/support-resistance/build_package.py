"""TradeSmart India - Support and Resistance: writes script.md, storyboard.json and captions.srt from ONE scene table, so the three never disagree.

Caption times are ESTIMATED (words share their scene's time window); they must be re-synced to the real voiceover (durations from Videosly)
before publishing. Scene 5 uses the real Nifty 50 chart in charts/c5_real_nifty.png (make_real_chart.py).

    python3 tradesmart/support-resistance/build_package.py
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent

SCENES = [
    {"id": 1, "name": "HOOK", "start": 0, "end": 20, "chart": "charts/c1_hook.png", "status": "sample made (silent, simulated chart)",
     "visual": "Simulated Nifty-style candlestick chart (candles appear one by one) approaching a gold dashed horizontal resistance line, price turning back several times.",
     "labels": ["RESISTANCE (simulated)"], "sound": "soft low synth pad, no effects; clip sound none",
     "lines": ["क्या आपने कभी देखा है कि कोई शेयर एक ही कीमत के आसपास बार-बार रुक जाता है?",
               "आज समझेंगे Support और Resistance का असली मतलब।"]},
    {"id": 2, "name": "INTRODUCTION", "start": 20, "end": 60, "chart": None, "status": "label card in sample; presenter not made",
     "visual": "AI presenter (consistent Indian financial educator, calm, little gesture) in the dark navy studio; the label card appears beside him.",
     "labels": ["SUPPORT = संभावित खरीदारी क्षेत्र", "RESISTANCE = संभावित बिकवाली क्षेत्र"], "sound": "pad continues at low level",
     "lines": ["नमस्कार! TradeSmart India में आपका स्वागत है। बाज़ार को समझें, समझदारी से ट्रेड करें।",
               "किसी भी चार्ट पर सबसे पहले जो चीज़ें दिखती हैं, उनमें से दो हैं Support और Resistance।",
               "Support वह क्षेत्र है जहाँ कीमत गिरते-गिरते कई बार रुकी या पलटी हो। इसे हम संभावित खरीदारी क्षेत्र कहते हैं।",
               "Resistance वह क्षेत्र है जहाँ कीमत चढ़ते-चढ़ते कई बार अटकी हो। इसे हम संभावित बिकवाली क्षेत्र कहते हैं।",
               "ध्यान रखिए, यहाँ शब्द है 'संभावित'। यानी ये जगहें संभावना दिखाती हैं, गारंटी नहीं।",
               "इस वीडियो के अंत तक आप जानेंगे कि इन्हें कैसे पहचानें, कब ये टूटते हैं और कौन सी पाँच ग़लतियों से बचना चाहिए।"]},
    {"id": 3, "name": "SUPPORT", "start": 60, "end": 180, "chart": "charts/c3_support.png", "status": "chart made",
     "visual": "Clearly SIMULATED chart: a gold-shaded support ZONE with four numbered price reactions; one candle wick dips below the zone and closes back inside. Zoom to each reaction in turn.",
     "labels": ["SUPPORT ZONE", "reaction 1-4", "Zone = क्षेत्र, एक कीमत नहीं", "SIMULATED DATA"], "sound": "soft tick on each reaction marker",
     "lines": ["आइए पहले Support को एक साफ़ सिमुलेटेड चार्ट पर देखते हैं। ध्यान दीजिए, यह चार्ट समझाने के लिए बनाया गया है, असली बाज़ार का भाव नहीं।",
               "यहाँ कीमत जब-जब नीचे आई, एक ही क्षेत्र के आसपास रुककर वापस ऊपर गई। यह पहली प्रतिक्रिया है, फिर दूसरी, तीसरी और चौथी।",
               "ऐसा क्यों होता है? एक सामान्य व्याख्या यह है कि जिन खरीदारों ने पहले वहाँ से खरीदा था, वे वहाँ दोबारा नज़र रखते हैं। पर यह एक व्याख्या है, कोई नियम नहीं।",
               "लेकिन देखिए, कीमत हर बार ठीक एक ही अंक पर नहीं पलटी। कभी थोड़ा ऊपर, कभी थोड़ा नीचे। यहाँ एक कैंडल की परछाईं, यानी wick, ज़ोन के नीचे गई, पर बंद होते समय कीमत वापस ज़ोन के अंदर थी।",
               "इसलिए Support को एक रेखा नहीं, एक पट्टी, यानी zone, की तरह देखिए।",
               "और याद रखिए, कोई क्षेत्र पहले काम कर चुका है, इसका मतलब यह नहीं कि आगे भी करेगा। कोई भी Support गारंटी नहीं है।",
               "जब कीमत Support के नीचे मज़बूती से बंद होती है, तो कई ट्रेडर उसे कमज़ोरी का संकेत मानते हैं, और पुराना Support कभी-कभी नया Resistance बन जाता है। इसे role reversal कहते हैं।"]},
    {"id": 4, "name": "RESISTANCE", "start": 180, "end": 300, "chart": "charts/c4_resistance.png", "status": "chart made",
     "visual": "Two SIMULATED panels with volume bars under the candles: A) breakout, a strong close above the zone with rising volume; B) rejection, a long upper wick and a close back inside the zone with fading volume. Candle closes highlighted with gold rings.",
     "labels": ["RESISTANCE ZONE", "close", "volume", "breakout", "rejection", "SIMULATED DATA"], "sound": "soft whoosh on the breakout, soft low tone on the rejection",
     "lines": ["अब Resistance। यहाँ कीमत ऊपर चढ़ती है, एक क्षेत्र के पास पहुँचती है, और बार-बार लौट आती है। इन्हें हम rejection कहते हैं।",
               "rejection पहचानने का एक आसान तरीका है लंबी ऊपरी परछाईं, यानी upper wick, और कैंडल का बंद भाव ज़ोन के नीचे।",
               "अब दो स्थितियाँ देखिए। पहली, breakout। यहाँ कीमत ज़ोन के ऊपर मज़बूती से बंद होती है, यानी close ऊपर, और साथ में volume बढ़ा हुआ दिखता है।",
               "दूसरी, false breakout, यानी rejection। कीमत ज़ोन के ऊपर जाती तो है, पर बंद होते-होते वापस अंदर आ जाती है, और volume घटता जाता है।",
               "ध्यान दीजिए, सिर्फ़ wick का ऊपर जाना breakout नहीं है। ज़्यादातर ट्रेडर close को देखते हैं।",
               "और volume? ऊँचा volume अक्सर इस बात का संकेत माना जाता है कि ज़्यादा लोग उस चाल में शामिल हैं। पर यह पक्का नियम नहीं, सिर्फ़ एक सहायक संकेत है।",
               "ये दोनों उदाहरण सिमुलेटेड हैं, ताकि फ़र्क साफ़ दिखे।"]},
    {"id": 5, "name": "PRACTICAL EXAMPLE", "start": 300, "end": 420, "chart": "charts/c5_real_nifty.png", "status": "chart made from REAL Nifty 50 daily data (third-party copy, not cross-checked with the NSE file)",
     "visual": "The real Nifty 50 daily chart, 24 Mar to 30 Sep 2025 (a completed period), with the resistance zone (25,079-25,246) and the support zone (24,338-24,588) drawn step by step; the source, dates and 'historical, not a recommendation' stay on screen.",
     "labels": ["Nifty 50, 24 Mar 2025 - 30 Sep 2025", "Source: Yahoo Finance ^NSEI, retrieved 16 Dec 2026", "HISTORICAL DATA - not a recommendation"], "sound": "soft tick per step",
     "lines": ["अब एक असली ऐतिहासिक चार्ट पर देखते हैं। यह निफ्टी 50 का डेली चार्ट है, चौबीस मार्च दो हज़ार पच्चीस से तीस सितंबर दो हज़ार पच्चीस तक, और डेटा Yahoo Finance से सोलह दिसंबर को लिया गया है।",
               "इस दौर में कीमत ने लगभग पच्चीस हज़ार के ऊपरी क्षेत्र पर पाँच बार स्विंग हाई बनाया, और लगभग चौबीस हज़ार पाँच सौ के निचले क्षेत्र के आसपास छह बार स्विंग लो बनाया। यहाँ ज़ोन एक तय नियम से निकाले गए हैं, हाथ से नहीं।",
               "ध्यान दीजिए, यह पुराना डेटा है, आज का भाव नहीं, और यह कोई सलाह नहीं है।",
               "पहला कदम: बड़े time frame पर सबसे साफ़ swing high और swing low ढूँढिए।",
               "दूसरा कदम: जहाँ कीमत बार-बार पलटी हो, वहाँ एक पतली पट्टी बनाइए, रेखा नहीं।",
               "तीसरा कदम: देखिए कि कीमत इन ज़ोन के पास कैसे व्यवहार करती है, कैंडल कैसे बंद होती है और volume कैसा है।",
               "चौथा कदम: खुद से पूछिए, अगर यह ज़ोन ग़लत निकला, तो मैं कहाँ मानूँगा कि मेरा विचार ग़लत था? यही stop loss की सोच है।",
               "पाँचवाँ कदम: उस संभावित नुकसान के हिसाब से position size तय कीजिए, ताकि एक ग़लत निर्णय आपके पूरे capital को न हिला दे।",
               "यह सिर्फ़ विश्लेषण की प्रक्रिया है। यहाँ कोई खरीद-बिक्री का सुझाव नहीं दिया जा रहा।"]},
    {"id": 6, "name": "COMMON MISTAKES", "start": 420, "end": 510, "chart": "charts/c6_mistakes.png", "status": "chart made",
     "visual": "Four mistake cards appear one at a time with a red cross; the chart shows 'too many levels' beside 'a few clear zones'.",
     "labels": ["1. बहुत सारे levels", "2. Zone = सटीक कीमत नहीं", "3. हर breakout पर खरीद", "4. Stop loss और position sizing की अनदेखी"], "sound": "soft low tone per card",
     "lines": ["अब चार आम ग़लतियाँ।",
               "पहली, बहुत सारे levels बनाना। जब चार्ट पर हर जगह रेखाएँ हों, तो कोई भी रेखा कुछ नहीं बताती।",
               "दूसरी, zone को एक सटीक कीमत मान लेना। बाज़ार में कुछ अंक ऊपर-नीचे होना आम बात है।",
               "तीसरी, हर breakout पर खरीद लेना। कई breakout टिकते नहीं, इसलिए close, volume और अपनी योजना की पुष्टि ज़रूरी है।",
               "चौथी, stop loss और position sizing को नज़रअंदाज़ करना। सबसे अच्छा दिखने वाला विचार भी ग़लत हो सकता है।",
               "याद रखिए, लक्ष्य हर ट्रेड जीतना नहीं, बल्कि अपने जोखिम को सीमित रखना है।"]},
    {"id": 7, "name": "SUMMARY", "start": 510, "end": 570, "chart": None, "status": "not made",
     "visual": "Presenter with five numbered gold recap cards appearing one by one.",
     "labels": ["1 Zone", "2 Close + volume", "3 Few levels", "4 Stop loss", "5 Position size"], "sound": "pad up slightly, soft tick per card",
     "lines": ["चलिए, पाँच ज़रूरी बातें दोहराते हैं।",
               "एक: Support संभावित खरीदारी क्षेत्र है और Resistance संभावित बिकवाली क्षेत्र।",
               "दो: इन्हें zone की तरह देखिए, कोई एक सटीक कीमत नहीं।",
               "तीन: breakout में close और volume देखिए, सिर्फ़ wick नहीं।",
               "चार: बहुत ज़्यादा levels मत बनाइए, कुछ साफ़ क्षेत्र काफ़ी हैं।",
               "पाँच: हर विचार के साथ stop loss और position size पहले से तय कीजिए।"]},
    {"id": 8, "name": "CTA", "start": 570, "end": 600, "chart": None, "status": "not made",
     "visual": "Presenter, channel logo and the Subscribe button; the Hindi disclaimer on screen to the end; 20 s end screen with a related-video slot.",
     "labels": ["TradeSmart India", "Subscribe", "बाज़ार को समझें। समझदारी से ट्रेड करें।", "शैक्षणिक उद्देश्य, निवेश सलाह नहीं"], "sound": "pad fades out",
     "lines": ["ऐसे ही Trading Concepts को आसान हिंदी में सीखने के लिए TradeSmart India को Subscribe करें।",
               "अगले विषय के लिए कमेंट में बताइए, आप कौन सा concept सीखना चाहते हैं?",
               "यह वीडियो केवल शैक्षणिक उद्देश्य के लिए है। यह किसी प्रकार की निवेश या ट्रेडिंग सलाह नहीं है।"]},
]


def ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def words(t: str) -> int:
    return len(t.split())


def main() -> None:
    total_words = sum(words(l) for s in SCENES for l in s["lines"])
    md = ["# TradeSmart India: Support and Resistance Explained, Hindi script", "",
          "Language: Hindi with English trading terms. Presenter: a calm male Indian financial educator (assumption: the brief names no gender; Hindi verbs are written neutral where possible, confirm before the voice is chosen).",
          "All chart prices are SIMULATED and labelled. Scene 5 uses a REAL historical chart (Nifty 50 daily, a completed period, third-party data copy); every other chart is SIMULATED and labelled.", ""]
    for s in SCENES:
        md.append(f"## Scene {s['id']}: {s['name']} ({s['start'] // 60}:{s['start'] % 60:02d}-{s['end'] // 60}:{s['end'] % 60:02d})")
        md.append("")
        md += [f"- {l}" for l in s["lines"]]
        md.append("")
    md.append(f"Narration length: {total_words} Hindi words (about {total_words / 2.2 / 60:.1f} min of speech at ~2.2 words/s; the rest of the 10 minutes is chart animation and pauses).")
    (HERE / "script.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    sb = {"video": "Support and Resistance Explained", "channel": "TradeSmart India", "format": "16:9 1080p master, 720p MP4 deliverable", "target_seconds": 600,
          "presenter": "consistent AI presenter, Indian financial educator, professional, calm, natural Hindi, no exaggerated gestures",
          "look": "dark navy financial environment, gold highlights, green bullish and red bearish candles, clean professional graphics",
          "scenes": [{k: v for k, v in s.items()} for s in SCENES]}
    (HERE / "storyboard.json").write_text(json.dumps(sb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    srt, n = [], 1
    for s in SCENES:
        span = s["end"] - s["start"] - 1.0
        durs = [words(l) / 2.2 for l in s["lines"]]            # Hindi speech at about 2.2 words a second
        gap = max(0.0, (span - sum(durs)) / len(durs))          # the rest of the scene is pauses and chart animation
        t = s["start"] + 0.5
        for l, d in zip(s["lines"], durs):
            srt.append(f"{n}\n{ts(t)} --> {ts(t + d)}\n{l}\n")
            n += 1
            t += d + gap
    (HERE / "captions.srt").write_text("\n".join(srt), encoding="utf-8")
    print("words", total_words, "captions", n - 1)


if __name__ == "__main__":
    main()
