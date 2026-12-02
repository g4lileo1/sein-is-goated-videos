#!/bin/bash
# Discord copy: Discord previews a video's FIRST FRAME (attached cover art alone does not show), so the copy opens on the
# thumbnail for 0.5 s (sound delayed to match), is sized to ~9.3 MB (under the 10 MB limit), and carries the thumbnail as cover art.
#   bash discord.sh film.mp4 thumb.jpg out-discord.mp4
set -e; src=$1; th=$2; out=$3; tmp=${out%.mp4}.tmp.mp4
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $src); vb=$(awk "BEGIN{v=int(9.3*8*1000/($dur+0.5))-175; if(v>2400)v=2400; print v}")
ffmpeg -v error -y -loop 1 -framerate 60 -t 0.5 -i $th -f lavfi -t 0.5 -i anullsrc=r=48000:cl=stereo -i $src \
  -filter_complex "[0:v]scale=1920:1080,format=yuv420p,setsar=1[v0];[2:v]format=yuv420p,setsar=1[v1];[v0][1:a][v1][2:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -b:v ${vb}k -maxrate $((vb*5/4))k -bufsize $((vb*2))k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart $tmp
th720=${th%.jpg}-720.jpg; ffmpeg -v error -y -i $th -vf scale=1280:720 -q:v 3 $th720
ffmpeg -v error -y -i $tmp -i $th720 -map 0 -map 1 -c copy -disposition:v:1 attached_pic $out && rm $tmp
echo "$out: $(du -h $out | cut -f1)"
