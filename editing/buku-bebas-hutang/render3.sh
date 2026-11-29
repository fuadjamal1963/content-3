#!/bin/bash
# usage: render3.sh src.mp4 overlay.ass out.mp4 end
IN=$1; ASS=$2; OUT=$3; END=$4
# zoom: face punch-ins, and stronger push toward the book while it is held up (39-55s, 99.5-103.4s)
BOOK="(between(in_time,39,55.1)+between(in_time,99.5,103.4))"
Z="if($BOOK,1.2,if(between(in_time,7.7,15)+between(in_time,23.3,35.4)+between(in_time,68.1,76.6)+between(in_time,86,92.5)+between(in_time,108,115.6),1.1,1.0))"
Y="if($BOOK,(ih-ih/zoom)*0.85,(ih-ih/zoom)*0.25)"
FO=$(echo "$END-0.35"|bc)
CW=$(python3 -c "from PIL import Image;print(Image.open('card_tilt.png').width)")
CX=$((1080-CW-14)); CY=880
slide() { echo "if(lt(t,$1+0.3),1080-($((1080-CX)))*(1-pow(1-(t-$1)/0.3,3)),$CX)"; }
ffmpeg -v error -y -i "$IN" -loop 1 -i shade.png -loop 1 -i card_tilt.png -loop 1 -i cta.png -t $END -filter_complex "
[1:v]format=gbrp[sh];
[0:v]hflip,scale=1080:1920:flags=lanczos,
zoompan=z='$Z':x='iw/2-iw/zoom/2':y='$Y':d=1:s=1080x1920:fps=30,
eq=contrast=1.06:saturation=1.0:gamma=0.98,
curves=all='0/0 0.5/0.48 0.85/0.8 1/0.9':b='0/0.03 0.5/0.52 1/1',
format=gbrp[g];[g][sh]blend=all_mode=multiply:shortest=1,format=yuv420p,vignette=angle=PI/5[base];
[2:v]format=rgba,split=2[c2][c3];
[base][c2]overlay=x='$(slide 55.1)':y='$CY+8*sin(2*PI*t/3)':enable='between(t,55.1,99.5)':shortest=1[o2];
[o2][c3]overlay=x='$(slide 103.4)':y='$CY+8*sin(2*PI*t/3)':enable='between(t,103.4,$END)':shortest=1[o3];
[3:v]format=rgba[cta];
[o3][cta]overlay=x=(W-w)/2:y='218-40*max(0,1-(t-99.5)/0.2)':enable='gte(t,99.5)':shortest=1,
ass=$ASS,
fade=t=out:st=$FO:d=0.35,format=yuv420p[v];
[0:a]highpass=f=90,lowpass=f=15000,
afftdn=nr=12:nf=-45:tn=1,
equalizer=f=250:t=q:w=1:g=-3,
equalizer=f=3200:t=q:w=1.2:g=3.5,
equalizer=f=7500:t=q:w=1:g=1.5,
deesser=i=0.35,
acompressor=threshold=-22dB:ratio=3.5:attack=8:release=150:makeup=2,
loudnorm=I=-14:TP=-1.5:LRA=7,
afade=t=out:st=$FO:d=0.35[a]" \
-map "[v]" -map "[a]" -t $END -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
