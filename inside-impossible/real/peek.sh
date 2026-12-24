# peek.sh <workdir> <spp> shot:sec:frame ... -> v.png contact sheet of quick stills
cd $1; P=$2; shift 2; rm -f pk_*.png; for a in "$@"; do IFS=: read s d f <<<$a; echo "$s $d $f"; done | xargs -P 3 -L1 sh -c 'v/bin/python /home/user/Jgcgcjhgfhgfgfh/inside-impossible/real/fairy.py a $0 pk_$0_ 405 720 '$P' $1 15 $2 >pk_$0.log 2>&1; grep -E "Error|line " pk_$0.log | grep -v Depre | tail -4'
python3 -c "
from PIL import Image;import glob
f=sorted(glob.glob('pk_*.png'));S=Image.new('RGB',(405*4,720*((len(f)+3)//4)))
[S.paste(Image.open(x),(i%4*405,i//4*720)) for i,x in enumerate(f)];S.save('v.png');print(f)"
