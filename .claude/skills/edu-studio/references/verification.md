# Verification standard (spec C)
- Source order: primary (the paper, the dataset, the statute, the original text) > official institution (NASA, WHO, a ministry, a national archive) > university or textbook publisher > peer-reviewed publication review > reputable educational reference (encyclopaedia) > other. `check.py` requires one of the first four for every fact or theory.
- Two independent sources per fact (different publishers). A source you could not open is not a source: say so, mark the claim UNVERIFIED and leave it out.
- Every source carries its URL and the date you accessed it; the plan carries `research_date`; over 30 days old = re-verify.
- Kinds: fact (settled, measured), theory (a tested explanatory framework), hypothesis (proposed, not established), opinion (attribute it), prediction (worded as one).
- Sensitive domains add `extra_verification.notes` (what was double-checked and how); law names the jurisdiction; health and food say it is general education; economics gives concepts, never buy/sell advice; civics stays non-partisan.
- Numbers: never estimate a statistic. If the API or source did not give it, it is NOT PUBLICLY VERIFIABLE.
- Network note (6 Dec 2026): from the cloud sandbox some hosts (for example mathcs.clarku.edu, britannica.com) do not resolve. A claim whose sources cannot be opened stays UNVERIFIED until a reachable source is found or the owner allows the host (`read_documentation environment.network`).
