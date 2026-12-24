#!/bin/bash
# Cloud Girl x Eclipse, clip 1 (booth reaction). One uncut take from the campaign Drive; only text is added (no music, SFX, VO or AI, per the brief).
set -e; SRC=$1; OUT=$2; T=$(mktemp -d); A=80.4; L=19.2
cat > $T/t.js <<'J'
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const S=(h,top,fs)=>`<div style="position:absolute;left:70px;right:70px;top:${top}px;text-align:center;font:800 ${fs}px/1.16 Inter,'Noto Color Emoji';color:#fff;-webkit-text-stroke:12px #111;paint-order:stroke fill;filter:drop-shadow(0 4px 8px rgba(0,0,0,.45))">${h}</div>`;
for(const [n,h] of Object.entries({h1:S('wait till you see<br>what she’s looking at 😳',215,76),h2:S('she’s not acting…<br>she IS Cloud Girl 🥹☁️',215,76),m:S('CLOUD GIRL ☁️ in theaters January 8',1500,46)})){await p.setContent(`<body style="margin:0;background:transparent">${h}</body>`);await p.waitForTimeout(300);await p.screenshot({path:process.argv[2]+'/'+n+'.png',omitBackground:true});}
await b.close()})()
J
node $T/t.js $T
M=$(ffmpeg -hide_banner -nostats -ss $A -t $L -i "$SRC" -vn -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | python3 -c "
import sys,json;s=sys.stdin.read();j=json.loads(s[s.rindex('{'):s.rindex('}')+1]);print(f\"measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}\")")
ffmpeg -v error -y -ss $A -t $L -i "$SRC" -i $T/h1.png -i $T/h2.png -i $T/m.png -filter_complex "[0:v][1:v]overlay=enable='lt(t,8.9)'[a];[a][2:v]overlay=enable='gte(t,8.9)'[b];[b][3:v]overlay,format=yuv420p[v];[0:a]loudnorm=I=-14:TP=-1.5:LRA=11:$M,afade=in:d=0.03,afade=out:st=18.9:d=0.3,aresample=48000[au]" -map "[v]" -map "[au]" -c:v libx264 -crf 17 -preset medium -c:a aac -b:a 256k -movflags +faststart "$OUT"
rm -r "${T:?}"
