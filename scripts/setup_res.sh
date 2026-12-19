#!/bin/bash
# Rebuild viral-short/public/res (VverPaldo assets) in a fresh container. Usage: scripts/setup_res.sh
# Songs/SFX/overlays come from the editing-resources Drive folder; m_* SFX and iOS emoji come from public/ in this repo.
set -e
cd "$(dirname "$0")/.."
R=viral-short/public/res; T=$(mktemp -d); mkdir -p "$R/emoji" "$T/songs"
while read -r n i; do
  [ -z "$n" ] && continue
  case "$n" in brevis*|funkabn*|montagem*|phonk*|empire*|sentamento*) d="$T/songs";; *) d="$T";; esac
  curl -sSL --retry 3 -o "$d/$n" "https://drive.usercontent.google.com/download?id=$i&export=download&confirm=t"; sleep 2
done <<'LIST'
s_awk.mp3 1kobWgbFJdGV0Ny-S1LavtmAq5pmDLkSl
s_wow.mp3 1dh2Cn8vrjYwyz1n76JbMwR0nueZCVz2p
s_camflash.mp3 1L-uij2rVPJuVzNNA1OZApurT4JiE2zCA
flash.mp3 1K_OZZ-SCT5x0EvmAQJLNe1hMMOjRlkr_
s_huh.mp3 1wrXq-LobaZzTwrivZcP9nmbuz_uFafLU
arrow.png 1Gz8-pCI2gKygi6_PcKX9PA3cZ3zn2ZuE
s_correct.mp3 1fb36v3Jzo65CqEcFbGZKWNnRhZLispr-
s_ding.mp3 1GPSniC74MZLMo9kpJNEmHnLC5nScNEp6
s_fahhh.mp3 1oECCNnXY8VPgB5C7QNzJfoUvQemwSC_s
pop.mp3 1lHklSbNROAZE-qOJMiBnJkyA4dCSUYMW
riser.mp3 1F4T5NR0Ju2beYYZNAy9EijiYwxbrujao
rizz.mp3 1vsgSMBvPq85QPEkao2zfqU7hMScC59HB
shock.mp3 1XOQ4XNBY5NXgGSbBVlvIFdjcAD56EY4F
skull.png 1C_Vumd708FESqLvu74azPcpuy1lMf0ym
suspense.mp3 1nFDInsjTFsnOiMb6trb0TAghyS32XJRT
s_whoosh.mp3 18T0W9aTMZj6hIFlrW5186a8fr3tFbnvq
greenflash2.mp4 1qBaT8hMm9ObSKwVvCNEeues2VEXdTHnt
cashfall.mp4 1BHpidqRiQZ6iDPPjjQJFpLrk_N87mmlk
brevis.mp3 12UfBSPTJVXv26mzgP2OxNpnkMZrEJPM0
funkabn.mp3 16lLYwyPEEikiRUt9tukxxRkPkD6o_jEN
montagem.mp3 1w_7aqIRMsQU9hJOI1dfNnUed-jmjovr-
phonk.mp3 1L5Rb0Zp4zvDv-XaVyCugmEbRHb2q3E5r
empire.mp3 1H875vsQyqpXvsRcIwShbKk7MwiDiM1tL
sentamento.mp3 1_Vc5zd_jgQTTvIOQnSk3aolzpWtLX7zX
LIST
for f in "$T"/songs/*.mp3; do ffmpeg -v error -y -i "$f" -af loudnorm=I=-20:TP=-2 -ar 44100 -b:a 192k "$R/$(basename "$f" .mp3)_n.mp3"; done
cp "$T"/*.* "$R/"
for f in public/sfx/*.mp3; do cp "$f" "$R/m_$(basename "$f")"; done
cp public/emoji-ios/*.png "$R/emoji/"
cp public/Montserrat-Black.woff2 "$R/"; cp public/fonts/inter-latin-700-normal.woff2 "$R/Inter-Bold.woff2"; cp public/fonts/cinzel-700-normal.woff2 "$R/Cinzel-Bold.woff2"
(cd viral-short && npm install --no-audit --no-fund)
pip install -q faster-whisper
echo "res ready: $(ls "$R" | wc -l) files"
