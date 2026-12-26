import io,contextlib,json,numpy as np
with contextlib.redirect_stdout(io.StringIO()):exec(open('/home/claude/hi/routes.py').read())
RW=json.load(open('redwoods.json'));old=[t for t in RW['t'] if t[0]=='giant' and t[4]==1.4][0];CV=[q[:2] for q in SO['B']['cave']]
print('old tree',old,'sealed doors',CV,'gorge cells under',H[gor].min(),H.min())
net=json.load(open('net.json'))
for x,z in((140,-78),(136,-82),(132,-66),(128,-60),(126,-70),(134,-52),(120,-66)):print((x,z),'h',h(x,z).round(1),'slope',SL[G(x,z)[::-1]].round(2),'sol',ds[G(x,z)[::-1]].round(1))
