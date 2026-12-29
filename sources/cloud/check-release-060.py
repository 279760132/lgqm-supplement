"""复验北朝回帖选本和另署转引。默认只读同目录证据表，可增验原仓库与私有存档。"""
import argparse,csv,re,subprocess
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from difflib import SequenceMatcher

here=Path(__file__).resolve().parent
digest='b52233ac375f3a6415a5b6cfdb3e0ddd72ab08ca432eb57883b8829e110540f5'
chosen={
'N0087':('545187',796,943,'56f182fd36eae3050c4e8ed26bf2e9324fd3b0828e518f31b7da656f6a11b557'),
'N0088':('125419',312,146,'602a9d0144ac2bddfad848c4e00cd982b3f17f203560b3a416f2a8983cf653bb'),
'N0089':('625027',540,966,'815a9df0deb85d12b8cc00cdd73b6fc0cf317c03d76c8a17f7dca9eeebb282d8'),
'N0090':('70545',54,119,'199715d714ff50747c9bd38fcf17549dfd6cf7e5c74086ddb40429d1c7789f3f')}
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
    table=here/'release-060.csv'
    verify(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    verify(len(rows)==26 and {x['编号'] for x in rows}==set(chosen)|{'2001'},'证据编号')
    seen={}
    for f in args.cloud.glob('review-[0-9][0-9][0-9].csv'):
        for x in read(f):
            k=x.get('编号')
            if k in chosen and x.get('存本SHA256')==chosen[k][3]:seen.setdefault(k,f.stem[-3:])
    print(f'证据表 {len(rows)} 段，公开历史可复验的选本 {len(seen)} 项')
    if args.sources:
        repos={'beichao':args.sources[1],'lgqm':args.sources[0],'lgqm-sjk':args.sjk}
        raw={}
        for x in rows:
            url=x['出处']
            target,ref,path,i,j=re.fullmatch(r'https://github.com/lzjluzijie/(beichao|lgqm|lgqm-sjk)/blob/([0-9a-f]{40})/(.+)#L([0-9]+)-L([0-9]+)',url).groups()
            if not repos[target]:continue
            lines=source(repos[target],ref,path)
            verify(1<=int(i)<=int(j)<=len(lines),url)
            text='\n'.join(lines[int(i)-1:int(j)])+'\n'
            verify(sha(text.encode())==x['行段SHA256'],url)
            raw[Path(path).stem,int(i)]=text
        for k,(n,i,count,hashval) in chosen.items():
            text='\n'.join(s.strip() for s in raw[n,i].splitlines())+'\n'
            verify(sha(text.encode())==hashval and len(''.join(text.split()))==count,k)
        if args.sjk:
            for n,i,j in [('545187',796,692),('125419',312,282),('625027',540,474)]:
                verify(norm(raw[n,i])==norm(raw[n,j]),n+' 镜像')
        early=raw['622327',1770]
        last=raw['625027',540]
        verify(early==raw['620307',6166],'初版')
        verify(len(early.splitlines())==len(last.splitlines())==27,'演说行数')
        verify([i for i,(x,y) in enumerate(zip(early.splitlines(),last.splitlines()),540) if x!=y]==[560,562,564,566],'修订位置')
        for n,t,longest in [('0067',156,81),('0068',8,65)]:
            match=SequenceMatcher(None,norm(raw[n,t]),norm(raw['545187',796]),autojunk=False)
            verify(match.find_longest_match().size==longest,n+' 正篇对照')
        first=norm(''.join(raw['617997',120].splitlines()[4:]))
        again=norm(''.join(raw['619257',92].splitlines()[2:]))
        verify(len(first)==930 and first==again and '江南烽火' in raw['619257',174],'另署转引')
        if args.library:
            text=next(args.library.glob('*总集/原卷与补遗/2001 */正文/0003*txt')).read_text(encoding='utf-8-sig')
            verify(first in norm(text),'2001 第三章')
            print('转引与项目2001第三章核对通过')
        print('来源行段',len(raw),'选本、修订及正篇对照通过')
    archive=args.library.parent/'cloud' if args.library else args.archive
    if archive:
        for k,tag in seen.items():
            root=archive/tag/k
            full=(root/'02 整理正文.txt').read_bytes()
            verify(sha(full)==chosen[k][3],k+' 私存')
            verify(b''.join(t.read_bytes() for t in sorted((root/'分章').glob('*.txt')))==full,k+' 分章')
        print('私存整稿与分章核验',len(seen),'项')
if __name__=='__main__':main()
