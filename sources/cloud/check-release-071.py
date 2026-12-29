"""核第071批两篇旧号与两份对照，按固定来源复算。"""
from argparse import ArgumentParser
from hashlib import sha256
from difflib import SequenceMatcher
from pathlib import Path
from functools import lru_cache
from urllib.parse import unquote
import csv, re, subprocess

here=Path(__file__).resolve().parent
digest='1bad1ef68b86e6cdd3dde4de27efad541d90f47dfba0a03024fac80a37c8cb2a'
orig={'2920': '5ad6f71759e8ee985f4a64391df79d78b21a7c11d3e11c92430125440d83fc7f', '2924': '74c109e270bfdd0ece62533ecb7a5d89c0b0f47ee921ddfd1d81d1758a0e674a', '2570': '65d4922eb43d03b550c2df3fa68370391542361d29d0280c3f207721c39f7856', '2567': '6951178d2c36b4acb886a5386881d0cf3cd2e6e59ee3e3d3fdaa850bce3dd8eb'}
chosen={'2920': (1003, 2, 0, '5ad6f71759e8ee985f4a64391df79d78b21a7c11d3e11c92430125440d83fc7f'), '2924': (1065, 2, 1, '1eb8f2e0005732249d20c0066ed4e0c31af40ab6d61f95ead79aab8dad7ced0c')}
a,b,c,d='2920','2924','2570','2567'
def check(ok,note):
    if not ok:raise ValueError(note)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def sha(data):return sha256(data).hexdigest()
def pack(lines):return ('\n'.join(lines)+'\n').encode()
def norm(data):return ''.join(x for x in data.decode() if x.isalnum()).casefold()
def length(data):return len(''.join(data.decode().split()))
def clean(s):return s.strip().replace("'''","").replace("''","").replace("[[","").replace("]]","")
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
def compare(raw):
    for k,data in raw.items():check(sha(data)==orig[k],k+' 总集')
    chosen_b=pack(raw[b].decode().splitlines()[2:])
    check(sha(chosen_b)==chosen[b][-1],b+' 除前情题签')
    check(longest(raw[a],raw[c])==4,'两本纪')
    check(longest(raw[a],pack(raw[c].decode().splitlines()[40:]))==3,'另署伪髡列传')
    check(longest(chosen_b,raw[d])==9,'两篇新闻')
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
    table=here/'release-071.csv'
    check(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    groups={k:sorted([x for x in rows if x['编号']==k and x['原起']],key=lambda x:int(x['原起'])) for k in orig}
    check(len(rows)==20 and sum(len(v)for v in groups.values())==11,'总集段数')
    for k in chosen:
        body=[x for x in groups[k]if x['用途']=='选本']
        check((sum(int(x['非空白字符'])for x in body),len(body),len(groups[k])-len(body))==chosen[k][:3],k+' 取舍')
    review=args.cloud/'review-071.csv'
    if review.exists():
        found=set()
        for x in read(review):
            k=x['编号']
            if k not in chosen:continue
            check(k not in found and (*[int(x[s])for s in ['非空白字符','分件数','附录数']],x['存本SHA256'])==chosen[k],k+' 当批选本')
            found.add(k)
        check(found==set(chosen),'审核缺号')
        print('两项当批审核记录通过')
    print('公开证据表通过，11段正文或题签，4处题录，5处署名范围')
    if args.sources:
        repos={'lgqm':args.sources[0],'beichao':args.sources[1],'lgqm-sjk':args.sjk}
        probed={};total=0
        for x in rows:
            k=x['编号']
            raw,i=fetch(repos,x['出处'],x['行段SHA256'])
            total+=1
            if x['镜像'] and args.sjk:
                mirror,_=fetch(repos,x['镜像'],x['镜像SHA256'])
                check(norm(mirror)==norm(raw),x['分件或核查事项']+' 镜像')
                total+=1
            if x['用途']=='题录':
                check(x['署名或答复者']in raw.decode()and '完结'in raw.decode(),k+' 题录')
            if not x['旧页取行']:continue
            src=raw.decode().splitlines()
            slots=[int(z)-i for z in x['旧页取行'].split(',')]
            check(all(0<=q<len(src)for q in slots),x['出处'])
            data=pack(['\n\n'.join(clean(src[z])for z in slots)])
            check(sha(data)==x['总集原段SHA256']and length(data)==int(x['非空白字符']),k+' 旧页转写')
            probed[k,int(x['原起'])]=data
        compare({k:b'\n'.join(probed[k,int(x['原起'])]for x in group) for k,group in groups.items()})
        print('复核固定来源',total,'处，四份总集及归一同文核验通过')
        repo=args.sources[1]
        ref=next(x['出处'].split('/blob/')[1][:40]for x in rows if '/beichao/' in x['出处'])
        results=subprocess.check_output(['git','-C',repo,'grep','-E','^(赵学浩|达济) 于 .*发表了',ref,'--','content/beichao']).decode().splitlines()
        check(len(results)==436 and len({s.split('.md:')[0]for s in results})==108 and all('.md:赵学浩 于 'in s for s in results),'同名发文签名')
        print('北朝固定备份同名发言头，108帖436条')
    if args.library:
        def get(k):
            return next(args.library.glob('*总集/历史底稿/*xx/'+k+' *txt')).read_bytes()
        compare({k:get(k)for k in orig})
        apart=get('2621')
        check(sha(apart)=='968b1f6cecb1190d2cb6fefa8413f65d136c6d31c3194cdd64a253e4081d1761','2621 总集')
        check(longest(pack(get(b).decode().splitlines()[2:]),apart)==6,'2924 与2621')
        print('两篇旧号、两篇对照及同署已制作品总集通过')
    if args.archive:
        for k in chosen:
            folder=args.archive/'071'/k
            raw=(folder/'00 存本.txt').read_bytes()
            ms=(folder/'02 整理正文.txt').read_bytes()
            check(sha(raw)==orig[k]and sha(ms)==chosen[k][-1],k+' 当批档案')
            parts=sorted((folder/'分章').glob('*.txt'))
            check(len(parts)==chosen[k][1]and b''.join(p.read_bytes()for p in parts)==ms,k+' 分章')
            ann=sorted((folder/'附录').glob('*.txt'))
            check([sha(p.read_bytes())for p in ann]==[x['总集原段SHA256']for x in groups[k]if x['用途']=='附录'],k+' 附录')
        print('两件存本、四个分章与一份前情题签通过')
if __name__=='__main__':main()
