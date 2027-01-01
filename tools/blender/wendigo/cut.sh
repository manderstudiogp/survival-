cd /home/claude/work/film; rm -rf /home/claude/wd/fr; mkdir /home/claude/wd/fr
python3 - <<'P'
from PIL import Image,ImageEnhance
import shutil
SEG=[('g',0,100),(0,0,112),(1,0,100),('g',100,152),(2,0,90),(3,0,46),(4,0,144),(5,0,122)];n=0
for k,a,b in SEG:
    d='v3g2' if k=='g' else f'v3{k}'
    for i in range(a,b):
        im=Image.open(f'{d}/{i:04d}.jpg').convert('RGB')
        im=ImageEnhance.Contrast(im).enhance(1.03)
        im.save(f'/home/claude/wd/fr/{n:04d}.jpg',quality=95);n+=1
print(n)
P
cd /home/claude/wd; python3 snd.py && ffmpeg -y -loglevel error -framerate 24 -i fr/%04d.jpg -i snd.wav -vf "fade=in:0:20,fade=out:st=$(python3 -c "print(766/24-1.5)"):d=1.5" -c:v libx264 -crf 23 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart Wendigo_trailhead_night.mp4; ls -la Wendigo_trailhead_night.mp4; ffprobe -v error -show_entries format=duration Wendigo_trailhead_night.mp4
