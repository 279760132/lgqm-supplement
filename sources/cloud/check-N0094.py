"""复验北朝644557回帖的作者、正文、自注、读者联想和他人回引。"""
import argparse,csv,re,subprocess
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
here=Path(__file__).resolve().parent
expected='8a9c9d56013002e2d389625f1b1355e6f1a98545079b515c108d5b94c9b11e4f'
orig='bc34f4892fffcf58f14a3765886b49b98ece049039f587003d1d5033d72b1b00'
def verify(ok,msg):
    if not ok:raise ValueError(msg)
def sha(data):return sha256(data).hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
@lru_cache(None)
def git(repo,ref,file):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+file]).decode().splitlines()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cloud',type=Path,default=here)
    p.add_argument('--sources',type=Path,nargs=2,metavar=('LGQM','BEICHAO'))
    p.add_argument('--sjk',type=Path)
    g=p.add_mutually_exclusive_group()
    g.add_argument('--library',type=Path)
    g.add_argument('--archive',type=Path)
    args=p.parse_args()
    if args.sjk and not args.sources:p.error('须先指定 --sources')
    path=here/'attribution-N0094.csv'
    verify(sha(path.read_bytes())=='c799a0afd6b78e86d00237cdf6c2e40ec7a10bc84ddbe94fb915b8f1c717a159','证据表')
    rows=read(path)
    verify(len(rows)==8 and len({x['发言者']for x in rows})==4,'角色')
    seen=set()
    for f in args.cloud.glob('review-[0-9][0-9][0-9].csv'):
        if any(x.get('编号')=='N0094' and x.get('存本SHA256')==expected for x in read(f)):
            seen.add(f.stem[-3:])
    print('N0094证据表8条，匹配公开登记',len(seen),'批')
    if args.sources:
        repo={'beichao':args.sources[1],'lgqm-sjk':args.sjk}
        raw={}
        for x in rows:
            host,ref,file,i,j=re.fullmatch(r'https://github.com/lzjluzijie/(beichao|lgqm-sjk)/blob/([0-9a-f]{40})/(.+)#L([0-9]+)-L([0-9]+)',x['出处']).groups()
            if not repo[host]:continue
            lines=git(repo[host],ref,file)
            segment=('\n'.join(lines[int(i)-1:int(j)])+'\n').encode()
            verify(sha(segment)==x['行段SHA256'],i)
            raw[int(i)]=segment
        verify('停车坐爱九九改 于 'in raw[128].decode(),'署名')
        verify('xuelindiao 于 'in raw[140].decode()and '逃学威龙'in raw[140].decode()and '逃学威龙'not in raw[136].decode(),'读者意见')
        verify('铁血龙骑 于 'in raw[164].decode()and '> 停车坐爱九九改 发表于'in raw[164].decode(),'回引')
        verify(sha(raw[130])==expected and sha(raw[130]+b'\n'+raw[136])==orig,'底稿及正文')
        text=raw[130].decode()
        verify(len(''.join(text.split()))==517 and len([v for v in text.splitlines()if v])==3,'段落及字数')
        verify(all(x in text for x in ['文澜书院','XX书院','kb','233','幕敏']),'原字')
        if args.sjk:
            for i,j in [(128,122),(140,134)]:
                primary=raw[i]if i==140 else raw[128]+b'\n'+raw[130]+b'\n'+raw[136]
                verify(''.join(primary.decode().split())==''.join(raw[j].decode().split()),j)
        print('复验来源段',len(raw))
    archive=args.library.parent/'cloud' if args.library else args.archive
    if archive:
        for tag in seen:
            folder=archive/tag/'N0094'
            verify(sha((folder/'00 存本.txt').read_bytes())==orig,'存稿')
            verify(sha((folder/'02 整理正文.txt').read_bytes())==expected,'选本')
            verify(sha((folder/'分章/001.txt').read_bytes())==expected,'分章')
            verify(sha((folder/'附录/001.txt').read_bytes())==rows[3]['行段SHA256'],'附录')
if __name__=='__main__':main()
