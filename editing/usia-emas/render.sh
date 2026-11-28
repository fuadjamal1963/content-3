#!/bin/bash
# usage: render.sh in.mp4 overlay.ass out.mp4 [ss] [t] [end]
IN=$1; ASS=$2; OUT=$3; SS=${4:-0}; T=${5:-186.4}; END=${6:-186.4}
# zoom plan: alternate 1.00 / 1.10 punch-ins every callout section + mid-section jump
Z="if(lt(in_time,12.1),1.0,if(lt(in_time,20.0),1.12,if(lt(in_time,25.0),1.0,if(lt(in_time,36.9),1.12,if(lt(in_time,48.1),1.0,if(lt(in_time,59.5),1.12,if(lt(in_time,71.2),1.0,if(lt(in_time,82.9),1.12,if(lt(in_time,93.4),1.0,if(lt(in_time,104.1),1.12,if(lt(in_time,119.4),1.0,if(lt(in_time,134.8),1.12,if(lt(in_time,150.0),1.0,if(lt(in_time,160.6),1.12,if(lt(in_time,166.6),1.0,if(lt(in_time,177.3),1.12,1.0))))))))))))))))"
ffmpeg -v error -y -ss $SS -t $T -i "$IN" -loop 1 -i shade.png -filter_complex "
[1:v]format=gbrp[sh];
[0:v]setpts=PTS+$SS/TB,scale=1080:1920:flags=lanczos,
zoompan=z='$Z':x='max(0,min(iw-iw/zoom,iw*0.60-iw/zoom/2))':y='(ih-ih/zoom)*0.22':d=1:s=1080x1920:fps=30,
eq=contrast=1.08:saturation=0.92:gamma=0.97,
curves=all='0/0 0.5/0.47 0.85/0.78 1/0.88':b='0/0.03 0.5/0.52 1/1',
format=gbrp[g];[g][sh]blend=all_mode=multiply:shortest=1,format=yuv420p,
vignette=angle=PI/5,
setpts=PTS-$SS/TB,
ass=$ASS,
fade=t=out:st=$(echo "$END-$SS-0.35"|bc):d=0.35[v];
[0:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=out:st=$(echo "$END-$SS-0.35"|bc):d=0.35[a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
