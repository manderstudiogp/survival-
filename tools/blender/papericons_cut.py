# cuts papericons.png into tiles and writes them into index.html as PLW_ICONS (old set stays: ?icons=old)
import sys,io,json,base64,re
from PIL import Image
K='trail,backpack,firstaid,campfire,axe,fish,binoculars,boot,storm,map,hammer,walkie,radio,lantern,compass2,sunmoon,flashlight,log,berry,sign,deer,paw,eagle,moon,canteen,sleepbag'.split(',')
im=Image.open(sys.argv[1]).convert('RGB');p=sys.argv[2];d={}
for n,k in enumerate(K):
    x,y=n%7*176,n//7*176;t=im.crop((x+7,y+7,x+169,y+169)).resize((132,132),Image.LANCZOS);b=io.BytesIO();t.save(b,'WEBP',quality=86,method=6);d[k]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
s=open(p,encoding='utf-8',newline='').read();line='<script>/*PAPERICONS*/if(!/[?&]icons=old/.test(location.search))window.PLW_ICONS='+json.dumps(d,separators=(',',':'))+';</script>\n'
s=re.sub(r'<script>/\*PAPERICONS\*/.*?</script>\r?\n','',s);i=s.index('<script>window.PLW_ICONS=');j=s.index('</script>',i)+len('</script>');j=s.index('\n',j)+1
open(p,'w',encoding='utf-8',newline='').write(s[:j]+line+s[j:]);print(len(line)//1024,'KB')
