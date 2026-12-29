"""核第073批三篇旧号、一篇改编及近题线索，按固定来源复算。"""
from argparse import ArgumentParser
from hashlib import sha256
from difflib import SequenceMatcher
from pathlib import Path
from functools import lru_cache
from urllib.parse import unquote
import csv, re, subprocess

here=Path(__file__).resolve().parent
digest='4fd70ff172d8bc971248403810599fbf0dd2d935d25c9f93c4dc8d8fcdb9b3d7'
orig={'2923': 'cf514204e6b8acf7a7f27052ecdc7937c3bf9ba25a8906d1cc0f9577b6499095', '2925': '319664c874e39a56f5ca0b2fa0681ff8034f2b41a7acc6338afc63697c17221b', '2929': 'abf89ead511cdb7d722147886cdb432b36b7fb2785be1a053d11013fe0fbd29e', 'S0827': 'f69f5e348d9faa60ad45fb99e24cbbcdb8e22f630a7e061e1ddadc82a2e8d5b0'}
chosen={'2923': (4652, 5, 0, 'dce31fc5cf4d8c93a3cf9b53612f64c5cc86bf72e246842a1c0fbd594471d869'), '2925': (1118, 2, 1, '319664c874e39a56f5ca0b2fa0681ff8034f2b41a7acc6338afc63697c17221b'), '2929': (1916, 2, 3, '7bcfa24ff0b62b923288f4658b88c096dacfb64dad4c7b1dfccd9fdaa7694d26'), 'S0827': (766, 1, 0, 'f69f5e348d9faa60ad45fb99e24cbbcdb8e22f630a7e061e1ddadc82a2e8d5b0')}
annexes={'2923': [], '2925': ['a292eb41a8bebc3e829478a622d063bfe45fd8a947a4f5413d9d44ccd208c530'], '2929': ['7db1ea9539eeac374d02091851d7616d2d1c42d6b680433125ac9142dd17a07b', 'cd130d4b09b43698db0a7ad8c1bc38bcc0e9bc3a9827b191e7801108b8e2937f', '79e5bd2ab2f1f36b244cc4abe786e295f40e04a035e126b664e6431bc7a62b93'], 'S0827': []}
a,b,c,d='2923','2925','2929','S0827'
def check(ok,note):
    if not ok:raise ValueError(note)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def sha(data):return sha256(data).hexdigest()
def pack(lines):return ('\n'.join(lines)+'\n').encode()
def norm(data):return ''.join(x for x in data.decode() if x.isalnum()).casefold()
def length(data):return len(''.join(data.decode().split()))
def clean(s):return s.strip("= ").replace("<center>","").replace("</center>","").replace("'''","").replace("''","").replace("[[","").replace("]]","").strip()
def longest(x,y):return SequenceMatcher(None,norm(x),norm(y),autojunk=False).find_longest_match().size
@lru_cache(None)
def source(repo,ref,path):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()
def fetch(repos,url,expected):
    name,ref,path,i,j=re.fullmatch(r'https://github.com/lzjluzijie/(lgqm|beichao|lgqm-sjk)/blob/([0-9a-f]{40})/([^#]+)#L(\d+)-L(\d+)', url).groups()
    lines=source(repos[name],ref,unquote(path))
    i,j=int(i),int(j)
    check(1<=i<=j<=len(lines),url)
    data=pack(lines[i-1:j])
    check(sha(data)==expected,url)
    return data,i
def revise(lines):
    z=lines.copy()
    for i,x,y in [(45,'出去吊','出去钓'),(45,'浅水鱼雷','浅水鱼类'),(45,'吊到','钓到'),(77,'察了个','查了个'),(79,'火冒','火帽'),(163,'有挖了一套','又挖了一套'),(177,'被成为','被称为')]:
        check(z[i-1].count(x)==1,'2923 改字位置')
        z[i-1]=z[i-1].replace(x,y)
    for i in [47,77,97,101,117,119,121,123,125,127,129,131,135,137,139,143,145,147,149,151,153]:
        z[i-1]+='。'
    return z
def verify_sources(args,rows):
    repos={'lgqm':args.sources[0],'beichao':args.sources[1],'lgqm-sjk':args.sjk}
    count=0
    blocks={k:[]for k in chosen}
    ref=None
    source_segments={}
    for x in rows:
        k=x['编号']
        data,i=fetch(repos,x['出处'],x['行段SHA256'])
        count+=1
        if x['镜像']:
            ref=x['出处'].split('/blob/')[1][:40]
            if args.sjk:
                alt,_=fetch(repos,x['镜像'],x['镜像SHA256'])
                check(norm(alt)==norm(data),x['出处']+' 镜像')
                count+=1
        if x['旧页取行']:
            ix=[int(t)-i for t in x['旧页取行'].split(',')]
            lines=data.decode().splitlines()
            check(all(0<=j<len(lines)for j in ix),k+' 行号')
            part=pack(['\n\n'.join(clean(lines[j])for j in ix)])
            check(sha(part)==x['存段SHA256'],k+' 存段')
            blocks[k].append(part)
        else:
            source_segments[k,x['用途'],i]=data
    original={k:b'\n'.join(parts)for k,parts in blocks.items()}
    check({k:sha(data)for k,data in original.items()}==orig,'四份存本')
    def post(i):return source_segments[c,'作者原帖',i].decode().splitlines()
    check('肥仔曙'in source_segments[a,'题录及边界',203].decode(),'另署')
    check('老老王'in source_segments[b,'题录及边界',36].decode(),'点名说明')
    check(post(18)==original[c].decode().splitlines()[:73]and post(94)[:3]==original[c].decode().splitlines()[74:77],'前畋史末段前')
    check('大样'in post(192)[-1]and '逆贼传'in post(192)[-3],'未完标记')
    check(source_segments[d,'转引',1666]==pack(original[d].decode().splitlines()[2:]),'起源考转引同文')
    check('super1854'in source_segments[d,'题录及边界',59].decode(),'另署边界')
    sel=original.copy()
    sel[a]=pack(revise(original[a].decode().splitlines()))
    sel[c]=pack(post(18)+['']+post(94))
    for k,ms in sel.items():
        check(sha(ms)==chosen[k][-1]and length(ms)==chosen[k][0],k+' 合稿')
        for x in rows:
            if x['编号']!=k or not x['旧页取行']:continue
            part=pack(ms.decode().splitlines()[int(x['原选起'])-1:int(x['原选止'])])
            check(sha(part)==x['选段SHA256']and length(part)==int(x['非空白字符']),k+' 选段')
    note=source_segments[b,'题录及边界',36].decode().split('<!--')[0].strip()
    check('老老王'in note and '我改编的'in note and '澳宋髡人起源考'in note,'2925 点名及改编范围')
    check([sha(pack([note]))]==annexes[b],'2925 原说明附录')
    print('固定来源',count,'处，已还原四份存本和十件选段')
    names={'海盗':2225,'黄汉民':700,'肥仔曙':682,'lzlaakkqq':0}
    match=subprocess.check_output(['git','-C',args.sources[1],'grep','-E','^('+'|'.join(names)+') 于 .*发表了',ref,'--','content/beichao']).decode().splitlines()
    check(len({line.split('.md:')[0]for line in match})==687,'同名帖数')
    for by,total in names.items():
        check(sum('.md:'+by+' 于 'in line for line in match)==total,by+' 发言头')
    print('已核687帖的署名发言头')
def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--sjk',type=Path)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--library',type=Path)
    g.add_argument('--archive',type=Path)
    args=p.parse_args()
    if args.sjk and not args.sources:p.error('--sjk 与 --sources 一起使用')
    table=here/'release-073.csv'
    check(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    check(len(rows)==34 and sum(bool(x['旧页取行'])for x in rows)==10,'证据与选段数')
    review=args.cloud/'review-073.csv'
    if review.exists():
        seen=set()
        for x in read(review):
            k=x['编号']
            if k not in chosen:continue
            check(k not in seen and (*[int(x[s])for s in ['非空白字符','分件数','附录数']],x['存本SHA256'])==chosen[k],k+' 当批选本')
            if k==b:
                check(x['分类']=='A'and x['可开始制作']=='是'and x['署名']=='lzlaakkqq'and x['附录数']=='1','2925 署名、资格和开篇附录')
            seen.add(k)
        check(seen==set(chosen),'审核缺号')
        print('当批四份审核记录通过')
    print('公开证据表通过，共34条，10个分件')
    if args.sources:verify_sources(args,rows)
    if args.library:
        for k in (a,b,c):
            raw=next(args.library.glob('*总集/历史底稿/*xx/'+k+' *txt')).read_bytes()
            check(sha(raw)==orig[k],k+' 总集')
        folder=next(args.library.glob('*续校/*文/2929*'))
        check(sha((folder/'02 正文.txt').read_bytes())==chosen[c][-1],'既有续校本')
        check(sha((folder/'01 卷首.txt').read_bytes())==annexes[c][0],'卷首')
        check(pack(raw.decode().splitlines()[-1:])==(folder/'05 对照旧稿.txt').read_bytes(),'旧末段')
        print('总集旧号及前畋史续校正文、卷首、旧末段通过')
    if args.archive:
        for k in chosen:
            folder=args.archive/'073'/k
            raw=(folder/'00 存本.txt').read_bytes()
            ms=(folder/'02 整理正文.txt').read_bytes()
            check(sha(raw)==orig[k]and sha(ms)==chosen[k][-1],k+' 当批档案')
            parts=sorted((folder/'分章').glob('*.txt'))
            check(len(parts)==chosen[k][1]and b''.join(q.read_bytes()for q in parts)==ms,k+' 分章')
            check([sha(q.read_bytes())for q in sorted((folder/'附录').glob('*.txt'))]==annexes[k],k+' 附录')
        print('私存四份选稿、分件和附录通过')
if __name__=='__main__':main()
