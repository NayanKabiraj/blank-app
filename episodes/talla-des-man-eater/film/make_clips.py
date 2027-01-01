"""Shot list of the Talla Des film: one block per narration line (`id | picture | who | fx`). Writes clips_1..n.json (jobs of 22), clips_job.json (all) and the shots in narration.json.
make_clips.py r1 001b 002b ... writes one more job with just those clips."""
import json, re, sys
from pathlib import Path
D = Path(__file__).parent; PRE = "TallaF_"
ST = "Cinematic painted concept art for a serious historical thriller for adults: semi-realistic digital oil painting in motion, visible brush strokes, dramatic lighting, deep shadows, muted earthy colours, epic wide-screen composition, tense and grave mood."
OUTSIDE = "Setting: Himalayan foothills of Kumaon, India, 1929, only oaks and pines on steep grassy hills."
INSIDE = "Setting: inside a closed room with plaster walls and a wooden ceiling, 1929."
EN = "Realistic adult human anatomy, normal head size, small natural eyes, weathered serious faces, eyes on what they are doing, nobody looks at the viewer. Not a cartoon, not a children's film, no big eyes, no exaggerated features, no comic expression, no photograph. No text, no border, no blood, no gore."
YOU = "Realistic human anatomy, natural proportions, small natural eyes, serious faces, nobody looks at the viewer. Everyone fully dressed in long thick winter wool clothes. Not a cartoon, no big eyes, no comic expression. Oil painting, no text, no border, no blood."
WILD = "Realistic animals and landscape with natural proportions. Not a cartoon. Oil painting, no text, no border, no blood."
MAN = re.compile(r"\b(man|men|woman|women|villagers?|hunter|official|crowd|hand|doctor|guest)\b")


def end(pic, who):
    """The closing sentence names only what is in the picture."""
    if "D" in who or re.search(r"\b(youth|boy|girls)\b", pic): return YOU
    return EN if set(who) & set("HEPG") or MAN.search(pic) else WILD


C = {
"T": "One single tigress with one head, realistic anatomy: a lean adult Bengal tigress, deep orange coat, black stripes, cold amber eyes.",
"Y": "One single young, nearly full-grown Bengal tiger with one head, slim, bright orange coat, black stripes, realistic anatomy.",
"Z": "Tigers fast asleep, eyes shut tight, heads lying on the grass, deep orange coats, black stripes, realistic anatomy.",
"H": "The hunter: a lean fair-skinned British man of fifty-three, lined face, clean-shaven, grey-blue eyes, short greying brown hair, khaki shirt, khaki shorts, sweat-stained wide-brim felt hat.",
"E": "The hunter: a lean fair-skinned British man of fifty-three, lined face, clean-shaven, grey-blue eyes, left side of the face swollen, left eye closed, exhausted, khaki shirt, khaki shorts, sweat-stained wide-brim felt hat.",
"D": "The youth: a thin serious Kumaoni hill youth of seventeen, short black hair, rough brown wool coat, loose cream trousers, bare feet.",
"P": "The official: a stout Kumaoni village official of about forty, black moustache, dark coat, white turban, heavy boots.",
"G": "The Garhwali men: sturdy Indian hill men with lined brown faces, round black wool caps, grey-brown wool coats, loose cream trousers.",
}
GUN = "His gun is a plain antique wooden rifle of the year 1900, a smooth empty barrel."   # naming a scope or sights draws one
SHOTS = """
L01
004 | Dim dusk light, close low shot: one tigress walks straight towards the viewer along a narrow stone lane between closed houses, shoulders rolling. | T
007 | Evening, wide shot: one tigress stands on a bare mountain ridge against a red sky and slowly turns her head to look back. | T
L02
001 | Late afternoon, medium side shot on a steep grassy mountainside: the hunter sits on the slope beside a slender young pine, slowly lowers his rifle and stares across a deep valley. | H
002 | Late afternoon, wide side view: one tigress climbs slowly and painfully up a steep grassy hillside towards a bare ridge, limping on a front leg, a few steps at a time. | T
005b | Late afternoon on a grassy mountainside, medium side shot: the hunter pulls back the bolt of his rifle, looks down into the open empty chamber, and his face falls. | H
L03
006w | Blue evening, very wide shot: a man in a khaki shirt and wide-brim hat stands bent on a bare mountain ridge, one hand pressed to his left ear, huge dark hills and a last red line of sky around him. The camera stays far away and does not move, the whole body is small in the picture. |
173w | Evening, very wide high shot from behind: a man in a khaki shirt and wide-brim hat with a rifle on his shoulder walks away along a narrow bare ridge, deep valleys on both sides, a huge darkening sky. The camera stays far away and does not move, the whole body is small in the picture. |
T
015 | Epic high view in the morning, slow forward glide: range after range of steep forested mountains above a deep blue river gorge, mist between the ridges. |
L04
009 | Crisp early morning light, wide shot: a long line of seven elephants with riders moves through tall yellow grass on a wide plain, blue mountains far behind. |
164 | Early morning light, medium shot: the hunter sits high on the back of a walking elephant and looks out calmly over a sea of tall yellow grass, small birds fly up. | H
010b | Morning light, medium side view: two riders sit one behind the other high on the back of a big grey elephant walking through tall yellow grass. The hunter in front claps his hand over his left ear and bends forward in pain; behind him a younger man in a sun helmet stares in horror at the rifle in his own hands, smoke drifting from it. | H
011b | Night, medium shot in a small bedroom lit by one oil lamp: a fair-skinned British man of fifty-three with greying brown hair, in a white nightshirt, sits on the edge of his bed bent forward, one hand pressed to the side of his head. |
L07
012b | Dim lamplight, medium shot in a 1920s hospital room: an old doctor in a dark suit looks into the ear of a seated fair-skinned British man of fifty-three with greying brown hair and a white shirt, then slowly shakes his head. |
014 | Cold dawn, seen from behind: the back of a man in a khaki coat and wide-brim hat walks away down a misty mountain road between tall trees, a rifle on his shoulder. |
016 | Grey light, slow drift: abandoned terraced fields on a mountainside, tall weeds and thorn bushes over the stone walls, a broken fence, no people. |
017 | Last evening light, medium shot: an old hill man in a turban looks around in fear, pulls shut a heavy carved wooden door and drops the bar behind it. |
L08
019 | Afternoon, medium wide shot: the back of a hill boy of twelve, fully dressed in a long brown wool coat, cream trousers and a round wool cap, holding a stick, standing at the edge of a terraced field before dark bushes. | | drain
020 | Afternoon, slow push-in: dark bushes at the edge of a terraced field tremble, and the face of one tigress appears between the leaves, staring. | T | ink
L10
023b | Red sunset, wide shot: two long low whitewashed stone houses stand side by side on a narrow terrace of a huge dark mountainside, one thin line of smoke. |
024w | Night, wide shot: a simple camp bed stands under a big tree on a dark mountainside, a man lies on it beside a burning lantern, two small houses with shut doors behind him. The camera stays far away and does not move, the whole body is small in the picture. |
026b | First golden sunlight, side close shot: the hunter sits on a stone wall, head bent, and pushes a brass cartridge with his thumb into the open breech of his rifle. | H
L11
027w | Morning, wide shot of a mountain village square: a man in a khaki shirt and wide-brim hat sits on a low stool, thirty villagers in wool coats and shawls stand around him, an old man pleads with folded hands. The camera stays far away and does not move, the whole body is small in the picture. |
028 | Hazy afternoon, wide shot: four hill women in dark skirts and headscarves work bent over in a terraced field below a village, a dark oak forest close behind them. | | drain
029 | Hazy afternoon, medium shot: one tigress crouches flat behind a low stone terrace wall at the edge of a field, only her head and shoulders visible, watching. | T | ink
L13
032 | Bright noon, wide shot: three adult Kumaoni village women in ankle-length dark wool skirts, long-sleeved high-necked blouses and thick shawls over their heads carry brass water pots down a path above a clear stream; the first one turns and calls back to the village on the slope. |
033w | Noon, wide shot in front of whitewashed stone houses: a stout official in a dark coat and white turban and a man in a khaki shirt and wide-brim hat stand side by side, the official points down into a deep valley, villagers behind them. The camera stays far away and does not move, the whole body is small in the picture. |
034 | Hazy afternoon, wide shot: on a steep open grassy slope one hill woman in a dark skirt and grey headscarf cuts grass with a sickle, alone, far below the others. | | drain
035 | Hazy afternoon, fast low tracking shot: one tigress rushes downhill through tall grass in long bounds straight towards the viewer. | T | ink
L14
036 | Afternoon, wide shot: about twenty hill men with sticks climb slowly up a steep slope towards a village, heads down, silent. |
165 | Afternoon, medium shot in a village lane: three older hill men sit on a low stone wall, grave and silent, one covers his face with his hand. |
037 | Afternoon, medium shot: a crowd of hill men in turbans parts, and the youth steps forward alone, swallowing his grief, looking straight ahead. | D
L15
038b | Afternoon, wide shot from behind: the backs of a hill youth in a long brown wool coat and a taller man in a khaki shirt and wide-brim hat, side by side on a narrow grassy saddle, the youth points down into a huge deep valley. |
039 | Bright light: one small grey-brown Himalayan goat-antelope with short horns stands on a rocky cliff edge, head up, alarmed, then leaps away. |
040b | Bright light, close shot among oak leaves: one slender silver-grey langur monkey with a jet-black face and long tail sits on a branch, opens its mouth wide and barks an alarm, staring down. |
L16
041w | Afternoon, very wide shot: a man in a khaki shirt and wide-brim hat and a hill youth in a brown wool coat stand on a grassy saddle between two hills and look down into an immense valley, hawks circling. The camera stays far away and does not move, the whole body is small in the picture. |
042 | Shaded forest floor: one tigress walks slowly past between bushes, stops, and looks up the hill. | T
043 | Afternoon, medium shot: the youth stands at the top of a goat track with empty hands, looks back and nods, ready to go down. | D
L17
044 | Afternoon on a steep goat track between bushes, close two-shot: the youth leans close and whispers into the right ear of the hunter, who bends down to him. | D H
045 | Afternoon, wide side view: the youth leads and the hunter follows with a rifle down a steep goat track through scattered bushes. | D H
L18
046b | Afternoon, low view uphill: a row of hill men in wool coats and turbans stands on a grassy ridge against the sky, one of them cups his hands around his mouth and shouts down. |
047 | Afternoon, medium close shot: the youth holds one hand cupped behind his ear, the other hand raised for silence, listening, then his eyes widen. | D
048 | Strong sunlight, high view down a hillside: an old overgrown terraced field with one bright green patch of grass, and on the green patch something orange-red lies in the sun, slow zoom in. |
L20
050 | Strong sunlight, low side shot in tall oat grass: the hunter and the youth crawl forward on their stomachs, the hunter pushes his rifle ahead of him. | H D
052 | Strong sunlight, high wide view down onto a small terraced field: on a patch of bright green grass exactly two tigers lie asleep about three metres apart. | Z
053 | Strong sunlight, low close shot: the big head of a tiger asleep on green grass, its flank rising and falling slowly, a second sleeping tiger blurred behind it. | Z
L21
054w | Strong sunlight, high wide shot from behind: two figures, a man in a khaki shirt and hat and a youth in a brown coat, lie flat in tall dry grass at the edge of a terrace; far below them in the sun two tigers sleep on a bright green patch. A puff of white smoke jumps from the rifle. | Z
055 | Strong sunlight: one young tiger bolts up from green grass and in one huge leap lands on top of a high earth bank. | Y
056w | Strong sunlight, wide side view: a man in a khaki shirt and wide-brim hat lies full length in tall grass on a terrace edge and fires down to the right, white smoke drifts over the valley, a hill youth lies beside him. The camera stays far away and does not move, the whole body is small in the picture. |
L22
057b | Strong sunlight, close low tracking shot inside tall green weeds: stalks with white-backed leaves are thrown violently aside and bend in a long line as something heavy races through them, pollen and dust flying. |
058 | Strong sunlight, fast tracking side shot: one tigress bursts out of tall weeds and gallops at full speed across a steep grassy slope, body stretched low. | T
L23
059 | Strong sunlight, side view: one tigress stumbles in full run and slides sideways down a steep slope of short dry grass, dust and grass flying. | T
060b | Wide distant shot in strong sunlight: the brink of a high bare rock cliff with one small crooked oak growing right at the edge; one tigress lies on her side against the foot of the little trunk, eyes closed, not moving, grass waving around her. | T
061w | Strong sunlight, wide shot from behind: a man in a khaki shirt and wide-brim hat kneels on one knee at the edge of a terrace with his rifle raised, the whole steep grassy slope and a cliff edge before him, nothing moves. The camera stays far away and does not move, the whole body is small in the picture. |
L24
062 | Afternoon, low view uphill: a big crowd of hill men and boys on a grassy saddle against the sky throws up their arms and cheers. |
063 | Afternoon sunlight: the youth jumps to his feet in tall grass and dances with raised arms, laughing and crying at once. | D
064w | Afternoon, wide shot: a man in a khaki shirt and wide-brim hat sits on the edge of a terraced field with dangling legs and the rifle across his knees, a youth beside him, the sunny valley below them. The camera stays far away and does not move, the whole body is small in the picture. |
L25
065 | Wide distant shot: at the edge of a high rock cliff one tigress slowly slips head first from the trunk of a small oak tree and falls over the edge towards the treetops below. | T
066w | Afternoon, wide side view: a man in a khaki shirt and wide-brim hat springs up at the edge of a terrace and fires downwards to the right over the valley, smoke blowing, a youth beside him throws up his arms. The camera stays far away and does not move, the whole body is small in the picture. |
067 | View down from a high cliff: the crown of a big tree below shakes violently, branches break, leaves whirl up. |
L26
068 | Afternoon, medium shot: the youth shouts in alarm and points with his whole arm across a wide valley. | D
174w | Afternoon, wide shot from behind: a hill youth in a brown wool coat points across a huge valley with his whole arm, a man in a khaki shirt and wide-brim hat jumps to his feet beside him. The camera stays far away and does not move, the whole body is small in the picture. |
069 | Wide shot across a valley: far away one tigress limps up a steep grassy hillside, three steps, a stop, then three more. | T
L27
070w | Late afternoon, wide side view of a steep slope: a man in a khaki shirt and wide-brim hat leans against a thin young pine and aims his rifle far across a deep valley. The camera stays far away and does not move, the whole body is small in the picture. |
166w | Late afternoon, very wide shot from behind a man in a khaki shirt and wide-brim hat who leans on a thin pine with raised rifle; far away across the valley on a sunny grassy hillside one tigress climbs, tiny in the distance. | T
071 | Late afternoon, across a valley: a little puff of dust jumps from the grassy hillside just above one limping tigress, she lurches forward. | T
L28
072b | Late afternoon, medium wide side view: one tigress stands alone on a bare rocky mountain ridge against a glowing sky, pauses, then walks slowly down behind the ridge until only the sky is left. | T
073w | Late afternoon, very wide shot: a man in a khaki shirt and wide-brim hat stands alone on a steep slope, an old rifle hanging in his hand, before him a long empty mountain ridge in the last light. The camera stays far away and does not move, the whole body is small in the picture. |
L29
074 | Dusk, wide shot: the hunter and the youth stand with bowed heads at the edge of a green field on a mountainside, looking down at something hidden by tall grass. | H D
075w | Dusk, wide shot: one tigress limps through dark scrub at the foot of a hill and stops to look back towards distant village lights, the valley filling with shadow. | T
076 | Blue dusk, wide shot: one tigress walks slowly and alone down a long empty grassy slope into shadow. | T
L30
077b | Midday, medium low view uphill: eight hill men in wool coats and turbans on top of a steep hill push big round stones over the edge with their hands, shouting. |
078 | Midday: big stones bounce down a steep hillside and crash into thick scrub, dust rising, one small reddish barking deer shoots out and flees. |
079 | Midday, medium shot: the hunter stands beside an enormous boulder below thick scrub, rifle ready, waiting, then lowers it. | H
L31
080 | Afternoon, very wide shot: the hunter walks along a knife-edge mountain ridge on a narrow animal track, a grassy slope on one side, a sheer drop on the other. | H
081w | Afternoon, wide side view: a man in a khaki shirt and wide-brim hat kneels on a knife-thin ridge track and studies the ground, beside him a long grey slope of loose stones drops into a ravine. The camera stays far away and does not move, the whole body is small in the picture. |
082 | Dynamic side view: one tigress slides down a steep slope of grey loose stones, legs spread wide, claws tearing at the ground, stones pouring down around her. | T
L32
083 | Shade in a deep rocky ravine, low wide shot: the hunter stands among big boulders and looks up at a high sheer cliff above him. | H
084 | Shade in a rocky ravine: one tigress gets up from a small patch of pale sand between boulders, shakes herself and limps away. | T
085 | High on a grey cliff: one dark goat-like mountain serow with short horns leaps up in panic from a narrow ledge, small stones fall. |
L33
086 | Dark storm light, medium shot: a cloudburst in a rocky ravine, the hunter bent against the pouring rain, water running from his hat. | H
087 | Dark storm light, low shot: brown rainwater rushes over stones in a ravine and washes the sand smooth. |
088w | Dark pouring rain, wide shot of a rocky ravine: one tigress lies under a big overhanging rock, water streaming over the stones around her, grey curtains of rain. | T
L34
089b | Cool early morning in a rocky ravine, wide side view: on the left a man in a khaki shirt and wide-brim hat, seen in profile, calls with one hand beside his mouth; far to the right three hill men kneel around a small smoking fire with a black kettle. |
090w | Cool early morning, wide shot of a rocky ravine: one tigress rises from dead leaves behind a big grey boulder and slips away uphill; far behind, thin smoke from a small fire. | T
091b | Cool early morning, view over the shoulder of a man in a khaki shirt and wide-brim hat, seen from behind, kneeling behind a big grey rock: his hand presses into a round hollow of flattened dead leaves. |
L35
092c | Morning, medium side view: an Indian hill man in a brown wool coat and round black cap sits astride a thick oak branch high above a valley, one arm around the trunk, and shades his eyes with the other hand, searching the slope below. |
093w | Green shade, wide side view: a man in a khaki shirt and wide-brim hat wades slowly through dense thin bamboo and ferns on a steep slope, rifle low, tall trees above him. The camera stays far away and does not move, the whole body is small in the picture. |
094 | Green shade: one tigress slips through knee-high ferns between tree trunks, low and silent, looking back over her shoulder. | T
L36
095 | Green forest light: one small reddish barking deer with short antlers stands stiff on a slope, barking in alarm. |
096 | Green forest light: a flock of brown birds with white heads flutters excitedly from branch to branch above a dense bush, scolding something below. |
097w | Green forest light, very wide shot: a man in a khaki shirt and wide-brim hat stands alone between huge mossy trees and turns slowly on the spot, searching, birds flying up around him. The camera stays far away and does not move, the whole body is small in the picture. |
L37
098 | Dappled light at the edge of dense bushes: one tigress lies flat and ready to spring among leaves, tail tip twitching, eyes fixed. | T
167 | Dappled light: the hunter bends aside leafy branches of a bush with one hand, looks in and finds nothing there. | H
099 | Wide shot on an open grassy hilltop: on the left the hunter walks away from the viewer with his rifle towards distant bushes; in the near right foreground one tigress crouches hidden in bushes and watches his back. | H T
L38
100b | Hot noon, high wide shot from behind: the small figure of a man in a khaki shirt and wide-brim hat walks away along a narrow winding cattle path through a broad valley of oak scrub and open glades. |
101b | Evening light under a big leafy tree, close side view: the hunter in profile kneels, head bent, and lays his palm on a round bed of crushed dry leaves. | H
102 | Evening light, side tracking shot: one tigress limps along the bottom of a narrow dry water channel between high bushes. | T
L39
103b | Harsh midday sun, close profile view from the left: the hunter stands still, presses a wet cloth against his swollen cheek and sways a little, jaw clenched. | E
168w | Harsh morning sun, wide shot: a man in a khaki shirt and wide-brim hat kneels at the edge of a clear mountain stream and holds his head in the cold water, the rifle leaning on a rock. The camera stays far away and does not move, the whole body is small in the picture. |
104 | Harsh midday sun, wide shot: the hunter walks unsteadily around a dark thicket on a hillside, one hand on his neck, rifle in the other. | E
L40
105 | Hot afternoon on a sandy stream bed between bushes: one tigress sniffs the sand, licks her nose and walks on hungrily. | T
106b | Long evening light, very wide side view: one tigress limps from left to right along a dusty path through a broad empty valley, long shadow beside her. | T
L41
107w | Bright moonlight, wide shot of a small camp: a man in a khaki shirt and wide-brim hat stands before a white tent with a metal mug, eight hill men stand facing him, a lantern on the ground between them, mountains behind. The camera stays far away and does not move, the whole body is small in the picture. |
169b | Moonlight and lantern glow, close side profile of exactly one old Indian man with a lined brown face, grey moustache and round black wool cap: he holds up a small lantern and looks into the dark to the right, worried. |
108 | Bright moonlight, medium shot: eight hill men stand close together beside a white tent and listen in silence, grave faces, one lowers his head. | G
L42
109 | Bright moonlight, seen from behind: the back of a man in a khaki shirt and wide-brim hat walks away alone down a silver grassy valley with a rifle. |
110 | Bright moonlight, wide shot: eight hill men stand motionless in a row beside a white tent and a small lantern, looking into the distance, slow pull back. | G
L43
111w | Bright blue moonlight, very wide shot: a man in a khaki shirt and wide-brim hat sits small at the foot of a gigantic oak in its black shadow, before him a silver glade surrounded by dark forest. The camera stays far away and does not move, the whole body is small in the picture. |
112 | Bright moonlight, view up into an oak: a troop of grey langur monkeys sleeps on the branches, one old langur wakes and stares down. |
113 | Bright moonlight, clearly visible: one tigress steps out of dark bushes into an open silver glade. | T
L44
114 | Bright moonlight, clearly visible: one tigress lies on short grass in an open glade, head raised, looking up at a tree. | T
115b | Blue moonlight, wide shot from far behind: the dark back of a man in a wide-brim hat sitting against a tree on the left; a hundred metres away on the silver grass one tigress lies with raised head, small in the distance. | T
116w | Bright blue moonlight, wide shot from behind: a man in a khaki shirt and wide-brim hat sits against an oak trunk and lifts his rifle; on the far side of the silver glade one tigress lies with raised head, small in the distance. | T
L45
117w | Bright blue moonlight, wide side view: a man in a khaki shirt and wide-brim hat runs bent from one oak trunk to the next across silver grass; far ahead one tigress walks away. | T
118 | Bright moonlight, seen from behind: one tigress limps slowly across an open glade to the edge of a ravine. | T
119 | Bright moonlight, close low shot: one tigress stands at the edge of a dark ravine, hesitates, then lowers herself over the edge. | T
L46
120 | Moonlight, fast low tracking shot: the hunter runs bent forward over grass between oaks, head down, then staggers. | E
121 | Moonlight, dizzy slowly turning camera: looking up at black oak crowns and the bright moon spinning. |
122b | Blue moonlight, medium low view up into a young oak: a man in a khaki shirt sits in the fork between branches several metres above the ground, arms crossed over a branch, his head sunk on his arms, leaves moving around him. |
L47
123c | Soft blue moonlight among oak leaves, close side profile: a greying man in a buttoned khaki shirt with long sleeves and a wool scarf sleeps in the fork of a tree, cheek resting on his folded sleeves, eyes closed, face calm. |
124 | Moonlight and silver mist, very wide slow shot: a silent mountain valley under the moon, oak woods, nothing moves. |
125 | Moonlight, side view: one tigress walks slowly through mist between tree trunks and disappears. | T
L48
126w | Golden dawn, wide shot: a man in a khaki shirt and wide-brim hat climbs down from a young oak, stretches his arms and looks at the sun rising over range after range of mountains. The camera stays far away and does not move, the whole body is small in the picture. |
170w | First golden light, wide shot: a man in a khaki shirt and wide-brim hat wades across a shallow shining stream towards a white tent and a small fire, mist on the water. The camera stays far away and does not move, the whole body is small in the picture. |
127 | Dawn, medium shot: hill men wrapped in blankets sit around a small fire with a black kettle beside a white tent, they look up and jump to their feet with joy. | G
L49
128w | Night with bright moon, wide shot: a campfire with a few seated men and a white tent in the middle of a dark valley; in the grass on the left one tigress passes in a wide circle around the light. | T
129 | Moonlit night, clearly visible: one tigress walks down a narrow stone lane between closed stone houses and sniffs at a wooden door. | T
130 | Cloudy noon, dynamic wide shot: one tigress leaps into a flock of brown and white goats in a grassy hollow, goats scatter in all directions, dust. | T
L50
131b | Cloudy daylight, seen from behind: the back of a hill youth in a long brown wool coat running down a steep goat track between bushes, a few steps behind him the back of a man in a khaki shirt and wide-brim hat running. |
132b | Cloudy daylight, close shot: one slender blue-black forest pheasant with bright red skin around the eye, a thin white crest and a long drooping tail stands on a mossy rock, stretches its neck and calls with open beak. |
133 | Cloudy daylight, wide shot: in front the hunter stands with his rifle raised towards a ravine, behind him the youth runs away up a steep path towards a village. | H D
L51
134w | Cloudy daylight, wide side view among tall bare pines: a man in a khaki shirt and wide-brim hat sits on the ground behind a big flat-topped rock with his rifle laid across it, before him a grassy hollow and a low earth bank. The camera stays far away and does not move, the whole body is small in the picture. |
135 | Cloudy daylight: exactly two blue magpies with very long tails and red beaks land on a grey rock and look around. |
136 | Cloudy daylight: one black vulture with a bare red head sits still on a dead pine branch and looks down. |
L52
137 | Darkening storm clouds roll over a valley of tall pines, exactly two blue long-tailed birds fly away screaming. |
138 | Dark cloudy light, medium wide shot: one tigress walks slowly along a flat ledge above an earth bank between pine trunks towards the viewer, head low. | T
139 | Dark cloudy light, side view: one tigress sits down behind the thick trunk of a big pine, her head visible on one side and her tail on the other. | T
L53
140w | Dark cloudy light, medium wide side view: one tigress sits at the foot of a big pine on an earth bank and snaps at flies around her shoulder, the valley behind her. | T
141w | Dark cloudy light, wide shot from behind a man in a khaki shirt and wide-brim hat who crouches behind a flat rock with his rifle on it; sixty metres away on an earth bank one tigress sits beside a big pine. | T
142 | Dark cloudy light, side view: one tigress stands up, takes three slow steps and stops on the edge of an earth bank, her whole side to the viewer, looking down. | T
L54
143w | Dark cloudy light, wide side view: a man in a khaki shirt and wide-brim hat behind a flat rock fires to the right across a grassy hollow, a burst of white smoke, echoing hills behind. The camera stays far away and does not move, the whole body is small in the picture. |
144b | Dark cloudy light, very fast side tracking shot: one tigress gallops at full speed from left to right, body stretched flat in the air, all four paws off the ground, pine trunks streaking past in a blur. | T
145b | Dark cloudy light, very fast side tracking shot: a man in a khaki shirt and wide-brim hat, seen in full profile, sprints from left to right through a pine forest, long strides, trunks streaking past in a blur, one hand holding a rifle. |
L55
146b | Dynamic wide side view: a man in a khaki shirt and wide-brim hat slides down a long steep slope of loose grey stones sitting on his heels, one hand dragging behind him, a cloud of dust and rolling stones following him. |
147 | View uphill under dark clouds: a big crowd of hill men and boys on a grassy saddle waves with both arms and points forward. |
148b | Dramatic side view of a steep crumbling earth bank above a deep dark ravine: a man in a khaki shirt and wide-brim hat hangs with one arm hooked around a thin bending rhododendron tree with red flowers, his body dangling over the drop, boots kicking at the earth, soil falling. |
L56
149c | Dim green light, wide full side view: a man in a khaki shirt and wide-brim hat walks bent and very slowly from left to right along a narrow path, rifle pointed ahead, into waist-high brown bracken fern that closes around him. |
150 | Dim green light, close shot of waist-high bracken: the fronds tremble, and between them two cold amber eyes of one tigress open. | T
151b | Dim green light, close full profile from the side: the hunter stands frozen in waist-high ferns, rifle at his shoulder pointing to the right, one drop of sweat on his temple, not blinking. | H
L57
152 | Dim green light, powerful low front view: one tigress rises out of waist-high bracken, gathers herself to spring, ears flat, teeth bared. | T
153w | Dim green light, wide side view: a man in a khaki shirt and wide-brim hat stands in waist-high brown bracken and fires his rifle to the right, flash and white smoke, dark pines behind him. The camera stays far away and does not move, the whole body is small in the picture. |
154 | Evening, wide slow shot: gunsmoke drifts away over a silent valley of pines and bracken, the clouds open and a pale ray of light falls in. |
L58
155 | Warm moonlight, medium side view: one young tigress faces one porcupine with long raised black and white quills on a forest path, she strikes with a front paw. | T
171 | Grey morning forest: one tigress limps on a front leg and stops, while a large deer with antlers runs away from her far between the trees. | T
156w | Warm lantern light at night, wide shot of a small camp: a man in a khaki shirt and wide-brim hat sits before a white tent and holds up one long black and white quill to the lantern, hill men crowd around him. The camera stays far away and does not move, the whole body is small in the picture. |
L59
157 | Soft golden morning mist: one adult tigress lies on a flat rock and licks one tiny tiger cub while a second tiny cub leans against her. |
158 | Grey evening light, medium shot: a hill woman in a grey shawl stands in an open doorway of a stone house with an oil lamp and looks into the distance, waiting. |
172 | Blue dusk, high wide shot, slow drift: a small mountain village of stone houses on a dark ridge, only three small oil lamps burning in the windows. |
L60
159 | Bright day in an open square of a hill town: the youth and his younger brother stand straight before a British official in a suit, who shakes his hand, a crowd of villagers watches. | D
160 | Morning sun, wide shot from behind: the youth sits on a grassy saddle and looks down into a huge green valley where a herd of cows grazes in peace. | D
L61
161w | Golden early morning, wide shot: a man in a khaki shirt and wide-brim hat stands at the railing of a wooden hill house among oaks, looking up into the trees where small birds sing, mist in the valley. The camera stays far away and does not move, the whole body is small in the picture. |
162b | Golden morning light, close shot: one small slate-blue bird with a chestnut belly sits on a mossy oak twig among leaves, lifts its head and sings with open beak, soft blurred hills behind. |
163b | Golden morning, medium wide shot: village women in long dark skirts, long-sleeved blouses and thick shawls walk out of an open carved door of a long whitewashed house and down a stone path to green terraced fields, sickles in their hands, talking; blue smoke rises from the hearths. |
"""


def build():
    out, lines, cur = [], {}, None
    for r in SHOTS.strip().splitlines():
        if r.startswith("L") or r.strip() == "T":
            cur = r.strip(); lines[cur] = []; continue
        i, pic, who, *fx = [x.strip() for x in r.split("|")]; who = who.split(); lines[cur].append(i)
        dress = ["The hill men wear worn wool coats, long cream shirts, loose cream trousers and turbans."] if re.search(r"\bhill m[ae]n|villager|crowd", pic) and "G" not in who else []
        gun = [GUN] if "rifle" in pic else []
        out.append({"name": PRE + i, "prompt": " ".join([ST, INSIDE if re.search(r"\b(bedroom|room)\b", pic) else OUTSIDE, pic, *(["The houses are long low Kumaoni houses of whitewashed stone and mud with grey slate roofs and small carved wooden doors."] if re.search(r"stone houses?\b|village of", pic) else []), *dress, *(C[w] for w in who), *gun, end(pic, who)]), "seconds": 8, "cat": bool(set(who) & set("TYZ")) or "tiger cub" in pic, "fx": fx[0] if fx else ""})
    return out, lines


if __name__ == "__main__":
    P, lines = build()
    J = lambda ps: json.dumps({"title": "Talla Des film", "kind": "t2v", "ratio": "16:9", "enhance": False, "prompts": [{k: p[k] for k in ("name", "prompt", "seconds")} for p in ps]}, ensure_ascii=False, indent=1)
    (D / "clips_job.json").write_text(J(P))
    if len(sys.argv) > 2: (D / f"clips_{sys.argv[1]}.json").write_text(J([p for p in P if p["name"][len(PRE):] in sys.argv[2:]]))
    elif len(sys.argv) < 2:
        for j in range(0, len(P), 21): (D / f"clips_{j // 21 + 1}.json").write_text(J(P[j:j + 21]))
    N = json.loads((D / "narration.json").read_text())
    N["title_shots"] = lines.get("T", [])
    for l in N["lines"]: l["shots"] = lines[l["id"]]
    (D / "narration.json").write_text(json.dumps(N, ensure_ascii=False, indent=1))
    print(len(P), "clips", sum(p["cat"] for p in P), "with a big cat;", [p["name"][len(PRE):] + ":" + p["fx"] for p in P if p["fx"]], "longest", max(len(p["prompt"]) for p in P))
