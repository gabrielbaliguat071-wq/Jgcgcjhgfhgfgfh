#!/bin/bash
# Render Guess-<id> comps to out/final/<id>.mp4 (-14 LUFS two-pass). Usage: .work/render_byb27.sh id1 id2 ...
cd "$(dirname "$0")/../viral-short"
B=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
BD=${BUNDLE:-/tmp/claude-0/vbundle}
rm -rf $BD; npx remotion bundle src/index.ts --out-dir=$BD --log=error >/dev/null 2>&1
mkdir -p out/final
for id in "$@"; do
  npx remotion render $BD Guess-$id out/raw_$id.mp4 --concurrency=4 --browser-executable=$B --log=error || { echo "RENDERFAIL $id"; continue; }
  # guideline anti view-jail: speed + pitch up 1.05x; light denoise (finishing touch)
  ffmpeg -v error -y -i out/raw_$id.mp4 -vf "setpts=PTS/1.05,hqdn3d=1.2:1.2:4:4" -af "aresample=48000,asetrate=50400,aresample=48000" -r 30 -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 256k out/sp_$id.mp4 && mv out/sp_$id.mp4 out/raw_$id.mp4
  J=$(ffmpeg -hide_banner -i out/raw_$id.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
  g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
  ffmpeg -v error -y -i out/raw_$id.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 -c:a aac -b:a 192k -map_metadata -1 out/final/$id.mp4
  rm out/raw_$id.mp4; echo "DONE $id $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/final/$id.mp4)s"
done
echo ALLDONE
