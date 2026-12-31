"""Shot list of the full film: one block per narration line. `ink` = noir, `drain` = colour runs into ink. Writes clips_*.json (jobs), clips_job.json (all) and the shots in narration.json."""
import json, re
from pathlib import Path
D = Path(__file__).parent
ST = "Cinematic painted concept art for a serious historical thriller for adults: semi-realistic digital oil painting in motion, visible brush strokes, dramatic lighting, deep shadows, muted earthy colours, epic wide-screen composition, tense and grave mood. Setting: Himalayan foothills of Kumaon, India, 1930s, only tall sal trees, oaks and pines on steep hills."
EN = "Realistic adult human anatomy, normal head size, small natural eyes, weathered serious faces. Not a cartoon, not a children's film, no big eyes, no exaggerated features, no comic expression, no photograph. No text, no border, no blood, no gore."
KID = "Realistic child, natural proportions, thin serious face, warm wool clothes. Not a cartoon, no big eyes. Oil painting, no text, no border."
WILD = "Realistic animals and landscape with natural proportions. Not a cartoon. Oil painting, no text, no border."
MAN = re.compile(r"\b(man|men|villagers?|hunter|officer|official|farmer|porter|mother|crowd|people sit|family|hand|fingers|finger|boot|knee)\b")


def end(pic, who):
    """The closing sentence names only what is in the picture: "weathered adult faces" once grew a man's face out of a still life and made two boys old."""
    p = pic.replace("No people", "").replace("no people", "")
    if "B" in who: return KID
    if set(who) & set("FHSIW") or MAN.search(p): return EN
    return KID if "B" in who or "boy" in p or "brothers" in p else WILD


C = {
"T": "One single tiger with one head, realistic anatomy: a massive scarred male Bengal tiger, deep orange coat, black stripes, cold amber eyes, short natural cheek fur, no mane.",
"Z": "One single tiger with one head, fast asleep, both eyes shut tight, head lying on the ground: a big male Bengal tiger, deep orange coat, black stripes, realistic anatomy.",
"F": "The farmer: a gaunt Kumaoni hill farmer of about forty-five, dark sun-beaten skin, deep wrinkles, grey-black stubble and moustache, worn off-white turban, patched brown wool coat over a long cream kurta.",
"H": "The hunter: a lean man of about sixty, sun-worn lined face, grey hair, khaki shirt, sweat-stained wide-brim felt hat.",
"S": "The porter: a wiry old Kumaoni hill man, lined dark face, short grey beard, dark cap, rough grey blanket over his shoulders.",
"I": "The officer: a tall broad man of about forty-five, trimmed brown moustache, sun helmet, khaki jacket.",
"W": "The mother: a thin Kumaoni widow of about forty, lined face, faded grey-white shawl over her head, plain dark skirt.",
"B": "The boy: a thin serious Kumaoni hill boy, short black hair, rough brown wool coat, loose cream trousers, bare feet.",
"G": "One tigress with one head, slim, deep orange coat, realistic anatomy.",
}
SHOTS = """
L01
001b | Low close shot along a forest floor covered with dry brown leaves, small patches of warm sun moving over them; behind the leaves only the slowly breathing striped orange flank of a sleeping tiger in deep shade. |
002b | Wide side view, still hot afternoon: a thick old fig tree with a lattice trunk leans far over a steep slope, and on the ground in its deep shade one tiger sleeps on its side. | Z
L02
003b | Moonlit blue night, medium shot: a weary forest official in a khaki uniform and turban sits on a wooden platform in the crown of a big oak tree, a lantern beside him, staring down into the dark. |
004b | Moonlit blue night, clearly visible: one tiger walks slowly out of tall dark grass at the edge of an oak forest into a moonlit clearing. | T
L03
005b | Slow downward camera tilt along the trunk of a leaning old fig tree in afternoon shade. First the hunter sits still in the fork of the trunk with a long rifle, looking down; then on the ground directly below him one tiger sleeps. | H Z
006c | Extreme close-up filling the whole frame: the head of one tiger asleep on dry leaves, chin on the ground, nostrils moving with slow breath, a small fly walking across its cheek. | Z
L04
007b | Epic high view in the morning: a white foaming mountain river joins a broad green river between steep hills covered with oak and pine, mist rising, slow forward glide. |
008b | Dawn, wide shot: a very small village of ten stone houses with slate roofs on a river terrace, thin blue smoke rising from the hearths, steep pine and oak hills behind. |
L05
09 | Cold misty winter morning, wide tracking shot from the side. The farmer walks behind exactly two lean brown bullocks on a narrow forest path, a long wooden plough across his shoulders. | F
010b | Cold misty morning, medium shot from the front in a leafless oak forest: the farmer walks towards the viewer, a heavy wooden plough on his shoulders, a cloth bag on his back, breath steaming. | F
L06
011b | Misty morning in an oak forest, close side shot: exactly two brown bullocks stop dead on a narrow path, heads up, ears forward, nostrils wide, breath steaming. |
12 | Misty morning light: tall yellow grass parts beside a forest path and one tiger steps out onto the path, head low, shoulders rolling, staring at the viewer. | T
L07
013b | Low morning sun and dust among oak trees, medium close shot of one man alone: the farmer shouts with wide open mouth and swings a long stick over his head. | F
014c | Low morning sun and dust. Exactly one man and one tiger face each other across an empty forest path. On the left the farmer raises a long stick with both hands and shouts. On the right one tiger crouches flat to the ground facing him, ears back, snarling. | F T
015c | Golden dust, seen from behind: a pair of brown bullocks, two animals side by side, gallops away along a forest path towards distant stone houses. |
L08
016b | Fast tracking shot, the camera races alongside: one tiger sprints from right to left between oak trunks, legs stretching and gathering under its body, leaves and dust flying, the background blurred by speed. | T | drain
017b | Dynamic side view in an oak forest, everything moves from right to left. The farmer runs away towards the left edge, looking back in terror, a big wooden plough falling from his shoulders behind his back. From the right one tiger is in mid-leap behind him, front paws reaching for the falling plough. | F T | ink
18 | Close dynamic shot: one tiger pounces on a big wooden plough lying across a forest path, claws and teeth in the wood, splinters flying, no person. | T | ink
019b | Late afternoon: the farmer, exhausted and bent, holds his bandaged arm with the other hand and staggers alone between the first stone houses of a mountain village, pine hills behind. | F
L09
020b | Warm late afternoon, wide side view in an oak forest: two old hill men climb a steep stony path one behind the other, the first bent low under a big sack on his back. | S
021b | Close shot in a shaded thicket of oak leaves: the face of one tiger half hidden by leaves, its amber eyes slowly follow something from left to right. | T
134b | Late afternoon, seen from behind: one hill man with a big sack on his back and one hill man with a bundle, only these two, climb away from the viewer along a steep narrow path into dark oak forest. |
L10
22 | Dynamic side view on a steep forest path, late light: one tiger has clamped its jaws on a big sack and pulls it backwards to the right; on the left the porter has let go of the sack and falls back against the slope, unhurt. | S T
023b | Wide side view on a steep oak hillside, late light: one tiger trots downhill from left to right with a big torn cloth sack hanging from its jaws, brown crumbs falling from it. | T
24 | Evening, medium shot: the porter sits on a rock, breathing hard, slowly looks at his own empty hands, then down the dark slope. | S
L11
025b | Dusk, still life on a dark forest floor of oak leaves, slow push-in: a broken wooden plough beam and an empty torn cloth sack lie side by side. |
026b | Blazing white noon: a steep dry grass slope shimmers with heat below a dark oak forest, slow drift, grass heads trembling. |
L12
027b | Bright hot morning, wide high view: a large mountain village of solid stone houses with slate roofs and terraced fields on a high ridge, pine and oak forest around it, a thin silver river far below. |
28 | Bright morning: seven hill men in turbans sit talking on an open grassy slope while a herd of brown and white cattle grazes around them, dark forest edge behind. |
029b | The back of a teenage hill boy in a brown wool coat, holding a stick, walking away from the viewer over open grass towards a dark oak forest where three cows wander, bright morning. |
L13
030b | Hot white noon, medium shot: three bearded hill men in turbans lie asleep on the grass in the shade of a big oak, one with his turban cloth over his eyes, a herding stick beside him. |
031b | Hot afternoon, low wide shot: long shadows of oak trees creep across an empty grassy slope towards a dark forest edge, grass moving in slow wind. | | drain
L14
032b | Afternoon at the edge of an oak forest, medium shot: one small reddish brown barking deer stands stiff between tree trunks, head up, mouth open, calling in alarm. |
033b | Late afternoon, medium shot on a grassy slope below an oak forest: four hill men in turbans scramble to their feet, startled from sleep, looking around for their cattle. |
034b | The back of a teenage hill boy in a brown wool coat, walking away from the viewer into a dark wall of oak forest, branches closing behind him, late afternoon. | | drain
L15
035b | Wide shot, dust: a herd of brown and white cattle bursts out of a dark oak forest and gallops down a stony slope in panic towards the viewer. | | ink
036b | Fast tracking shot from the side, dust: one tiger races down a stony slope out of a dark oak forest in great bounding leaps, all four paws off the ground. | T | ink
37 | Late afternoon: the mother pushes through a crowd of villagers on high ground, one hand raised, her face full of fear, calling out. | W
L16
038b | The back of a thin hill woman with a grey shawl over her head, walking away from the viewer alone into a dark dense oak forest, low light between the trunks. | | ink
39 | Dark forest, medium shot from the side: the mother kneels on the forest floor in a single shaft of light, head bowed, shawl over her face, only leaves around her. | W | ink
040b | Night, slow drift: one stone house with a slate roof on a mountain ridge under pines, one small oil lamp burning in its open doorway, a herding stick leaning on the wall. | | ink
L17
133 | Evening firelight, medium shot: hill villagers sit around the hunter in a stone courtyard, an old man tells him something with his hands, the hunter listens gravely. | H
041b | Dusty oak forest light, powerful low view: five brown and white hill cattle with short horns charge forward shoulder to shoulder, heads lowered, dust exploding under their hooves. |
042b | Dusty oak forest light, side view: one tiger backs away step by step to the right, body low, ears flat, teeth bared in a snarl, dry leaves flying under its paws. | T
L18
043b | Bright afternoon, wide high shot: a harvested field of golden stubble on a mountainside, two small boys in brown wool coats sit close together in the very middle, a few cows around them, dark bushes at the far edge, pine hills behind. |
044c | Bright afternoon, medium shot: two hill brothers in brown wool coats sit side by side on golden stubble, watching the bushes, serious. The tall older boy wears a small round red woollen cap without a brim; the small younger boy is bareheaded. |
131 | Bright afternoon, wide side view: a dark fringe of bushes at the edge of a golden stubble field, a steep forested mountain rising straight behind it, one cow grazing slowly towards the bushes. |
L19
045b | The backs of two small hill boys in brown wool coats and cream trousers, walking away from the viewer close together over golden stubble towards dark bushes, the taller one in front in a red cap, low afternoon sun. | | drain
46 | Close shot of dark bushes at a field's edge: the leaves tremble, and two cold amber eyes of a tiger open in the shadow between them. | T | ink
47 | The back of a small hill boy in a brown wool coat, standing completely alone in a large empty stubble field, wind bending the dark bushes ahead of him, wide shot. | | ink
L20
48 | Dusk: a small hill boy runs down a stony path between terraces towards a village, mouth open, crying out. | B
049c | The backs of eight hill men walking away from the viewer in single file up a narrow path into a dark wooded ravine at nightfall, two of them holding burning torches high, orange light on the tree trunks. |
50 | Grey morning, slow push-in: a small red cloth cap lies on brown leaves among stones in a forest ravine, nothing else. | | ink
L21
51 | Blazing hot day, wide shot: the hunter and the officer climb with their hands along a sheer rock cliff above a fast green river. | H I
052b | Hot day, close shot on a sheer rock cliff above a fast green river: a man's hand in a khaki sleeve grips a wet rock edge, small stones break off and fall into the water. |
53 | Hot golden light, medium shot: the hunter and the officer stand on a river rock and look up at a dark forested mountain. | H I
L22
054b | Evening light at the edge of a dark oak forest: a hill man in a turban ties one young black water buffalo to a wooden stake with a rope, glancing nervously at the trees. |
55 | Early morning, low close shot: the hunter crouches and studies one large tiger paw print pressed in wet sand. | H
056b | Early morning mist, close low shot: a wooden stake in trampled grass with a torn rope end hanging from it, slow push-in, dark forest behind. |
L23
057c | Morning beside a muddy pool, medium shot: the hunter crouches at the water's edge and touches the wet mud with his fingertips, two hill men in turbans stand behind him looking down at the ground. | H
58 | Morning in a village yard: an old villager with a white beard speaks gravely and points at his own tooth while the hunter listens. | H
59 | Dark cave-like shade, close-up: the face of one tiger, it slowly opens its mouth in a yawn, showing long teeth, one lower fang short and broken. | T
L24
60 | Bright noon, wide shot: one lonely round dark-leaved tree on top of a bare rocky knoll, dense forest all around below it. |
061b | Noon, medium shot up into a round leafy tree: a hill man in a turban sits high on a branch among dense leaves and carefully bends a small twig until it snaps. |
62 | Shade under bushes, close shot: one tiger lies flat and motionless, only its amber eyes move upward, watching. | T
L25
63 | Red dusk, wide shot: the last red light fades from a line of dark mountains across a silver river. |
64 | Deep blue dusk, clearly visible: the hunter sits motionless on a branch among leaves, rifle resting on a branch in front of him, listening. | H
65 | Blue dusk: one tiger walks slowly out of dark forest across a muddy pool, its reflection moving in the water. | T
L26
066b | Moonlit blue night, clearly visible, view down from a branch through leaves: one tiger stands alone in the open below, head raised, staring straight up. | T
67 | Moonlit blue night: a large sambar deer with antlers stands on a dark hillside, head up, one foreleg raised, calling in alarm. |
68 | Moonlit blue night, seen from behind: one tiger walks away uphill between tree trunks and dissolves into darkness. | T
L27
69 | Midnight, wide shot: bright moon over a silent forested valley, silver mist lying between the hills, nothing moves. |
70 | Moonlit night, soft silver light: a small herd of spotted deer lies resting in tall grass, ears relaxed, eyes half closed. |
71 | Moonlit night under a rock ledge: one tiger sleeps curled on its side, breathing slowly. | Z
72 | First grey light of dawn: the hunter, stiff and tired, climbs down from a lonely tree and rubs his neck. | H
L28
73 | Morning, wide shot: the hunter walks up a deep ravine full of boulders with a rifle, four hill men following far behind him. | H
74 | Dim green light, slow forward glide through a ravine that narrows between two steep rock walls, dense bushes closing the end. |
75 | Dim green light, close shot: dense dark bushes at the end of a narrow ravine shake, and behind the leaves one tiger's snarling face is half visible. | T
L29
76 | Dim green light, medium shot: the hunter walks slowly backwards down a rocky ravine, rifle held ready, eyes fixed ahead, not running. | H
077b | The back of an old hunter in a khaki shirt and wide-brim hat fills the left of the frame as he steps slowly backwards down a rocky ravine towards the viewer, rifle pointed ahead at dark shaking bushes, dim green light. | | reverse
L30
78 | Bright forest light, wide side view: the hunter and three hill men sit in a row at the edge of a steep bank and look across a ravine. | H
79 | Dappled light, across a ravine: a slope covered with brown dry leaves, two round tiger ears move slightly behind a small bush. | T
080b | Dappled light, side view: the hunter kneels with the rifle at his shoulder, aims to the right and fires once, a flash and white smoke burst from the barrel, his shoulder jerks back. | H
81 | Dappled light, dynamic side view: one tiger springs straight up into the air above a leaf-covered slope, dry leaves and dust exploding under it. | T
L31
82 | Dappled light: one tiger struggles free from a tangle of thick hanging creepers on a forest slope. | T
083b | Dappled light, seen from behind: one tiger bounds away from the viewer uphill between big tree trunks, growing smaller until the forest hides it, leaves flying. | T
084b | Close-up, dappled light: a few long orange and white animal hairs caught on a freshly splintered grey rock tremble in the breeze, torn creeper leaves around. |
L32
85 | Very hot afternoon, forest of tall straight sal trunks with a floor of dry leaves: the hunter sits on a small platform high in a tree and wipes his neck. | H
86 | Hot afternoon: a small stone rolls and bounces down a steep dry hillside, a little dust, no animals. |
87 | Hot afternoon, wide shot: one adult tigress walks down a forest slope and behind her walk exactly two small tiger cubs in a line. | G
L33
088b | Low shot at ground level, golden light: two small tiger cubs, side by side and nearly the same size, walk carefully over big dry leaves towards the viewer, placing their paws slowly. |
089b | Golden light, wide side view: one adult tigress stands completely still with all four paws on the ground, head turned, listening; right behind her tail two very small tiger cubs stand frozen like statues. | G
132 | Golden light, close shot: a big soft striped paw of a tigress is set down slowly and silently on dry leaves, then a second, tiny paw steps into the same place. |
L34
90 | Golden light: one tigress lies down on flat ground among dry leaves and looks calmly ahead. | G
91 | Golden light, wide shot: exactly two small tiger cubs search with lowered heads around a large heap of dry leaves in a forest. |
092b | Golden light, close low shot: two tiny fluffy tiger cubs with round ears sniff at a big heap of dry leaves, a cloud of small dark flies buzzing above it. |
L35
93 | Golden light, close shot through leaves: the hunter high in a tree has lowered his rifle and watches quietly, his lined face softened. | H
94 | Evening, wide shot from behind: one tigress and exactly two small cubs wade through a shallow shining river towards dark hills. | G
L36
95 | Early morning: a breathless hill man with a folded letter runs into a camp of white canvas tents beside a river. |
96 | Dawn mist, side view: one tiger strides down a steep forest slope, a heavy dark shape dragging beside it half hidden by ferns. | T
L37
97 | Hot noon, wide shot: the hunter and the officer climb over huge fallen trees and boulders down a dark overgrown valley. | H I
098b | Hot noon, medium shot: the hunter wades chest-deep through tall green stinging nettles, holding his old wooden double-barrelled rifle high above his head with both hands. | H
099b | Shaded hollow on a steep wooded slope, slow push-in: a low dense dark-leaved tree with a wide round crown hangs over a small sunken place filled with flattened ferns and dead leaves, still air. |
L38
100 | Afternoon shade, wide shot, slow tilt up: a strange old fig tree with a lattice of roots for a trunk leans far out over a steep grassy slope, no people. |
101 | Afternoon: two hill men high in a tree shake its branches hard, leaves rain down, the officer stands below. | I
102 | Afternoon shade: the hunter climbs silently onto the leaning lattice trunk of an old fig tree, rifle slung on his back. | H
L39
103b | Afternoon, high view down through leaves: two hill men in turbans and an officer in a sun helmet walk away along a forest path between oaks, seen from behind, growing smaller. |
104 | Afternoon: one red-faced brown monkey on a high branch across a valley screams a warning, mouth wide, staring down. |
105b | Close-up, afternoon shade: the hunter sits pressed against a thick grey tree trunk, holding his breath, and turns only his eyes slowly to the side. | H
L40
106 | Afternoon, through a lattice of dark roots in the foreground: far down the slope one tiger stands in tall grass and looks up. | T
107 | Afternoon side light, low side view: one tiger creeps up a steep slope with its belly to the ground, every muscle tight, placing one paw silently. | T
108 | Afternoon shade: one tiger springs up over the edge of a bank onto flat ground covered with dry leaves. | T
109 | Afternoon shade, side view: under a leaning tree one tiger slowly lowers its body and lies down on dry leaves. | Z
L41
110 | Close-up in soft shade: one tiger lies with its chin on the ground, sleepy, blinks slowly, flies circle, then its eyes close and stay shut. | T
111 | High view straight down through a lattice of dark roots: far below one tiger sleeps on its side on dry leaves. | Z
L42
112b | Afternoon shade, medium close shot: the hunter sits in the fork of an old tree and peers down through a gap between thick tangled branches, his rifle barrel caught among them, and slowly draws it back. | H
113b | Afternoon shade, medium shot: the hunter, sitting in the fork of an old tree on a bed of dry leaves, begins to rise, then freezes halfway, jaw clenched, listening. | H
114 | Late afternoon, wide shot: long golden light creeps up a wooded valley wall, shadow filling the valley below. |
L43
115 | Close-up, very slow push-in, low warm light: the hunter closes his eyes for a moment, deep lines in his face, then opens them. | H
116 | Low warm light, slow push-in: a small round red woollen cap without a brim hangs on a wooden peg beside a dark doorway of a stone house. |
117 | Night, clearly visible warm firelight: five villagers with grave faces, men in turbans and a woman in a shawl, sit close around a small fire in a stone courtyard, listening into the dark. |
L44
118 | Afternoon shade, side view, no rifle fired: the hunter leans far out from the leaning lattice trunk with both hands on his rifle, the barrel pointing down behind him. | H
119b | Extreme close-up in warm low light: the hunter's face pressed beside his rifle stock, a drop of sweat runs down his temple, he looks sharply downwards and holds his breath. | H
120 | Close-up in warm shade: the sleeping face of one tiger, breath moving a dry leaf in front of its nose. | Z
L45
121 | Wide shot, late afternoon: a flock of dark birds bursts out of the treetops above a forested valley. |
122 | Late afternoon, wide shot: a silent forested valley, drifting gunsmoke thinning in golden light between the trees, no people, no animals. |
L46
123 | Fresh clear morning: more than a hundred hill men and boys climb down a wooded slope towards a big leaning fig tree. |
124 | Morning light, close shot: the hunter crouches and looks down thoughtfully at three small lead pellets in his open palm. | H
L47
125 | Morning light, slow push-in: a small hill boy of ten stands completely still in a crowd of grown men, looking down at something out of frame, his face quiet. | B
126b | Morning light, medium shot: an old bearded villager stands behind a small standing boy in a brown wool coat and lays one hand gently on his shoulder, both looking down quietly. |
L48
127 | Warm night: a small hill village glows with hearth fires, doors stand open, warm light falls on the stone lanes. |
128 | Warm night: a family of Kumaoni villagers sits in an open doorway beside a hearth fire, an old man smiles faintly. |
129c | Moonlit blue night, clearly visible, wide shot: two tiny tiger cubs walk side by side in front along a sandy river bank, clearly apart from each other, and one adult tigress walks a few steps behind them, watching over both. | G
130 | Moonlit blue night, slow rise: a tigress stands on a river rock and looks across the water at distant village lights, then turns away into the forest. | G
"""


def build():
    out, lines, cur = [], {}, None
    for r in SHOTS.strip().splitlines():
        if r.startswith("L"):
            cur = r.strip(); lines[cur] = []; continue
        n, pic, who, *fx = [x.strip() for x in r.split("|")] + ([""] if r.count("|") < 2 else [])
        who = who.split(); i = re.sub(r"\d+", lambda m: f"{int(m[0]):03d}", n); lines[cur].append(i)
        dress = ["The hill men wear worn wool coats, long cream shirts, loose cream trousers and turbans."] if re.search(r"hill m[ae]n|villagers|crowd", pic) else []
        out.append({"name": f"ChukaF_{i}", "prompt": " ".join([ST, pic, *dress, *(C[w] for w in who), end(pic, who)]), "seconds": 8, "cat": "T" in who or "Z" in who or "G" in who or "tiger cubs" in pic, "fx": fx[0] if fx else ""})
    return out, lines


if __name__ == "__main__":
    P, lines = build()
    J = lambda ps: json.dumps({"title": "Chuka film", "kind": "t2v", "ratio": "16:9", "enhance": False, "prompts": [{k: p[k] for k in ("name", "prompt", "seconds")} for p in ps]}, ensure_ascii=False, indent=1)
    (D / "clips_job.json").write_text(J(P))
    k = 22
    S = sorted(P, key=lambda p: p["name"])
    for j in range(6):
        (D / f"clips_{j + 1}.json").write_text(J(S[j * k:(j + 1) * k if j < 5 else None]))
    import sys                                          # make_clips.py r1 001b 002b ... writes one more job file with just those clips
    if len(sys.argv) > 2: (D / f"clips_{sys.argv[1]}.json").write_text(J([p for p in P if p["name"][7:] in sys.argv[2:]]))
    N = json.loads((D / "narration.json").read_text())
    for l in N["lines"]: l["shots"] = lines[l["id"]]
    (D / "narration.json").write_text(json.dumps(N, ensure_ascii=False, indent=1))
    print(len(P), "clips", sum(p["cat"] for p in P), "with a big cat;", [p["name"][-3:] + ":" + p["fx"] for p in P if p["fx"]], max(len(p["prompt"]) for p in P))
