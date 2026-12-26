exec(open('cave_plan.py').read().split("net=json")[0])
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.interpolate import PchipInterpolator
V='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
import os
if not os.path.exists(V):V='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def F(s,b=700):
    f=ImageFont.truetype(V,s)
    try:f.set_variation_by_axes([b])
    except Exception:pass
    return f
# name, x, z, floor height, room radius, colour, text
RM=[('Cave mouth',131,-66,1,5,(255,196,110),'A dark opening in the hill beside the hidden lake, half behind ferns. Lanterns show the way in.'),
('Echo Hall',114,-60,-5,9,(214,170,120),'A tall first room with rock pillars. Old hand prints on the wall: the Watchers were here.'),
('Crystal Gallery',95,-47,-14,10,(170,120,255),'Your crystals grow from the floor and walls and light the whole room blue and purple.'),
('Underground Lake',58,-86,-17,15,(80,190,235),'Still, glowing water. Walk the ledge round it, or cross in a canoe.'),
('Mushroom Garden',28,-98,-20,9,(96,225,190),'Glowing mushrooms, soft moss, and a small Watcher camp where you can rest.'),
('The Heart',4,-108,-27,14,(255,110,90),'Right under the giant. The slow heartbeat everyone keeps hearing comes from here.'),
('Watcher Burrow',-62,-96,-13,7,(255,214,120),'Tiny rooms and tiny doors. A ladder leads up behind the Watcher village.'),
('Root Cathedral',-124,-52,-10,12,(220,140,90),'Redwood roots come down through the ceiling like columns, with light falling between them.')]
P=np.array([[r[1],r[2]] for r in RM]);Yf=[r[3] for r in RM]
ex=np.array([old[1],old[2]]);ptsx=[*P.tolist()];way=[]
CT=[P[0],P[1],P[2],(80,-66),P[3],P[4],P[5],(-28,-112),P[6],(-98,-78),P[7],(-140,-36),ex]
CT=np.array(CT,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(CT,axis=0).T))];q=np.linspace(0,t[-1],500);cx_,cz_=PchipInterpolator(t,CT[:,0])(q),PchipInterpolator(t,CT[:,1])(q)
rng=np.random.default_rng(3);w=np.convolve(rng.normal(size=540),np.ones(41)/41,'valid')[:500]*9*np.sin(np.linspace(0,np.pi,500));cx_=cx_+w*.4;cz_=cz_+w
L=np.r_[0,np.cumsum(np.hypot(np.diff(cx_),np.diff(cz_)))];kt=[t[0],t[1],t[2],t[4],t[5],t[6],t[8],t[10],t[12]];top=float(h(*ex));fl=PchipInterpolator(np.array(kt),Yf+[top])(q);sf=h(cx_,cz_)
D0=np.array([98.9,-23.7]);gl=np.hypot(*(D0-P[2]));print('main way',round(L[-1]),'m, side way',round(gl),'roof min',min((sf-fl)[(q>12)&(q<t[-1]-14)]),'exit y',top)
W,HH=2000,2230;im=Image.new('RGB',(W,HH),(24,22,28));d=ImageDraw.Draw(im)
d.text((W//2,58),'The caves under the giant: plan',font=F(58),fill=(255,240,214),anchor='mm')
# map, seen from above
x0,x1,z0,z1=-182,164,-152,6;mw=1900;k=mw/(x1-x0);mh=int((z1-z0)*k);b=Image.open('/home/claude/work/PaperTrails_map.png').convert('RGB');s=b.width/460
m=b.crop([int((x0+230)*s),int((z0+230)*s),int((x1+230)*s),int((z1+230)*s)]).resize((mw,mh),Image.LANCZOS);m=Image.blend(m,Image.new('RGB',m.size,(18,20,34)),.62)
X=lambda x,z:((x-x0)*k,(z-z0)*k);g=Image.new('RGB',m.size);gd=ImageDraw.Draw(g)
def draw(dd,ex_=0,col=None):
    for i in range(499):dd.line([X(cx_[i],cz_[i]),X(cx_[i+1],cz_[i+1])],fill=col or (255,214,150),width=int((3.4+ex_)*k));dd.ellipse([X(cx_[i],cz_[i])[0]-(1.7+ex_/2)*k,X(cx_[i],cz_[i])[1]-(1.7+ex_/2)*k,X(cx_[i],cz_[i])[0]+(1.7+ex_/2)*k,X(cx_[i],cz_[i])[1]+(1.7+ex_/2)*k],fill=col or (255,214,150))
    dd.line([X(*P[2]),X(97,-34),X(*D0)],fill=col or (255,214,150),width=int((2.6+ex_)*k),joint='curve')
    dd.line([X(*P[6]),X(-74,-92),X(-80,-84)],fill=col or (255,214,150),width=int((2+ex_)*k),joint='curve')
    for n,x,z,y,r,c,tx in RM:
        a=np.linspace(0,6.283,40)[:-1];rr=(r+ex_/2)*(1+.12*np.sin(3*a+x)+.07*np.sin(5*a+z));dd.polygon([X(x+np.cos(u)*v,z+np.sin(u)*v) for u,v in zip(a,rr)],fill=col or c)
draw(gd);from PIL import ImageChops
m=ImageChops.add(m,g.filter(ImageFilter.GaussianBlur(26)),scale=1.3);md=ImageDraw.Draw(m);draw(md,1.6,(20,16,20));draw(md)
def pin(dd,x,y,n,c):dd.ellipse([x-23,y-23,x+23,y+23],fill=(28,22,26),outline=c,width=4);dd.text((x,y-1),str(n),font=F(30),fill='white',anchor='mm')
for i,r in enumerate(RM):pin(md,*X(r[1],r[2]),i+1,r[5])
def lab(x,z,t,dx=0,dy=0,a='mm',c=(255,240,214)):p=X(x,z);md.text((p[0]+dx,p[1]+dy),t,font=F(27),fill=c,anchor=a,stroke_width=4,stroke_fill=(16,14,20))
def door(p,c=(140,230,140)):p=X(*p);md.ellipse([p[0]-13,p[1]-13,p[0]+13,p[1]+13],fill=c,outline='white',width=3)
door(D0);door((-80,-84));door(ex);door(P[0]+[4.5,0])
lab(131,-66,'Way in',38,30,'lm');lab(*D0,'Whispering Cave door opens',0,32);lab(-80,-84,'Up to the village',-20,-28,'rm');lab(*ex,"Out at the oldest tree",26,20,'lm')
im.paste(m,(50,110));d.rectangle([50,110,50+mw,110+mh],outline=(120,104,84),width=3);y0=110+mh
d.text((60,y0+14),'From above. Green dots are doors to the outside.',font=F(26,500),fill=(200,190,176))
# side view
sy=y0+70;sh=470;ky=6.0;zero=sy+205;SX=lambda l:60+(1-l/L[-1])*1880;Y=lambda v:zero-v*ky
d.rectangle([50,sy,1950,sy+sh],fill=(74,100,120));sm=np.convolve(np.pad(sf,7,'edge'),np.ones(15)/15,'valid')
d.polygon([(SX(l),Y(v)) for l,v in zip(L,sm)]+[(60,sy+sh),(1940,sy+sh)],fill=(66,54,48));d.line([(SX(l),Y(v)) for l,v in zip(L,sm)],fill=(140,176,84),width=9)
li=lambda i:np.interp(kt[i],q,L);hgt=np.full(500,3.4)
for i,r in enumerate(RM):hgt=np.maximum(hgt,(4+r[4]*.62)*np.exp(-((L-li(i))/(r[4]*.8))**4))
hgt=np.minimum(hgt,np.maximum(sm-fl-1.2,2.6));d.polygon([(SX(l),Y(v)) for l,v in zip(L,fl)]+[(SX(l),Y(v)) for l,v in list(zip(L,fl+hgt))[::-1]],fill=(26,20,26))
for i,r in enumerate(RM):
    a=(abs(L-li(i))<r[4]*1.02);c=tuple(int(v*.62) for v in r[5]);d.polygon([(SX(l),Y(v)) for l,v in zip(L[a],fl[a])]+[(SX(l),Y(v)) for l,v in list(zip(L[a],(fl+hgt)[a]))[::-1]],fill=c)
    pin(d,min(1900,SX(li(i))),Y(np.interp(li(i),L,fl))+34,i+1,r[5])
gi=li(5);d.text((SX(gi),Y(np.interp(gi,L,sm))-26),'the giant sleeps up here',font=F(26),fill='white',anchor='mm',stroke_width=4,stroke_fill=(30,30,40))
d.text((SX(L[-1])+16,Y(top)-60),'Watcherwood',font=F(26),fill='white',anchor='lm',stroke_width=4,stroke_fill=(30,30,40));d.text((SX(0)-14,Y(sm[0])-60),'Hidden Lake',font=F(26),fill='white',anchor='rm',stroke_width=4,stroke_fill=(30,30,40))
d.rectangle([50,sy,1950,sy+sh],outline=(120,104,84),width=3);d.text((60,sy+sh+14),f'From the side, as if the hill were cut open. About {round(L[-1]/10)*10} m from end to end.',font=F(26,500),fill=(200,190,176))
# rooms
ly=sy+sh+78
def wrap(t,f,w):
    o=[''];
    for q_ in t.split():
        if d.textlength(o[-1]+' '+q_,font=f)>w:o.append(q_)
        else:o[-1]=(o[-1]+' '+q_).strip()
    return o
for i,r in enumerate(RM):
    X_=84+(i//4)*960;Y_=ly+(i%4)*132;pin(d,X_,Y_+20,i+1,r[5]);d.text((X_+42,Y_+20),r[0],font=F(34),fill=r[5],anchor='lm')
    for j,l in enumerate(wrap(r[6],F(26,500),850)):d.text((X_+42,Y_+62+j*34),l,font=F(26,500),fill=(232,224,212),anchor='lm')
im=im.crop((0,0,W,ly+4*132+10));im.save('Cave_plan.png');print(im.size)
