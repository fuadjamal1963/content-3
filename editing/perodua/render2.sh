#!/bin/bash
# usage: render2.sh clean_video.mp4 orig_audio_src.mp4 overlay.ass out.mp4 end
V=$1; A=$2; ASS=$3; OUT=$4; END=$5
Z="if(lt(in_time,3.0),1.0,if(lt(in_time,7.4),1.12,if(lt(in_time,10.68),1.0,if(lt(in_time,13.84),1.12,if(lt(in_time,26.72),1.0,if(lt(in_time,29.4),1.12,1.0))))))"
FO=$(echo "$END-0.35"|bc)
ffmpeg -v error -y -i "$V" -i "$A" -loop 1 -i shade.png -t $END -filter_complex "
[2:v]format=gbrp[sh];
[0:v]zoompan=z='$Z':x='max(0,min(iw-iw/zoom,iw*0.53-iw/zoom/2))':y='(ih-ih/zoom)*0.25':d=1:s=1080x1920:fps=30,
eq=contrast=1.06:saturation=0.95:gamma=0.97,
curves=all='0/0 0.5/0.48 0.85/0.8 1/0.9':b='0/0.03 0.5/0.52 1/1',
format=gbrp[g];[g][sh]blend=all_mode=multiply:shortest=1,format=yuv420p,
vignette=angle=PI/5,
ass=$ASS,
fade=t=out:st=$FO:d=0.35[v];
[1:a]highpass=f=90,lowpass=f=15000,
afftdn=nr=10:nf=-50:tn=1,
equalizer=f=250:t=q:w=1:g=-3,
equalizer=f=3200:t=q:w=1.2:g=3.5,
equalizer=f=7500:t=q:w=1:g=1.5,
deesser=i=0.35,
acompressor=threshold=-22dB:ratio=3.5:attack=8:release=150:makeup=2,
loudnorm=I=-14:TP=-1.5:LRA=7,
afade=t=out:st=$FO:d=0.35[a]" \
-map "[v]" -map "[a]" -t $END -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
