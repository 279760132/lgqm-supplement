"""复验北朝题设、作者原帖与另署异尾，核对现有存档中的限定答复。"""
import argparse,csv,re,subprocess
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from urllib.parse import unquote

here=Path(__file__).resolve().parent
digest='6be0a3d2b908ca0de0c8e34f92cbe8f75618fab8fd90a958f6999f76d0a8871d'
chosen={
'N0091':(105,'185e0f5f1babf93b75e2116d2ad5f50c7a1018f880eb3abdfa56de9cbc24832c'),
'N0092':(127,'56fe3f4a4eff0180a9ad452cae0551eaae0a00e01a94678be6cba515aeccce78'),
'N0093':(794,'147af9fd56af7108e0815b4fe4804ef84d96eb64f30815563e9807a9977f8238')}
alt='ce7d4c1efa9965f7607f4b4b7322404e5ce2c7a4d8501408e604fd4d90ce8139'
def verify(ok,where):
    if not ok:raise ValueError(where)
def norm(s):return ''.join(c for c in s if c.isalnum()).casefold()
def sha(b):return sha256(b).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
@lru_cache(None)
def source(repo,ref,path):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--sjk',type=Path,help='另核同帖镜像，须与 --sources 一起指定')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--library',type=Path)
    g.add_argument('--archive',type=Path)
    args=p.parse_args()
    if args.sjk and not args.sources:p.error('--sjk 须与 --sources 一起使用')
    table=here/'release-061.csv'
    verify(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    verify(len(rows)==35 and {x['编号'] for x in rows}==set(chosen)|{'2184','S0777'},'证据编号')
    seen={}
    for f in args.cloud.glob('review-[0-9][0-9][0-9].csv'):
        for x in read(f):
            k=x.get('编号')
            if k in chosen and x.get('存本SHA256')==chosen[k][1]:seen.setdefault(k,f.stem[-3:])
    print(f'证据表 {len(rows)} 段，公开历史可复验的选本 {len(seen)} 项')
    if args.sources:
        repos={'beichao':args.sources[1],'lgqm':args.sources[0],'lgqm-sjk':args.sjk}
        raw={};mirror={}
        for x in rows:
            url=x['出处']
            target,ref,path,i,j=re.fullmatch(r'https://github.com/lzjluzijie/(beichao|lgqm|lgqm-sjk)/blob/([0-9a-f]{40})/(.+)#L([0-9]+)-L([0-9]+)',url).groups()
            if not repos[target]:continue
            path=unquote(path)
            lines=source(repos[target],ref,path)
            verify(1<=int(i)<=int(j)<=len(lines),url)
            text='\n'.join(lines[int(i)-1:int(j)])+'\n'
            verify(sha(text.encode())==x['行段SHA256'],url)
            store=mirror if target=='lgqm-sjk' else raw
            store[Path(path).stem,int(i)]=text
        texts={'N0091':raw['610072',262].replace('曰："','曰：“'),
               'N0092':raw['660585',12],
               'N0093':raw['690187',14]+'\n'+raw['690187',26]}
        for k,(count,hashval) in chosen.items():
            text=texts[k]
            verify(sha(text.encode())==hashval and len(''.join(text.split()))==count,k)
        verify(sha(raw['610072',284].encode())==alt,'另署异尾')
        verify('忧国骑士' in raw['610072',252] and 'knifers' in raw['610072',278],'分署')
        verify('公众号' in raw['737303',4506] and '来源和作者' in raw['737303',4518],'剧本答复')
        verify('WIKI' in raw['733092',680] and '欢迎收录' in raw['733092',704],'Wiki答复')
        if args.sjk:
            for n,i,j in [('610072',262,228),('610072',284,246),('660585',12,12),('690187',14,14),('690187',26,26)]:
                verify(norm(raw[n,i])==norm(mirror[n,j]),n+' 镜像')
        for i,j in [(1176,591),(1224,619),(1250,651)]:
            verify(raw['733092',i].splitlines()[0]==raw['兖州佛事',j].splitlines()[0],'2184 旧页对照')
        if args.library:
            old=next(args.library.glob('*续校/未完*/2184 */02*txt')).read_text(encoding='utf-8-sig').splitlines()
            for i,j in [(1176,489),(1224,507),(1250,533)]:
                verify(raw['733092',i].splitlines()[0]==old[j-1],'2184 私存对照')
            print('2184旧选本同处核验通过')
        print('来源行段',len(raw)+len(mirror),'选本、异尾及限定授权对照通过')
    archive=args.library.parent/'cloud' if args.library else args.archive
    if archive:
        for k,tag in seen.items():
            root=archive/tag/k
            full=(root/'02 整理正文.txt').read_bytes()
            verify(sha(full)==chosen[k][1],k+' 私存')
            verify(b''.join(t.read_bytes() for t in sorted((root/'分章').glob('*.txt')))==full,k+' 分章')
            if k=='N0091':verify(sha((root/'附录/001.txt').read_bytes())==alt,'另署异尾原貌')
        print('私存整稿与分章核验',len(seen),'项')
if __name__=='__main__':main()
