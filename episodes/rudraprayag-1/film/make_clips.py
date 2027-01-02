"""Shot list of the Rudraprayag film, part 1: one block per narration line (`id | picture | who | fx`). Writes clips_1..n.json (jobs of 22), clips_job.json (all) and the shots in narration.json.
make_clips.py r1 001b 002b ... writes one more job with just those clips."""
import json, re, sys
from pathlib import Path
D = Path(__file__).parent; PRE = "Rudra1F_"
ST = "Cinematic painted concept art for a serious historical thriller for adults: semi-realistic digital oil painting in motion, visible brush strokes, dramatic lighting, deep shadows, muted earthy colours, epic wide-screen composition, tense and grave mood."
OUTSIDE = "Setting: the Garhwal Himalayas in India, 1925."
HALL = "Setting: inside a warm wooden theatre bar in a hill town, 1925."
INSIDE = "Setting: inside an old stone mountain house with plaster walls and a low wooden ceiling, 1925."
EN = "Realistic adult human anatomy, normal head size, small natural eyes, weathered serious faces, eyes on what they are doing, nobody looks at the viewer. Not a cartoon, not a children's film, no big eyes, no exaggerated features, no comic expression, no photograph. No text, no border, no blood, no gore."
YOU = "Realistic human anatomy, natural proportions, small natural eyes, serious faces, nobody looks at the viewer. Everyone fully dressed in long thick winter wool clothes. Not a cartoon, no big eyes, no comic expression. Oil painting, no text, no border, no blood."
WILD = "Realistic animals and landscape with natural proportions. Not a cartoon. Oil painting, no text, no border, no blood."
MAN = re.compile(r"\b(man|men|woman|women|villagers?|hunter|official|crowd|hand|officers?|sadhu|pilgrims?|trader|shopkeeper|landowner|walkers|figure)\b")


def end(pic, who):
    if "Z" in who: return "Realistic anatomy and natural proportions. Not a cartoon. Oil painting, no text, no border, no blood."   # plain: a second sentence about people or the leopard makes the model draw them twice
    """The closing sentence names only what is in the picture."""
    if "D" in who or re.search(r"\b(youth|boy|girls)\b", pic): return YOU
    return EN if set(who) & set("HMSR") or MAN.search(pic) else WILD


C = {
"L": "One single leopard with one head, realistic anatomy: a very large old male leopard, pale straw-yellow coat with black rosettes, heavy shoulders, long tail, scarred muzzle, cold pale eyes.",
"H": "The hunter: a lean fair-skinned British man of fifty, lined face, clean-shaven, short greying brown hair, khaki shirt, khaki shorts, sweat-stained wide-brim felt hat.",
"M": "Madho Singh: a sturdy Garhwali hill man of forty, lined brown face, black moustache, round black wool cap, grey-brown wool coat, loose cream trousers.",
"S": "The sadhu: a tall lean Indian holy man of about forty, long dark beard, long matted hair, a plain faded orange robe down to his ankles, a wooden staff.",
"R": "The old trader: a rugged Indian hill man of seventy, white beard, deeply lined brown face, grey wool cloak, round wool cap, long staff.",
}
GUN = "His gun is a plain antique wooden rifle of the year 1900, a smooth empty barrel."   # naming a scope or sights draws one
FAR = " The camera stays far away and does not move, the whole body is small in the picture."
SHOTS = """
L01
001b | Night, cold moonlight, very wide side view: a long narrow suspension bridge hangs high above a foaming white river between black cliffs, and one leopard, small against the huge bridge, walks slowly across its planks. | L
002 | Dusk, wide high shot: a small mountain village of stone houses, one after another the lamps go out and the doors close, a dark ridge above it. |
003 | Night, moonlight, wide shot: one leopard stands on the slate roof of a stone house, its dark outline against a huge pale moon, tail swaying slowly. | L
L02
004b | Black night in a storm, dark blue picture, rain pours down in streaks and lightning flashes: a round straw stack in a low bare tree, a man in a khaki coat and wide-brim hat sits hunched on top, and on the ground close under him one leopard crouches in the dry loose straw. @@ | L
005 | Stormy night, blue light, medium side shot: the hunter sits waist-deep in wet straw high on a straw stack, soaked by rain, a rifle across his knees, looking down. | H
L03
006b | Night, dark picture, low side shot from inside the hollow space under a straw stack: one leopard lies in dry yellow straw, half in black shadow, lifts its head and listens, rain falls like a curtain behind it. | L
T
007 | Epic high view at blue dawn, slow forward glide over a deep gorge where two mountain rivers meet, one green and one grey, mist between the cliffs, tiny houses on the slope. |
L04
008 | Grey cold morning, wide shot: a silent mountain village of stone houses in mist, doors standing open, no smoke, dry leaves blowing over the empty stone lane. |
009 | Grey evening, wide shot: a long slow line of hill men walks down a steep mountain path towards a river far below, heads bowed, one carries a burning torch. @@ |
010 | Evening, wide shot: thin smoke rises from small fires on the stony bank of a wide grey river between dark mountains, seen from far above. |
L05
011 | Foggy dusk, wide shot: one leopard steps out of dark bushes at the foot of a high cliff, sniffs the air and walks into the mist. | L
012b | Early morning, medium side shot: one leopard lies flat on a high rock ledge in the foreground, seen from behind, and looks down at a small village of stone houses with smoking roofs far below. | L
L06
013 | Red sunset, wide shot: hill men and women with bundles of grass hurry down a steep path towards a village, looking back over their shoulders, long shadows. |
014c | Dusk, wide shot along an empty stone village lane: heavy carved wooden doors in white stone houses swing shut one after another, last red light on the walls, thin smoke from the slate roofs. |
015 | Night, wide shot of a low open grass-roofed shelter beside a mountain road: about twenty Indian pilgrims in thick shawls sit huddled close together in the light of one small lamp, wide awake. |
L07
016 | Night, wide shot of a narrow stone lane in moonlight: one leopard walks along the closed doors of stone houses, stops at one door and lowers its head to it. | L | drain
017 | Night, wide shot inside a dark room: two bearded hill men wrapped in blankets sit side by side on the floor against the wall, a tall brass hookah pipe between them, red glow of charcoal on their faces. | | drain
L08
018b | Night, medium side shot inside a dark room: two bearded hill men sit close side by side on the floor under blankets, one passes the long hose of a brass hookah to the other, smoke curls in the red glow of charcoal. | | drain
019d | Night, close low shot inside a dark room with a plank floor and a plaster wall: a brass hookah pipe lies on its side on the boards, red glowing charcoal has rolled out of it, thin smoke rises in the dark. | Z | drain
020b | Night, medium side shot inside a dark room: one single hill man with a black beard kneels alone on the floor and sweeps glowing red embers together with his hand, an empty rumpled blanket lies beside him. | | drain
L09
021 | Night, wide shot from inside a black room towards the open door: in the bright doorway stands the dark outline of one leopard against a huge low moon, its head turned back into the room. | L | ink
022b | Night, dark blue picture, moonlight, medium wide shot at the corner of a stone house: one leopard walks away from the viewer down a narrow stone lane, an open door and a dropped blanket beside it. | L | ink
L10
023 | Morning light, medium shot on a stone terrace: a bearded hill man in a wool coat sits on a low wall and speaks with his eyes on the ground, the hunter sits beside him and listens. | H
024b | Night, medium side shot inside a dark room: one single hill man with a black beard leans his whole back against a shut wooden door, breathing hard, thin moonlight through the cracks between the boards. |
L11
025d | Dusk, wide shot of a small stone hut on a green mountain slope: a flock of white and brown goats trots in through its low dark doorway, and one slim Indian boy in a long brown shawl and long trousers drives them from behind with a stick. | Z
026d | Night, medium side shot inside a small stone stable in warm lamplight: one slim Indian boy in a long brown shawl and long trousers kneels alone on the straw floor and rolls a heavy round stone against a shut wooden door, two white goats lie behind him. | Z
147 | Deep night, dark picture, wide shot inside a low stone stable: a hill boy of fourteen in a long brown wool coat sleeps on straw in a corner behind a low fence of sticks, goats resting around him, moonlight through a crack in the door. |
L12
027b | Night, dark blue picture, moonlight, medium side shot at a stone wall: one leopard stands upright on its hind legs against a closed old wooden door and drags its front claws down the boards. | L | ink
028b | Early morning light, close medium shot of an old grey wooden stable door in a stone wall: it stands half open, four long deep claw scratches run down the boards, straw lies on the threshold. |
029 | Sunrise, wide shot: a flock of white and brown goats walks unharmed out of an open stable door into an empty village lane. |
L13
030 | Morning sun, wide shot beside a mountain road: an old bearded trader in a grey cloak and the hunter sit on two rocks facing each other, a big flock of sheep resting behind a thorn fence. | R H
031 | Morning, medium shot: the old trader leans on his staff, shakes his head slowly and points up to the dark forest. | R
032 | Foggy night, wide shot: a tall pale shape moves between black pine trunks, slowly it becomes one leopard walking out of the fog. | L
L14
033 | Day, wide shot in front of a stone office: a British official in a pale suit stands on the steps, a crowd of hill men with old rifles and shotguns waits before him. |
034 | Dusk, wide shot: a big wooden box trap with a raised heavy door stands on a forest path, a goat tied inside, two hill men walk quickly away from it. |
035 | Night, moonlight, wide shot: one leopard walks calmly in a circle around a big wooden box trap and then goes on along the path. | L
L15
036 | Late evening, wide shot from the side: a long suspension bridge over a roaring river gorge, a tall stone tower at each end, on top of each tower sits one small figure of a man with a rifle. |
037 | Night, moonlight, medium side shot on top of a stone tower: a young British officer in a khaki coat leans on the parapet with his rifle, tired, looking down at the empty bridge. |
L16
038 | Moonlit night, high wide shot from above: one leopard walks out of a stone archway onto the planks of a long suspension bridge. | L
039b | Night, dark blue picture, side view at the level of the deck: one leopard runs at full speed across the wooden planks of a suspension bridge, its paws on the planks, small sparks and splinters fly up behind it, a muzzle flash from a stone tower behind. | L
040b | Grey morning, medium wide shot on a wooden suspension bridge: five hill men kneel and bend over the planks and look at something on the wood, one points along the bridge, white river far below. |
L17
041 | Night, low side shot: one leopard limps up a rocky slope above a river and stops to lick its left hind paw. | L
042f | Early morning, low side view: the hind legs of one leopard stand on a grey rock above a river, the left hind paw lifted a little off the stone, then the leopard limps away over the rocks. | L
L18
043 | Day, wide shot: hill men pile thorn bushes and heavy rocks over the dark mouth of a cave in a cliff. |
044 | Bright day, high wide shot: a crowd of hundreds of hill men fills a rocky slope before a blocked cave mouth, all looking at it. |
045 | Bright day, medium shot before a blocked cave mouth: a stout richly dressed Indian landowner with a big moustache, a fine coat and a red turban waves his hand and laughs with scorn at the crowd. |
L19
046d | Bright day, wide side shot of a rocky green hillside: an old leopard runs at full speed down the slope away from a dark cave mouth, all four paws off the ground, dust and dry thorn twigs fly up behind it. | Z
047 | Bright day, high wide shot from above: one leopard races straight through a huge crowd of hill men who jump aside to both sides and leave an open path. | L
L20
048 | Evening, torchlight, wide shot in a village square: an angry crowd of hill men with sticks and torches surrounds a lone calm sadhu in an orange robe. | S
049b | Evening, torchlight, medium wide shot: a British official in a pale suit and white sun helmet stands with raised open hand before a row of angry hill men with sticks, behind him a calm bearded man in an orange robe waits. |
142 | Deep night, dark picture, torchlight, medium wide shot: a hill man with a grey beard in the front of an angry crowd shouts and shakes his stick, torches burning behind him. |
L21
050 | Deep night, dark picture, wide shot: the sadhu sits cross-legged before a small hut, two Indian policemen in khaki with long guns stand beside him, villagers sit around a fire and watch. | S
051 | Dawn, wide shot: a hill man runs down a mountain path towards a village, waving one arm, people turn towards him. @@ |
052 | Morning, wide shot from behind: the sadhu walks away alone along a mountain road with his staff, the crowd of hill men stands still behind him with lowered heads. | S
L22
053 | Evening, warm lamplight, wide shot in a 1920s wooden theatre bar: British men in dark evening suits stand around a bar with glasses, one grey-haired man speaks gravely to them, the others look away. |
054 | Evening, warm lamplight, medium side shot in a 1920s bar: a lean clean-shaven British man of fifty with short greying brown hair in a dark evening suit turns his head and listens, a glass in his hand. |
143 | Dusk, wide shot: a lake between steep forested hills, a long wooden theatre building with lit windows on the shore, men in dark coats with lanterns walk towards it. |
L23
055 | Early morning, wide shot from behind: a man in a khaki shirt and wide-brim hat with a rifle on his shoulder and six hill men with loads on their backs walk along a narrow mountain road, snow peaks far ahead. @@ |
056b | Evening, very wide shot: a man in a wide-brim hat and six porters in long wool coats with big loads walk in a line on a road cut into a huge dark mountainside above a river gorge. @@ |
L24
057 | Dusk, wide shot: beside a mountain road a small camp with a fire, a low fence of cut thorn bushes around it, six hill men cooking, the man in a wide-brim hat swings an axe at a thorn bush. @@ |
058 | Dusk, wide shot from below: far up on a black mountainside a tiny figure stands before a stone house with a torch and calls down into the valley with a hand at his mouth. |
L25
059 | Deep night, dark picture, firelight, medium shot: Madho Singh sits by the fire and speaks calmly, he points to a burning lantern, the hunter beside him listens with a rifle across his knees. | M H
060b | Night, high wide shot on a mountain road: a small camp of seven men wrapped in blankets around one burning lantern, a low ring of cut thorn bushes around them, black mountains behind. |
L26
061b | Dawn mist on a mountain road, medium wide shot: a lantern still burns with a pale flame on the ground, five hill men sit up under grey blankets around it and look about, a low ring of cut thorn bushes behind them. |
062 | Dawn, wide shot: on a high ridge far from any house one leopard walks along the skyline against a pink sky. | L
L27
063 | Evening, wide shot: a small one-room stone shop beside a steep mountain road, twenty tired Indian pilgrims in shawls with bundles stand before it, the shopkeeper in the doorway shakes his head and points up the road. |
064b | Evening, medium side shot before a small stone shop: a thin worried shopkeeper in a grey coat and cap talks to three pilgrims and points up at the dark hillside with his arm. |
144 | Late afternoon, high wide shot: a long line of tired Indian pilgrims in thick shawls with staffs and bundles climbs a steep road cut into a mountainside. |
L28
065b | Evening, lamplight, medium wide shot before a small stone shop: the sadhu steps forward from a group of pilgrims and strikes his staff on the ground, chin raised. | S
066 | Night falls, wide shot: women pilgrims in long thick shawls go into the small stone shop and the door is closed behind them, men spread blankets on a stone platform outside. |
L29
067c | Night, moonlight, view from high above looking down on a flat stone platform: eleven men lie asleep on their backs side by side, grey wool blankets over them, in the middle one man under an orange blanket, long shadows, nothing moves. | | drain
068c | Night, dark blue picture, moonlight, wide side view: one leopard creeps with its belly close to the ground along the foot of a low stone platform, on the platform above it lie long bundles of grey blankets. | L | ink
069b | Cold morning, medium wide shot on a stone platform: ten pilgrims sit up in a row and stare at a gap in the middle of the row, where only a flat crumpled grey blanket lies on the bare stone. |
L30
070 | Day, very wide shot: thousands of hill men in a long line climb up a huge steep mountainside, beating drums and sticks. |
071b | Warm afternoon, wide side shot: on a shady flat rock high above a far valley one leopard sleeps alone, stretched out on its side, eyes shut, its tail hanging over the edge. | L
L31
072 | Evening lamplight, medium shot in a small bungalow room: the hunter bends over a large paper map on a wooden table and follows a river with his finger. | H
073 | Day, high wide shot, slow drift: a wild icy grey-green river rushes between high rock walls, white foam, steep mountains on both sides. |
074 | Deep night, dark blue picture, moonlight, wide shot: one leopard stands at the edge of a roaring white river, draws back its paw from the water, turns and walks towards a suspension bridge. | L
L32
075 | Day, wide shot: a thin sagging rope bridge of twisted grass cables and crooked sticks hangs high over a foaming river, a man in a khaki shirt and wide-brim hat stands at its end beside an old hill man. @@ |
076 | Day, wide side shot: a man in a khaki shirt and wide-brim hat crosses a swaying grass rope bridge step by step, holding both ropes, white water deep below. @@ |
145 | Day, wide shot straight along a grass rope bridge from its end: crooked sticks tied with grass, one side sagging, white water deep below, mist drifting over it. |
L33
077 | Day, medium shot: an old hill man in a turban sits at the end of a rope bridge, a few coins in his palm, and shrugs with a dry smile. |
078 | Day, very high wide shot, slow drift: a river divides a wide mountain land into two halves, one long suspension bridge crossing it. |
L34
079 | Late afternoon, wide shot: a man in a khaki shirt and wide-brim hat sits in the branches of a small tree at the edge of dense bushes, a goat lies on the path fifty yards away. @@ |
080 | Dusk, wide shot from behind: a man in a khaki coat and wide-brim hat walks alone along a narrow forest path with a rifle in both hands, looking to the side. @@ |
081b | Dusk, medium wide side view along a forest path: on the left a man in a khaki coat and wide-brim hat walks away to the left without noticing, on the right one solid leopard with its whole body on the path walks after him, low and silent, a few steps behind. | L
L35
082 | Early morning, wide shot: a small stone bungalow with a veranda and a wooden gate, a man in a khaki shirt and wide-brim hat kneels at the gate and looks at the ground. @@ |
083c | Early morning, wide shot from behind: a man in a buttoned khaki coat, long trousers and wide-brim hat stands at an open wooden garden gate and looks back along a long empty dusty road that runs into a dark forest, mist over the road. |
084b | Blue night, wide side view: one leopard sits outside a closed wooden gate with its back to us and looks at a small stone bungalow with one lit window, nothing else moves. | L
L36
085 | Day, wide shot: in a village square a man in a khaki shirt and wide-brim hat speaks to a group of hill men and women and points to the forest. @@ |
086b | Deep night, dark blue picture, moonlight, high wide shot over slate roofs: far below in the empty stone lane of a mountain village one leopard walks past shut doors, small and alone. | L
L37
087 | Morning, wide shot: a hill man runs up the steps of a small stone bungalow, out of breath, the hunter rises from a breakfast table on the veranda. | H
088 | Noon heat, wide shot: a man in a khaki shirt and wide-brim hat and three hill men climb a very steep stony path, a deep valley behind them. @@ |
L38
089 | Day, medium wide shot in front of a stone house: a young hill man with a hollow face sits on a doorstep and tells his story, brass pots lie scattered on the stones, the hunter stands before him, hat in hand. | H
090 | Deep night, dark picture, warm firelight, wide shot inside a room: a hill woman in a dark shawl carries brass pots to the open door, outside it is black, her husband sits by the fire. | | drain
091c | Night, low shot at floor level: round brass pots and plates fall and roll over a stone doorstep in warm firelight, the black empty night stands in the open doorway behind them, the room is empty. | | ink
L39
092b | Night, medium wide side shot inside a dark room: a young hill man pushes a heavy wooden door shut with both arms, his whole body leaning against it, firelight on the floor. | | ink
093 | Deep night, dark picture, wide shot of a narrow moonlit village lane between two rows of stone houses: one door after another is slammed shut, the light disappears. | | ink
L40
094 | Afternoon, wide shot: a man in a khaki shirt and wide-brim hat kneels on a narrow path between terraced fields below a village and studies the ground. @@ |
095c | Afternoon, low side view on a field path: the legs and heavy paws of one leopard step slowly through soft damp earth, one after another, grass blades bend. | L
L41
096 | Afternoon, medium side shot: the hunter rises slowly from one knee on a narrow field path and looks down into a dark bushy ravine. | H
097 | Dusk, wide shot: in a dark bushy ravine below terraced fields one leopard lies among ferns and lifts its head. | L
L42
098 | Late afternoon, wide shot: a narrow terraced field on a mountainside, at its end a low bare walnut tree with a big round stack of yellow straw built in its branches just above the ground. |
099 | Late afternoon, wide side shot: a man in a khaki coat and wide-brim hat sits down on top of a big round straw stack in a low bare walnut tree and heaps straw around himself. @@ |
L43
100 | Evening, wide side shot: a low earth bank stands right beside a round straw stack in a bare tree, only one step between the bank and the stack, a man in a wide-brim hat looks at the gap. |
148b | Blue dusk, wide shot from behind: the back of a man in a buttoned khaki coat and wide-brim hat who sits deep in yellow straw on top of a straw stack and watches a narrow dark field and a black bushy ravine. |
L44
101 | Evening, medium wide shot: two old shotguns are tied to bamboo posts beside a narrow path, thin strings stretched across the path at knee height, grass moving in the wind. |
102 | Evening, wide shot: a man in a khaki coat and wide-brim hat puts one large white stone down at the edge of a narrow terraced field and steps back. |
L45
103b | Deep night, dark blue picture, starlight, medium shot low over the ground: one plain white stone the size of a loaf of bread lies at the edge of a dark ploughed field, dull and pale, black bushes behind it, grass moves in the wind. |
104 | Deep night, dark blue picture, starlight, wide shot: the dark outline of one leopard walks slowly in front of a pale white stone at the edge of a field and hides it. | L
L46
105 | Sunset, wide shot from behind: three hill men walk away up a field path to a village, a man in a wide-brim hat on a straw stack looks after them. @@ |
106 | Sunset, epic wide shot: a long chain of snow peaks glows pink above a deep blue river valley. |
107b | Blue nightfall, wide side shot: a man in a buttoned khaki coat, long trousers and wide-brim hat sits on a big round straw stack beside a bare tree, seen from behind, the first stars over black mountains and pale snow peaks. |
L47
108 | Deep night, dark picture, wide shot: a bright fork of lightning over black mountains lights up a deep valley, storm clouds roll in and cover the stars. |
109 | Black stormy night, dark blue picture, rain in streaks, wide low shot: one leopard climbs up out of a dark ravine, a loose stone rolls away under its paw, first raindrops. | L
L48
110c | Black stormy night, dark blue picture, rain in streaks, wide side view: one leopard creeps through the rain with lowered head towards the foot of a big round straw stack and slips into the dry hollow under it. | L
111d | Black stormy night, dark blue picture, rain in streaks, low side shot: an old leopard lies dry in the loose straw at the foot of a tall straw stack, its eyes open, ears turned up, rain falls behind it. | Z
112 | Black stormy night, dark blue picture, medium side shot: the hunter, soaked, hat dripping, holds his breath and looks straight down between his knees into the straw. | H
L49
113 | Black stormy night, dark blue picture, wide shot: far away on a black mountainside a single lantern moves slowly along a path through heavy rain. |
114 | Black stormy night, dark blue picture, medium wide shot: a hill man in a wet wool cloak bends into the rain with a lantern in one hand and a wooden box under his arm, climbing a steep path. |
146 | Black stormy night, dark blue picture, wide shot: a hill man in a wet wool cloak with a lantern knocks at the shut door of a stone house in a dark village, rain streaming from the roof. |
L50
115b | Deep night after rain, dark blue picture, medium shot low over the ground: one plain white stone the size of a loaf of bread lies at the edge of a wet dark field, starlight in the puddles around it. |
116 | Deep night, dark picture, medium side shot: the hunter on the straw stack leans forward, water dripping from his hat, eyes fixed on the field. | H
117b | Deep night, dark blue picture, medium shot low over the ground: the black shape of one leopard walks slowly from the right in front of a plain white stone at the edge of a wet field and hides it with its body. | L
L51
118 | Deep night, dark picture, wide side view: a man in a wide-brim hat sits motionless on a straw stack, a rifle half raised, the dark field before him. @@ |
119c | Deep night after rain, dark blue picture, low shot: one plain white stone the size of a loaf of bread lies alone at the edge of a wet field, a cloud moves off and pale starlight slowly brightens the stone, grass drips. |
L52
120 | Deep night, dark blue picture, starlight, wide high shot: one pale yellow leopard walks softly over a narrow wet field towards the foot of a straw stack. | L
121 | Deep night, dark picture, low side shot: the legs and long tail of one pale leopard pass slowly through loose straw under a straw stack. | L
L53
122 | Deep night, dark picture, medium side shot: the hunter on a straw stack holds his rifle to his shoulder, aiming down into the dark field, jaw tight, arms trembling. | H
123 | Deep night, dark picture, medium side shot: the hunter slowly lowers the rifle onto his knees and rubs his aching arm. | H
124d | Deep night, black sky full of stars, everything in dark blue moonlight: the big spotted body of an old leopard walks past very near from right to left and fills the picture from side to side, behind it only black bushes and a black hill. | Z
L54
125c | Deep night, dark blue picture, starlight, low side view: an old leopard with a scarred muzzle sits at the foot of a tall round straw stack and looks straight up at the straw above its head, ears forward, mountains behind. |
126b | Deep night, dark blue picture, high wide shot: clouds race past the moon above one small terraced field on a steep mountainside with one round straw stack in it, everything else is black forest. |
L55
127d | Deep night, dark blue moonlight, low side shot close to the ground: an old leopard with lowered head steps softly through loose straw on the ground, close behind it stands a high wall of straw, black field in front. | Z
128 | Deep night, dark picture, medium side shot: the hunter leans far over the edge of the straw stack and points his rifle straight down. | H
129b | Deep night, dark blue picture, wide shot: a round straw stack at the edge of a field, a short bright flash bursts out of its top, white smoke and loose straw fly into the air and drift down. |
L56
130 | Deep night, dark picture, very wide shot: thin gunsmoke drifts over a silent dark mountain valley under the stars. |
131b | First grey dawn, wide shot from behind: the back of a man in a buttoned khaki coat and wide-brim hat who sits on top of a round straw stack, mist over the fields, the snow peaks turn pale. |
L57
132 | Sunrise, wide shot: a man in a khaki coat and wide-brim hat kneels on a narrow strip of field beneath a straw stack and looks at the ground. @@ |
133c | Golden sunrise, close shot of the open palm of a man's hand with a few short pale yellow hairs on it, the cuff of a khaki coat at the wrist, a field and mountains out of focus behind, a light wind moves the hairs. |
L58
134 | Golden sunrise, medium side shot: the hunter stands at the edge of a field and holds a few pale hairs up to the light between two fingers, mountains behind him. | H
135 | Morning, wide shot: one leopard runs up a steep grassy slope, stops, breathing hard, and looks back down into the valley. | L
136 | Morning, medium shot: one leopard lies in deep grass and licks its shoulder, tired, old, real. | L
L59
137 | Grey evening, wide shot: a mountain village, all doors shut, one small oil lamp burning on a doorstep, smoke and mist. |
138 | Dusk, wide shot: a long row of small oil lamps burns on a stone wall above a dark river valley, hill people in shawls stand behind it in silence. |
L60
139 | Dusk, wide shot: hill men wedge big thorn bushes into the archway of a stone bridge tower until it is closed. |
140b | Deep night, dark blue picture, moonlight, wide shot from high above: a white mountain road winds through black forest, one leopard walks along the middle of the road with lowered head. | L
141 | Deep night, dark blue picture, moonlight, wide shot: one leopard stands in the middle of a white mountain road, looks ahead, and walks on into the dark. | L
"""

def build():
    out, lines, cur = [], {}, None
    for r in SHOTS.replace("@@", FAR.strip()).strip().splitlines():
        if r.startswith("L") or r.strip() == "T":
            cur = r.strip(); lines[cur] = []; continue
        i, pic, who, *fx = [x.strip() for x in r.split("|")]; who = who.split(); lines[cur].append(i)
        dress = ["The hill men wear worn wool coats, long cream shirts, loose cream trousers and turbans."] if re.search(r"\bhill m[ae]n|villager|crowd", pic) and not {"G", "Z"} & set(who) else []
        if "pilgrim" in pic: dress = dress + ["The pilgrims wear long cotton shirts, loose trousers, thick wool shawls and turbans."]
        gun = [GUN] if "rifle" in pic else []
        out.append({"name": PRE + i, "prompt": " ".join([ST, pic, HALL if "1920s" in pic else INSIDE if re.search(r"\binside an?\b|bungalow room", pic) else OUTSIDE, *(["The houses are old Garhwali mountain houses of whitewashed stone with grey slate roofs and small carved wooden doors."] if re.search(r"stone houses?\b|village of", pic) else []), *dress, *(C[w] for w in who if w != "Z"), *gun, end(pic, who)]), "seconds": 8, "cat": bool(set(who) & set("L")) or "tiger cub" in pic, "fx": fx[0] if fx else ""})
    return out, lines


if __name__ == "__main__":
    P, lines = build()
    J = lambda ps: json.dumps({"title": "Rudraprayag part 1", "kind": "t2v", "ratio": "16:9", "enhance": False, "prompts": [{k: p[k] for k in ("name", "prompt", "seconds")} for p in ps]}, ensure_ascii=False, indent=1)
    (D / "clips_job.json").write_text(J(P))
    if len(sys.argv) > 2: (D / f"clips_{sys.argv[1]}.json").write_text(J([p for p in P if p["name"][len(PRE):] in sys.argv[2:]]))
    elif len(sys.argv) < 2:
        for j in range(0, len(P), 21): (D / f"clips_{j // 21 + 1}.json").write_text(J(P[j:j + 21]))
    N = json.loads((D / "narration.json").read_text())
    N["title_shots"] = lines.get("T", [])
    for l in N["lines"]: l["shots"] = lines[l["id"]]
    (D / "narration.json").write_text(json.dumps(N, ensure_ascii=False, indent=1))
    print(len(P), "clips", sum(p["cat"] for p in P), "with a big cat;", [p["name"][len(PRE):] + ":" + p["fx"] for p in P if p["fx"]], "longest", max(len(p["prompt"]) for p in P))
