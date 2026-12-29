"""核验第066批另署改编、镜像及同题线索。"""
from difflib import SequenceMatcher
import argparse,csv,re,subprocess
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from urllib.parse import unquote

here=Path(__file__).resolve().parent
digest='6bc0b6852dc2154586513aa0bc0f7855fbc51eb926e3a88f1f9627048eec0cd2'
k='N0095'
chosen='713988b83b02338fa055d9bcd59c50a5e3f7b7985ae8489c854e866be2507884'
old='c3d736cbfc4f5bb51aad8b33442f6b3db63031f86a57b47167f6e567543e7820'
appendix=['13c55008cb2409b405e170c500da3759d7d9339bb63f4ba981a05468f26d252f', '7714a4f4b2ce99c862f145ca533c22f273518f8dffb67e321a49fc8fd69aa0e3', '3b1c18905b0fa3df4c0e72a19c751ddf492ba9f16e077638a17287dc54089a8c']
def nl(lines):return ('\n'.join(lines)+'\n').encode()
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
    table=here/'release-066.csv'
    verify(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    verify(len(rows)==26,'证据段数')

    seen=[]
    for f in sorted(args.cloud.glob('review-[0-9][0-9][0-9].csv')):
        for x in read(f):
            if x.get('编号')==k and x.get('存本SHA256')==chosen:
                verify((x['非空白字符'],x['分件数'],x['附录数'])==('375','1','3'),k)
                seen.append(f.stem[-3:])
    if (args.cloud/'review-066.csv').exists():verify('066' in seen,'066选本指纹')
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

        def n(i):return raw['751693',i]
        value=n(2896)+'\n'+n(2900)
        verify(sha(value.encode())==old,'存本')
        body=n(2900).splitlines()
        verify(body[12].endswith('？') and body[14].startswith('细谈之下'),'闭引衔接')
        body[12]+='”'
        verify(sha(nl(body))==chosen,'选本')
        verify([sha(x.encode())for x in (n(2896),nl(n(2968).splitlines()[-1:]).decode(),nl(n(3014).splitlines()[-5:]).decode())]==appendix,'附录')
        verify('魏如山' in n(2900) and '魏如山' in n(3014) and '魏如图' in n(1146),'姓名')
        verify('微博' in n(2968) and '请允许我转载' in n(2990) and '无所谓' in n(2990),'答复对象')
        if args.sjk:
            def m(i):return mirror['751693',i].splitlines()
            verify(value.split()!=[] and ''.join(value.split())==''.join(''.join(m(2678)[6:]).split()),'镜像署名及原稿')
            verify(''.join(n(3014).splitlines()[-1].split())==''.join(m(2790)[-1].split()),'异结尾')
        x=norm(raw['603831',86])
        y=norm(raw['0109',58])
        verify(len(x)==len(y)==1587 and all(t not in x for t in ('鳗鱼','洪璜楠')),'同题辨析')
        verify([(i,a,b)for i,(a,b)in enumerate(zip(x,y),1)if a!=b]==[(303,'的','地'),(1370,'得','的'),(1386,'得','的'),(1471,'的','地')],'引文四处')
        print('复核原始行段',len(raw)+len(mirror),'段，另署稿、附记及同题对照通过')
    archive=args.library.parent/'cloud' if args.library else args.archive
    if archive:
        for tag in seen:
            root=archive/tag/k
            full=(root/'02 整理正文.txt').read_bytes()
            verify(sha(full)==chosen and sha((root/'00 存本.txt').read_bytes())==old,k+' 私存')
            verify([p.read_bytes()for p in sorted((root/'分章').glob('*.txt'))]==[full],k+' 分件')
            verify([sha(p.read_bytes()) for p in sorted((root/'附录').glob('*.txt'))]==appendix,k+' 附录')
        print('已核校读本及分件',len(seen),'项')
    if args.library and (args.sources or seen):
        target=norm(nl(body).decode() if args.sources else full.decode())
        def match(pattern):
            p=next(args.library.glob(pattern))
            return SequenceMatcher(None,target,norm(p.read_text(encoding='utf-8-sig')),autojunk=False).find_longest_match().size
        verify([match('*总集/*/2003 */正文/'+h+' *txt')for h in ('0035','0049','0050')]==[3,4,3],'2003交叉比对')
        verify(match('*总集/历史底稿/25xx/2579 *txt')==4,'母案交叉比对')
        print('跨稿交叉比对通过')
if __name__=='__main__':main()
