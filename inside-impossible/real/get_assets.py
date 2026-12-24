import json,urllib.request as U,os,sys
from concurrent.futures import ThreadPoolExecutor as T
def g(u):return U.urlopen(U.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=60).read()
def tex(n,r='4k'):
    j=json.loads(g(f'https://api.polyhaven.com/files/{n}'));o=[]
    for k in('Diffuse','nor_gl','Rough','Displacement'):
        if k in j:
            q=j[k].get(r) or j[k]['2k'];e='jpg' if 'jpg' in q else 'png';p=f'a/{n}_{k}.{e}'
            if not os.path.exists(p):open(p,'wb').write(g(q[e]['url']))
            o.append(p)
    return n,o
def hdr(n,r='4k'):
    p=f'a/{n}.hdr'
    if not os.path.exists(p):open(p,'wb').write(g(json.loads(g(f'https://api.polyhaven.com/files/{n}'))['hdri'][r]['hdr']['url']))
    return n,os.path.getsize(p)
def mod(n,r='2k'):
    q=json.loads(g(f'https://api.polyhaven.com/files/{n}'))['blend'][r]['blend'];d=f'a/{n}';os.makedirs(d,exist_ok=True);open(f'{d}/{n}.blend','wb').write(g(q['url']))
    for k,v in q.get('include',{}).items():
        p=os.path.normpath(f'{d}/{k}');assert p.startswith(d+'/');os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(g(v['url']))
    return n
os.makedirs('a',exist_ok=True)
J=[(tex,x) for x in('brown_mud_dry','dry_ground_rocks','rusty_metal_02','wood_table_worn','brown_planks_05')]+[(hdr,x) for x in('kloofendal_48d_partly_cloudy_puresky','qwantani_late_afternoon','goegap')]+[(mod,x) for x in('grass_bermuda_01','sand_rocks_small_01','wooden_axe_03')]
def run(a):
    try:return a[0](a[1])
    except Exception as e:return a[1],repr(e)[:120]
for r in T(6).map(run,J):print(r)
