# render_fairy.sh <workdir> : all shots at 720x1280, two at a time; restart-safe (skips frames already on disk). "name seconds last-frame step" (15 fps / step)
cd $1; mkdir -p f; printf '%s\n' "lens 4.0 60 1" "truth 4.9 74 1" "book 3.9 59 1" "pins 1.9 29 1" "dark 3.0 45 2" "cam 4.4 67 2" "beck 3.8 57 2" "book2 3.9 59 2" | xargs -P 2 -L1 sh -c 'v/bin/python /home/user/Jgcgcjhgfhgfgfh/inside-impossible/real/fairy.py a $0 f/$0_ 720 1280 12 $1 15 1-$2:$3 > f/$0.log 2>&1'
ls f/*.png | wc -l
