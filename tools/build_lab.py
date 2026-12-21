import sys
r=sys.argv[1];s=open(r+'/index.html',encoding='utf-8').read();old=open(r+'/lab.html',encoding='utf-8').read()
t1='<title>Paper Trails</title>\n'
i=old.index('<title>Paperland Look Lab</title>');j=old.index('\n',old.index('<meta name="claude:search"',i))+1
t2='<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>'
assert s.count(t1)==1 and s.count(t2)==1
s=s.replace(t1,old[i:j]).replace(t2,'<script>window.PLW_LAB_BUILD=1;</script>'+t2)
open(r+'/lab.html','w',encoding='utf-8').write(s)
