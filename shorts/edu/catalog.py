"""The editorial catalogue. Plain data so the planner, the checker and the skill all read one source of truth."""
from __future__ import annotations

# (id, name, cinematic family, sensitivity, visual treatment, evergreen seed topics, trend-discovery queries)
# sensitivity: "standard" | "sensitive" (health, finance, law, politics, religion: extra verification and a review gate, see check.py)
_D = [
    ("physics", "Science and Physics", "science", "standard", "3D demonstrations of gravity, motion, energy and waves: objects that move under the law being explained, force arrows that draw themselves",
     ["Why a spinning top stays up", "Why heavy and light things fall together", "How a rainbow forms"], ["physics explained", "science experiment explained"]),
    ("space", "Space and Astronomy", "space", "standard", "volumetric space, orbits drawn as the camera travels, true-scale comparisons",
     ["Why the Moon always shows one face", "How a black hole bends light", "Why Mars is red"], ["astronomy news explained", "space discovery"]),
    ("tech_ai", "Technology and Artificial Intelligence", "technology", "standard", "futuristic motion graphics: data flowing through a network, a model learning step by step",
     ["How a neural network learns", "How GPS finds you", "What happens when you tap pay"], ["how ai works", "technology explained"]),
    ("cs", "Computer Science and Programming", "technology", "standard", "animated data structures and algorithms: sorting bars, trees growing, a call stack filling",
     ["How binary search finds anything fast", "What a hash table does", "How a computer adds numbers"], ["programming concept explained", "algorithm explained"]),
    ("maths", "Mathematics and Statistics", "math", "standard", "animated equations and geometry you can see: proofs by moving tiles, graphs drawing in, number lines",
     ["Why the Pythagorean theorem works", "Why the average can mislead", "How probability beats intuition"], ["maths concept visual", "statistics explained"]),
    ("psychology", "Human Psychology and Behaviour", "science", "standard", "animated scenarios and visual analogies: a mind as a room, a bias as a tilted lens",
     ["Why we remember the first and last items", "Why habits are hard to break", "What the bystander effect is"], ["psychology explained", "why do we behave"]),
    ("biology", "Biology and Human Body", "science", "standard", "the body's inside processes animated: blood moving, neurons firing, cells dividing, always as mechanism not advice",
     ["How a neuron fires", "How the heart keeps its rhythm", "How a cell copies DNA"], ["biology explained", "how the body works"]),
    ("medicine", "Medicine and General Health Education", "science", "sensitive", "mechanism diagrams only (how vaccines train the immune system, how an antibiotic works); never diagnosis, dosage or treatment advice",
     ["How vaccines train the immune system", "How antibiotics stop bacteria", "Why fevers happen"], ["health education explained", "how medicine works"]),
    ("history", "History and Ancient Civilizations", "history", "standard", "atmospheric reconstruction: ruins rebuilding, trade routes drawing across a map, timeline travel",
     ["How the pyramids were organised", "How the Silk Road worked", "What the Indus Valley cities were like"], ["history explained", "ancient civilization"]),
    ("geography", "Geography and Countries", "society", "standard", "animated maps and phenomena: plates moving, rivers carving, monsoon winds sweeping (no disputed borders)",
     ["Why deserts form where they do", "How a river delta is built", "Why India has a monsoon"], ["geography explained", "map explained"]),
    ("economics", "Economics and Personal Finance Education", "society", "sensitive", "money-flow visuals: coins moving through a loop, a price bar rising with demand, inflation as a shrinking basket; concepts only, no investment advice",
     ["What inflation does to a basket of goods", "How interest compounds", "Why prices rise when demand jumps"], ["economics explained", "inflation explained"]),
    ("business", "Business and Entrepreneurship", "society", "standard", "systems animated: a supply chain, a business model canvas filling in, unit economics as stacked blocks",
     ["How a supply chain gets a phone to you", "What a startup's runway means", "How a subscription model earns"], ["business model explained", "startup concept"]),
    ("climate", "Environment and Climate", "nature", "standard", "the greenhouse effect and carbon cycle animated: heat arrows trapped, ice receding, the same data shown to scale",
     ["How the greenhouse effect works", "Why oceans store heat", "How a carbon cycle balances"], ["climate science explained", "environment explained"]),
    ("wildlife", "Nature and Wildlife", "nature", "standard", "living landscapes: an animal tied to the system it lives in, food webs drawing themselves",
     ["How a food web connects", "Why birds migrate", "How camouflage works"], ["wildlife explained", "animal behaviour why"]),
    ("engineering", "Engineering and Inventions", "technology", "standard", "cutaway 3D mechanisms: gears, levers, circuits, the invention built part by part",
     ["How a bridge carries weight", "How a gear train changes speed", "How a battery stores energy"], ["engineering explained", "how it was invented"]),
    ("architecture", "Architecture and Construction", "society", "standard", "structures assembling in 3D: loads flowing through an arch, a dome rising, a foundation going down",
     ["How an arch holds itself up", "How skyscrapers resist wind", "How a dome stays up"], ["architecture explained", "how buildings are built"]),
    ("civics", "Politics and Civics (factual, non-partisan)", "society", "sensitive", "institutions as diagrams: how a bill becomes law, how a vote is counted, separation of powers as three linked blocks; no parties, no verdicts",
     ["How a bill becomes a law", "What separation of powers means", "How an election is counted"], ["civics explained", "how government works"]),
    ("philosophy", "Philosophy and Critical Thinking", "science", "standard", "thought experiments staged visually: a trolley, a ship being rebuilt, a logic puzzle resolving; reasoning shown, no preaching",
     ["What the ship of Theseus asks", "What a logical fallacy is", "How to spot a false dilemma"], ["critical thinking explained", "philosophy concept"]),
    ("language", "Language and Communication", "society", "standard", "words and sounds animated: a sentence parsed into blocks, a sound wave shaping a vowel, a word's family tree",
     ["How languages are related", "Why spelling in English is odd", "How a sentence is built"], ["linguistics explained", "language facts why"]),
    ("art_culture", "Art, Music and Culture", "society", "standard", "colour, rhythm and form made visible: a chord as stacked waves, a perspective grid, a brushstroke style compared",
     ["Why some chords sound happy", "How perspective tricks the eye", "What makes a rhythm groove"], ["art explained", "music theory explained"]),
    ("literature", "Literature and Famous Books", "society", "standard", "a story's structure drawn as a shape: the arc of a plot, a book's world as a map; summaries and analysis only, short quoted lines",
     ["What the hero's journey is", "How a plot twist works", "Why classics last"], ["literature explained", "famous book explained"]),
    ("religion_culture", "World Religions and Cultural History (neutral and factual)", "history", "sensitive", "maps and timelines of how traditions spread and what practices are; no ranking, no truth claims, no deity imagery",
     ["How festivals mark the seasons", "How writing was used to keep sacred texts", "How a pilgrimage route developed"], ["world religions history explained", "cultural history"]),
    ("everyday", "Everyday Science and Practical Knowledge", "science", "standard", "kitchen and household objects as demonstrations: why a lid pops, why soap cleans, why ice floats",
     ["Why soap cleans grease", "Why ice floats", "How a pressure cooker works"], ["everyday science why", "life hack science"]),
    ("myths", "Myths, Misconceptions and Fact Checking", "myth", "standard", "split-stage comparison: the belief on one side, the demonstration on the other, a transformation at the reveal (never religion or health claims)",
     ["Do we use only ten percent of the brain", "Does lightning never strike twice", "Do goldfish forget in three seconds"], ["common misconception", "myth busted"]),
    ("future_tech", "Future Technologies and Emerging Discoveries", "technology", "standard", "prototype visuals with a clear label: ESTABLISHED / EXPERIMENTAL / PREDICTION shown on screen; never a prediction stated as fact",
     ["How fusion power aims to work", "What a quantum bit is", "How lab-grown tissue is made"], ["emerging technology", "new discovery science"]),
    ("careers", "Career Guidance and Professional Skills", "society", "standard", "skills and paths drawn as maps: a skill tree, a project's stages, a decision matrix; general skills education, no guarantees",
     ["How to learn a skill faster", "How a project is scoped", "What makes a good presentation"], ["career skills explained", "professional skills"]),
    ("food_science", "Food Science and Nutrition Education", "science", "sensitive", "molecules and heat in the kitchen: what browning is, how yeast makes bubbles, what a calorie measures; no diet or medical advice",
     ["What the Maillard reaction is", "How yeast makes bread rise", "What a calorie measures"], ["food science explained", "cooking science"]),
    ("ocean_earth", "Oceanography and Earth Science", "nature", "standard", "cutaways of the planet: currents drawn as ribbons, plates sliding, a volcano's plumbing, strata as layers",
     ["How ocean currents move heat", "Why earthquakes happen where they do", "How mountains form"], ["oceanography explained", "earth science explained"]),
    ("aviation", "Aviation and Transportation", "technology", "standard", "flow and force visuals: air over a wing, a rail bogie turning, a ship's hull riding; labelled cutaways",
     ["How a wing makes lift", "Why aeroplanes are white", "How a ship floats"], ["aviation explained", "how transport works"]),
    ("law_rights", "Laws, Rights and Civic Awareness", "society", "sensitive", "plain-language process diagrams: how a contract forms, what a right protects, how a court appeal moves; general education, not legal advice, jurisdiction named",
     ["What a contract needs to be valid", "What the right to information means", "How an appeal works"], ["laws explained", "know your rights explained"]),
]
DOMAINS: dict[str, dict] = {
    d[0]: {"id": d[0], "name": d[1], "family": d[2], "sensitivity": d[3], "visual": d[4], "seeds": d[5], "trend_queries": d[6]} for d in _D
}
SENSITIVE = {k for k, v in DOMAINS.items() if v["sensitivity"] == "sensitive"}
# domains that carry WISDOM (how to think, what the past teaches, how to live and work well); the daily mix always has at least one (rule 38, 6 Dec 2026)
WISDOM = {"philosophy", "history", "literature", "psychology", "careers", "art_culture", "business", "economics", "civics", "religion_culture"}
WISDOM_FORMATS = ("lessons_history", "simple_complex", "why_happens", "then_now", "problem_solution")

# format id -> (name, how it is shaped, suggested seconds for a Short, domains it suits or "any")
FORMATS: dict[str, dict] = {f[0]: {"id": f[0], "name": f[1], "shape": f[2], "seconds": f[3], "suits": f[4]} for f in [
    ("how_it_works", "How does it work?", "show the whole, open it up, follow one thing through the mechanism, rebuild it", (40, 55), "any"),
    ("why_happens", "Why does this happen?", "the everyday observation, the common guess, the real cause, one test the viewer can try", (35, 50), "any"),
    ("sixty_sec", "Explained in 60 seconds", "one concept, three beats (what, why, so what), a clock on screen", (55, 60), "any"),
    ("five_things", "Five things you didn't know", "five items that each teach a mechanism, ranked so the best comes last; never a list without a reason", (50, 60), "any"),
    ("myth_reality", "Myth versus reality", "the belief stated in 3 seconds, the demonstration, the mechanism, the verdict with the source", (35, 50), ["myths", "physics", "biology", "everyday", "history", "psychology", "space", "food_science", "geography"]),
    ("history_event", "Historical events explained", "the situation before, the trigger, the chain of consequences, what changed", (50, 60), ["history", "religion_culture", "civics", "economics", "architecture", "engineering", "aviation", "literature", "art_culture"]),
    ("what_if", "What would happen if?", "a clean premise, three escalating consequences by the rules we know, the real-world limit", (40, 55), ["physics", "space", "biology", "climate", "ocean_earth", "tech_ai", "wildlife", "geography", "economics"]),
    ("then_now", "Then versus now", "one thing in two eras side by side, what changed and why, what stayed the same", (40, 55), ["tech_ai", "engineering", "aviation", "architecture", "medicine", "history", "business", "language", "art_culture", "careers"]),
    ("problem_solution", "A problem and its scientific solution", "the problem felt by real people, the failed attempts, the insight, the solution working", (45, 60), ["engineering", "medicine", "climate", "tech_ai", "cs", "food_science", "architecture", "aviation", "ocean_earth", "business"]),
    ("hidden_facts", "Hidden facts behind everyday objects", "an object everyone has, one hidden design reason, the principle behind it", (35, 50), ["everyday", "engineering", "physics", "food_science", "architecture", "aviation", "tech_ai", "biology"]),
    ("visual_experiment", "Visual experiments and demonstrations", "a setup, a prediction, the run, the surprising result, the principle", (35, 55), ["physics", "maths", "everyday", "food_science", "cs", "psychology", "ocean_earth", "climate"]),
    ("compare_two", "Comparing two technologies or concepts", "two things side by side on three honest criteria, when each wins, the one-line rule to choose", (45, 60), ["tech_ai", "cs", "engineering", "economics", "business", "aviation", "medicine", "climate", "law_rights", "civics"]),
    ("simple_complex", "Complex concepts explained simply", "the idea, an analogy the viewer owns, the analogy carrying the mechanism, where the analogy breaks", (45, 60), "any"),
    ("lessons_history", "Lessons from history", "a past case in four beats and one transferable principle, never a moral verdict on people", (50, 60), ["history", "business", "economics", "civics", "religion_culture", "philosophy", "literature", "engineering"]),
    ("future_vs_fact", "Future predictions vs established facts", "split the screen into ESTABLISHED / EXPERIMENTAL / PREDICTION, walk each, never blend them", (45, 60), ["future_tech", "tech_ai", "space", "climate", "medicine", "engineering", "economics", "biology"]),
]}

LEVELS: dict[str, dict] = {
    "beginner": {"audience": "complete beginner", "max_words_per_sentence": 14, "jargon": "none; every new term is shown and explained by an example the first time", "visual_aid": "one object, one change per beat"},
    "enthusiast": {"audience": "general-knowledge enthusiast", "max_words_per_sentence": 18, "jargon": "at most two terms, each explained visually", "visual_aid": "diagram plus a worked example"},
    "intermediate": {"audience": "intermediate learner", "max_words_per_sentence": 20, "jargon": "standard terms allowed once defined; the maths or mechanism is shown, not hand-waved", "visual_aid": "a quantitative demonstration"},
    "advanced": {"audience": "advanced curious viewer", "max_words_per_sentence": 22, "jargon": "technical terms with the reasoning behind them; limits and open questions stated", "visual_aid": "the real model, with its assumptions on screen"},
}

STAGES = ["hook", "question", "concept", "demonstration", "insight", "takeaway"]   # the six-stage teaching structure (spec section D)

CLAIM_KINDS = ["fact", "theory", "hypothesis", "opinion", "prediction"]
CLAIM_STATUS = ["VERIFIED", "PARTIALLY VERIFIED", "UNVERIFIED", "FICTIONAL ASSUMPTION"]
SOURCE_TYPES = ["primary", "official", "university", "publication", "reputable", "other"]
STRONG_SOURCES = {"primary", "official", "university", "publication"}
