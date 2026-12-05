# Viral Shorts research, 5 Dec 2026 (before building the Paper UI content)

Owner request (5 Dec 2026): research the viral Shorts first, then build the content accordingly.

## Method and honest limits
- Tool: vidIQ (outlier feed = views relative to the channel's usual; trending feed = views per hour now). Four useful calls: English Shorts outliers for brain/body science (20 videos, 500K+ views, last 3 months), English Shorts outliers for everyday-myth topics (15 videos, 1M+ views, 2%+ engagement), English trending science Shorts (17 videos, last 30 days), Hindi trending science Shorts (13 videos, last 30 days).
- A Hindi outlier search failed: the Hindi title index does not cover Shorts, and the keyword-only fallback returned unrelated roses and garden videos. So Hindi evidence comes from the trending feed only.
- About 65 videos in total, one snapshot in time, topic-matched by search so the sample is biased toward our niches. View counts are as reported by vidIQ on 5 Dec 2026, not verified on YouTube. Several channels are low-quality or loop channels (engagement under 1%): treated as noise.
- Nothing here is copied: topics are not owned, but every script, picture and sentence we publish is written from our own verified research (rule 4, and YouTube's inauthentic-content policy).

## What the viral Shorts have in common
1. **The title is a question about something the viewer has felt or seen.** "Why You Get Carsick While Reading" (19.3M views, 41 s), "Why You Can't Run In Your Dreams" (10.6M, 37 s), "Do You Smell Like Your Friends?" (2.6M, 56 s), "Do We See Upside Down?" (1.1M, 44 s), "Does Eating Turkey Make You Sleepy?" (561K, 30 s), "Why Blood Pools in Your Legs" (621K, 39 s). In the trending feeds, 25 of the 30 videos are "Why / Do / Does ... ?" or the Hindi "... क्यों होता है?".
2. **Short.** Outliers cluster at 17 to 60 seconds with the top ones at 23 to 45 s (sixth-finger video 23 s, 18.8M views; "same brain" 29 s, 5.5M views). Only 5 of the 35 outlier and trending Shorts listed in the English feeds ran over 70 s. Our current minimum of 40 s is at the long end.
3. **Relatable body, brain, sleep and dream sensations** are the strongest English topic group: falling-asleep jerk, sleep paralysis, dreams (can't run, can't read), carsickness, blood pooling, smell, sleepiness. That is our Mind & Body family, so the topic family is right.
4. **Small channels break out.** 439x (31K subscribers, 18.8M views), 38x (100K subscribers), 70x (10K), 31x (28K), and a 643-subscriber channel at 1.19M views in a week. Topic, title and hook beat channel size.
5. **A share trigger is named in the video.** "Send it to your friend. You and your friend have the same brain." reached 5.5M views at 38x its channel's usual. People share things that say something about them and their friends.
6. **Hindi trending is everyday Indian objects and infrastructure.** "Why is a tower built by the sea?" (790K views from a 313-subscriber channel), railway gravel, the gap in bridges, the wide rear bike tyre (24 s, 4.8% engagement), why aeroplanes are white, borewells drying up, fighter-jet sonic cloud, why your dog follows you. Pattern: a hidden reason behind something seen every day. Titles end in 😱 or 🤯.
7. **Many top Hindi and Hinglish channels use a 3D or animated inside view** ("Science explained in 3D"). We cannot say from this data that the look drives views: the topic and title are the common factor, the look is not.

## What does not look like a pattern
- Hashtag stuffing, ASMR and loops: high views but under 1% engagement, no repeatable lesson.
- Health-condition videos (fatty liver, dandruff, anaesthesia) trend in Hindi but fall under our no-health-advice rule: skip them.

## Decisions for the content (applied by the daily run; see strategy/learnings.md "5 Dec 2026")
1. Titles: the viewer's own experience as a question ("Why do you ... ?", "Why does X ... ?"), at most 55 characters, the object or sensation in the first 3 words. Hindi: the same shape, one emoji at most.
2. Length: external viral Shorts cluster at 25 to 45 s, but OUR OWN small sample (learnings.md Rule 1, 26 Nov, n=5 at 40 s or less) scored lowest at that length, so the two disagree. Do not change the control rule (40 to 55 s) yet: the curiosity test (rule 25, 25 to 40 s arm) is the controlled comparison on our own channel and decides it after 6 videos.
3. Hook: the first sentence names the sensation or the object ("You jerk awake just as you fall asleep. Why?"). Something changes on screen in the first 2 seconds (the Paper UI hook card does this).
4. Share trigger: the last content scene (before the automatic closing line) or the pinned comment names a person: "Send this to the friend who ...". One per video, never forced.
5. Families, in order of evidence: Mind & Body mechanisms (sleep, dreams, senses, body quirks, concepts only); everyday objects ("hidden reason" for things seen daily, India-first examples for the Hindi block); quick physics tricks (spaghetti, spinning coin). Myth Busters stays the explore slot.
6. Our gap: the top videos give the answer in one breath and move on. Ours add the one-line real mechanism plus the person-level payoff, in both English and natively written Hindi from the same facts.

## Candidate topics from this research (ALL UNVERIFIED until BUILD; check against `python3 -m shorts.niches recent` for repeats)
- Why you jump as you fall asleep (hypnic jerk)
- Why you can't run or read in dreams
- Why you get carsick reading in a car
- Why dry spaghetti breaks into three, never two (Feynman)
- Why a spinning coin speeds up just before it stops (Euler's disk)
- Why bridges have a gap in the middle (expansion joints)
- Why the rear tyre of a bike is wider
- Why aeroplanes are painted white
- Why your dog follows you everywhere
- Why you can hear your own name in a noisy room (a sample plan for this exists: `shorts/examples/paperui_sample_plan.json`)
Each needs two sources per number and a Gap line before it becomes a plan.
