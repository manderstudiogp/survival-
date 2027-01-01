from PIL import Image,ImageChops
import os,zipfile
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader,simpleSplit
from reportlab.lib.colors import HexColor as H
S="alien creature, black-teal wet chitin armour, glowing pale teal spots, bone-coloured spikes, game-ready, one single creature, whole body visible, plain grey background"
T="ancient mossy grey stone with thin glowing teal cracks, overgrown with ferns, small flowers and mushrooms, painterly game asset, one single object, plain grey background"
E=[("CREATURES: Root Crypt and forest",[
("night_runner","Night Runner (YOUR model)","Already done. Fits the Dwellers perfectly. Has no eyes: it hears you running. Walk slowly or stand still and it loses you. Hunts in twos.",None,"Nothing to make. I will cut it from 802,000 triangles to a game size and give it bones and movement."),
("stone_watcher","Stone Watcher","A Watcher who kept guard too long and turned to stone, almost twice your height. Stops in your light, comes on in the dark, takes your torch. Carries an unlit lamp.","tall stooped hooded figure made of cracked grey stone, long heavy arms, huge hands, round glowing teal eyes under the hood, robe of stone folds, root-like spines on the back, moss on the shoulders, holding a small old lantern, thin glowing teal cracks, plain grey background","Arms away from the body. Lamp as a separate model."),
("spiderling","Spiderlings","Small pale young Dwellers in groups of 4 to 8. One hit is enough, but they surround you. They hate fire.",None,"Nothing to make. I can build them from your Dweller."),
("brood_mother","Brood Mother (boss)","Huge swollen Dweller full of glowing eggs. The glowing sacs are the weak spots. Lets spiderlings out while fighting.","giant alien spider queen, enormous swollen abdomen with glowing teal egg sacs, crown of bone spikes on the head, eight thorny legs, "+S,"Legs spread and apart. I can also make this one from your Dweller."),
("night_moth","Night moth","As wide as your arms. Flies to lamps and fires and drinks the light until it is dark. Eye pattern on the wings.","alien moth, tattered leathery dark wings with glowing teal eye spots, feathered antennae, bone spikes on the body, hooked legs, wings fully open, "+S,"Wings open flat, body in the middle. Wings must be thin.")]),
("CREATURES: The Drowned",[
("pale_swimmer","Pale Swimmer","Fast hunter of the lakes. You see only its back fin first. Pulls you under, lets go when hit.","long thin pale alien swimmer, webbed clawed hands, back fin, eel tail, mouth full of needle teeth, glowing teal spots and eyes, stretched out swimming, "+S,"Body straight, arms forward, fingers apart."),
("lantern_jaw","Lantern Jaw","Waits in deep dark water. Its lure looks like a Watcher's lamp, so you come closer by yourself.","huge alien anglerfish, massive open jaw with long bone teeth, an old brass lantern hanging from the lure on its forehead, torn fins, several glowing eyes, "+S,"Mouth open. Lantern not touching the teeth."),
("bell_diver","Bell Diver","A diver who never came back up. Slow, strong, swings an anchor. Lives in the shipwreck. Ring the temple bells and he goes home.","old deep-sea diver with round brass helmet and glowing teal windows, torn canvas suit, alien tentacles growing out of the collar, clawed black hands, heavy boots, barnacles and coral, whole body, plain grey background","Arms slightly out. Chain and anchor as a separate model."),
("ribbon_eel","Ribbon Eel","Winds around pillars and wreck masts, strikes when you pass, pulls back.","long alien ribbon eel with a torn fin along its whole back, long feelers, needle teeth, glowing teal spots, "+S,"Make it STRAIGHT, not coiled. I do the coiling. No pillar."),
("shell_back","Shell Back","Looks like a mossy rock until you step on it. Peaceful if left alone. Its shell makes good armour.","giant alien crab, shell like a mossy boulder with mushrooms and bone spikes growing on it, one big claw and one small, glowing eyes on stalks, dark chitin legs, "+S,"Legs and claws free of the shell."),
("tide_mother","Tide Mother (boss)","Lives under the Drowned Temple. Only head and arms come out of the water. Ring the bells to make her let go.","colossal alien sea queen head rising up, many glowing teal eyes, wide mouth with bone teeth, crown of long bone spikes, "+S,"TWO models: the head, and ONE straight tentacle. I repeat the tentacle.")]),
("PLACE: Root Crypt",[
("crypt_gate","Crypt gate","Roots hold the stone door shut. The ring lights up when you pull the lever.","ancient round-arched stone door held by giant twisted tree roots, glowing ring carving in the middle, "+T,"Door and frame as two models, so that it can open."),
("root_pillar","Root pillar","Replaces the plain pillars. The roots really grow into floor and ceiling.","pillar made of thick twisted tree roots, wide at the foot and at the top, glowing teal mushrooms at the base, plain grey background","One model is enough, I turn and scale it."),
("root_curtain","Root curtain","Hangs in doorways. You push through it, and it hides what is behind.",None,"I make this one, it has to move."),
("tomb","Tomb of the first Watcher","The middle of the crypt. He still holds a lit lamp.","stone tomb with a lying hooded figure carved on the lid, hands around a small glowing lantern, candles, "+T,"Lamp as a separate model."),
("egg_nest","Spider nest","Warning: spiderlings are close. Burn it and they stay away for some days.","cluster of pale glowing alien spider eggs in a nest of twisted roots, no web, plain grey background","Without web. I add the web, it looks better in the game."),
("memory_wall","Wall of five marks","Shows your goal without words. Each mark you find starts to glow.","ancient stone wall with five round carved medallions: a foot, a knee, a hand, a face, a small hooded figure with a lamp, "+T,"Frontal and flat. I do the glow.")]),
("PLACE: Drowned Temple",[
("temple_gate","Temple gate","Half under water. The shell on top shows the way at night.","ancient sea temple gateway, four stone columns, big stone shell with a glowing pearl on top, seaweed hanging down, "+T,"Openings must be really open."),
("tide_bell","Tide bell","Three sizes, three tones. The puzzle and later the weapon against the Tide Mother.","big old bronze bell hanging between two curved whale-bone-like stone arms, glowing teal rings, seaweed and coral, plain grey background","Bell and frame as two models, so that it swings."),
("drowned_king","The drowned king","Holds the light of the temple. He looks toward the next place.","stone statue of a seated king with bronze crown, holding a glowing orb in his lap, seaweed beard, coral, "+T,"One model."),
("pearl_altar","Pearl altar","Here you get the Moon Shard. A safe resting place afterwards.","giant open seashell on round stone steps with a big glowing pearl inside, red coral around it, plain grey background","Pearl as a separate model.")]),
("PLACES: the giant and the sea",[
("foot_island","Foot Island","Your foot model, now a real island: meadow on the toes, woods on top, beach, tide pools and the broken chain.","giant ancient stone foot of a statue as a small island, broken off above the ankle, trees growing on top, flower meadow on the toes, hanging plants, cracks, no water, plain grey background","New foot with clearer toes is the most important piece here. Chain link: one separate model."),
("knee_climb","Knee hill","Stone steps around the knee, a high camp on top, and from there you see the face.","giant bent stone knee as an overgrown hill, narrow stone steps winding up, trees on top, "+T,"Knee only. I do steps and plants."),
("wreck","Shipwreck","Your galleon, broken in two on the rocks. Lamps still burn, plants grow on deck, the hold is flooded.","front half of an old wooden galleon shipwreck, broken planks and ribs visible at the break, torn sails, moss and ferns on deck, no water, plain grey background","TWO models: front half and back half, both with open broken sides.")]),
("PLACE: the Watchers' ship",[
("star_ship","The Watchers' ship","Came down softly long ago. The forest grew over it. Blue light between the roots.","round alien starship half sunk in the ground, overgrown with moss, ferns and giant tree roots, glowing teal lines, open hatch, plain grey background","Hatch as a separate model, so that it opens."),
("dream_engine","Dream engine","The heart of the ship. It flew on dreams, and now it is empty. Lights up with three marks.","alien engine, glowing sphere inside a cage of curved dark metal arms, brass rings around it, six-sided base with glowing teal lines, plants growing in, plain grey background","Sphere and rings separate, they turn."),
("dream_jar","Dream jars","Every jar holds a small dream: a tree, a storm, a summer evening. You can collect them for your cabin.","tall glass jar with dark metal lid and brass ring, a tiny glowing red tree inside, plain grey background","Metal parts only, without glass. I make the glass.")]),
("COSY: camp, farm, trails",[
("refuge","Refuge","The reward after a hard trip, for example at the lighthouse. Grows with you: tent, hut, house.","cosy shelter of bent branches and canvas, red blanket, hanging lantern, small campfire, plain grey background","Shelter, fire and bed as separate models."),
("way_lamp","Trail lamp","Light it, and this piece of trail is safe at night. Shows how far you have come.","old curved stone lamp post with a hanging brass lantern, moss and ferns at the base, "+T,"One model."),
("dream_garden","Dream garden","Farming with a twist: seeds from the giant's dreams. Glowing plants give light, warmth or strength.","small raised wooden garden bed with glowing alien plants, teal mushrooms and orange flowers, plain grey background","Single plants are best: one model per plant, 3 sizes."),
("nature_set","More kinds of nature","You want more variety, so every area gets its own plants. Crypt: pale ferns, glow caps. Temple: kelp, sea anemones. Foot: beach grass, sea thrift. Knee: dwarf pines, heather. Ship: blue alien ferns growing between normal ones.","one single plant, [name of the plant], full plant with roots cut flat, thin leaves, plain grey background","Small plants I make myself. Special big ones from you: a wind-bent pine, a giant alien fern, an old fallen mossy trunk.")])]
os.makedirs('pics',exist_ok=True);z=[];n=0
def crop(k):
    im=Image.open('out/%s.png'%k).convert('RGB');bg=Image.new('RGB',im.size,im.getpixel((3,3)));d=ImageChops.difference(im,bg).convert('L').point(lambda v:255 if v>14 else 0);b=d.getbbox();cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2;h=max(b[2]-b[0],b[3]-b[1])*.54;q=Image.new('RGB',(900,900),im.getpixel((3,3)));c=im.crop((int(max(0,cx-h)),int(max(0,cy-h)),int(min(im.width,cx+h)),int(min(im.height,cy+h))));k2=900/(2*h);c=c.resize((int(c.width*k2),int(c.height*k2)),3);q.paste(c,(int((max(0,cx-h)-(cx-h))*k2),int((max(0,cy-h)-(cy-h))*k2)));return q
for s,L in E:
    for it in L:n+=1;f='pics/%02d_%s.png'%(n,it[0]);crop(it[0]).save(f);z.append(f)
W,HH=1100,1400;BG=H('#14201f');TX=H('#e9e4d4');TE=H('#7fe3d8');DM=H('#a9b5ae')
c=canvas.Canvas('PaperTrails_Asset_List.pdf',pagesize=(W,HH));c.setTitle('Paper Trails - asset list')
def page():c.setFillColor(BG);c.rect(0,0,W,HH,0,1)
def im(f,x,y,s):
    q='/tmp/_%s.jpg'%os.path.basename(f);Image.open(f).resize((720,720),3).save(q,quality=88);p=c.beginPath();p.roundRect(x,y,s,s,14);c.saveState();c.clipPath(p,0,0);c.drawImage(ImageReader(q),x,y,s,s);c.restoreState()
def txt(t,x,y,w,f,s,col,ld):
    c.setFillColor(col);c.setFont(f,s)
    for l in simpleSplit(t,f,s,w):c.drawString(x,y,l);y-=ld
    return y
page();txt('Paper Trails',60,HH-90,900,'Times-Bold',52,TX,50);txt('Asset list: %d creatures, places and things'%n,60,HH-130,900,'Helvetica',22,TE,24)
cs=134;i=0;y0=HH-300
for f in z:
    x=60+(i%7)*(cs+7);y=y0-(i//7)*(cs+10);im(f,x,y,cs);c.setFillColor(TX);c.setFont('Helvetica-Bold',12);c.drawString(x+8,y+cs-18,str(i+1));i+=1
y=y0-((i-1)//7)*(cs+10)-50
y=txt('How to use it',60,y,900,'Times-Bold',26,TX,30)
for t in('The pictures are clean on purpose: you can put them straight into Hi3D as the input image (all PNGs are in the ZIP), or use the prompt next to them.','One model per file, with textures. Arms, legs, fins and wings away from the body, mouth a little open.','Same look everywhere: black-teal shell, bone spikes, pale teal light. Stone: mossy grey with thin teal cracks. Warm light only for lamps and fires, so warm means safe. The Lantern Jaw uses exactly that against you.'):y=txt('-  '+t,60,y-4,980,'Helvetica',17,DM,23)
c.showPage();n=0
for s,L in E:
    for a in range(0,len(L),3):
        page();txt(s+(' (2)' if a else ''),60,HH-75,980,'Times-Bold',32,TX,34)
        for k,(key,t,d,pr,nt) in enumerate(L[a:a+3]):
            n+=1;y=HH-110-(k+1)*420;im('pics/%02d_%s.png'%(n,key),60,y+10,395);x=490;w=550;q=y+375
            q=txt('%d. %s'%(n,t),x,q,w,'Times-Bold',27,TX,30);q=txt(d,x,q-2,w,'Helvetica',17,TX,23)
            if pr:q=txt('Prompt for Hi3D',x,q-10,w,'Helvetica-Bold',14,TE,20);q=txt(pr,x,q,w,'Helvetica',15,DM,19.5)
            q=txt('Model note',x,q-10,w,'Helvetica-Bold',14,TE,20);q=txt(nt,x,q,w,'Helvetica',15,DM,19.5)
            if q<y:print('OVER',t,q-y)
        c.showPage()
c.save()
with zipfile.ZipFile('PaperTrails_Asset_Pictures.zip','w') as q:
    for f in z:q.write(f,os.path.basename(f))
print(n,os.path.getsize('PaperTrails_Asset_List.pdf')/1e6,os.path.getsize('PaperTrails_Asset_Pictures.zip')/1e6)
