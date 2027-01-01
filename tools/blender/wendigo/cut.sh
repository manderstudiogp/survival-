cd /home/claude/work/film; rm -rf /home/claude/wd/fr; mkdir /home/claude/wd/fr
python3 - <<'P'
from PIL import Image,ImageEnhance
import shutil
SEG=[('g',0,104),(0,12,144),(1,0,110),('g',104,168),(2,40,130),(3,0,48),(4,0,120),(5,0,132)];n=0
for k,a,b in SEG:
    d='weng' if k=='g' else 'wen2b' if k==2 else f'wen{k}'
    for i in range(a,b):
        im=Image.open(f'{d}/{i:04d}.jpg').convert('RGB')
        if k=='g':im=im.crop((230,0,1190,540)).resize((1280,720),Image.LANCZOS)
        im=ImageEnhance.Contrast(im).enhance(1.10)
        im.save(f'/home/claude/wd/fr/{n:04d}.jpg',quality=95);n+=1
print(n)
P
cd /home/claude/wd; python3 snd.py && ffmpeg -y -loglevel error -framerate 24 -i fr/%04d.jpg -i snd.wav -vf "fade=in:0:20,fade=out:st=$(python3 -c "print(800/24-1.5)"):d=1.5" -c:v libx264 -crf 23 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart Wendigo_first_look.mp4; ls -la Wendigo_first_look.mp4; ffprobe -v error -show_entries format=duration Wendigo_first_look.mp4
