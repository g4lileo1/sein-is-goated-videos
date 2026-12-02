#!/bin/bash
# Master a mix and mux it onto its picture: -14 LUFS integrated, true peak <= -1 dBTP MEASURED AFTER the AAC encode.
#   bash master.sh mix.wav picture.mp4 out.mp4
# Two-pass loudnorm, then a limiter at 4x oversampling (catches inter-sample peaks); if the finished file still measures above
# -1 dBTP, it re-masters 1 dB lower (up to 3 tries). Prints integrated loudness and true peak of the result.
set -e; mix=$1; pic=$2; out=$3; m=${mix%.wav}_master.wav; lim=0.68
# Peaky mixes (a voice-over, loud clicks) cannot reach -14 LUFS in loudnorm's linear mode: it falls back to dynamic mode and
# lands about 1 dB short. Then pre-limit the peaks first, just enough that the linear gain fits under -1.5 dBTP.
J0=$(ffmpeg -hide_banner -i $mix -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
I0=$(echo "$J0" | grep '"input_i"' | sed 's/.*: "\(.*\)".*/\1/'); TP0=$(echo "$J0" | grep '"input_tp"' | sed 's/.*: "\(.*\)".*/\1/')
pl=$(awk "BEGIN{g=-14-($I0); c=20*log($lim)/log(10)-.5-g; if($TP0+g>-1.5 && c<$TP0) print exp(log(10)*c/20); else print 0}")   # peaks land under the final limiter
if [ "$pl" != "0" ]; then
  pre=${mix%.wav}_prelim.wav
  ffmpeg -v error -y -i $mix -af "aresample=192000,alimiter=limit=$pl:attack=1:release=60:level=disabled,aresample=48000" -ar 48000 -c:a pcm_f32le $pre
  echo "pre-limited the peaks to $(awk "BEGIN{print 20*log($pl)/log(10)}") dBFS so the loudness gain stays linear"; mix=$pre
fi
for try in 1 2 3; do
  J=$(ffmpeg -hide_banner -i $mix -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p'); g(){ echo "$J" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
  ffmpeg -v error -y -i $mix -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=192000,alimiter=limit=$lim:attack=1:release=40:level=disabled,aresample=48000" -ar 48000 $m
  ffmpeg -v error -y -i $pic -i $m -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart $out
  S=$(ffmpeg -hide_banner -i $out -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary/,$p'); tp=$(echo "$S" | grep Peak | awk '{print $2}'); I=$(echo "$S" | grep ' I:' | awk '{print $2}')
  awk "BEGIN{exit !($tp <= -1.0)}" && break
  lim=$(awk "BEGIN{print $lim*0.89}")
done
echo "$out: $I LUFS, true peak $tp dBTP"
