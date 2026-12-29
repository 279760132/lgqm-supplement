"""核验第067批另署对话、重写本与许可范围。"""
from difflib import SequenceMatcher
import argparse,csv,re,subprocess
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from urllib.parse import unquote

here=Path(__file__).resolve().parent
digest='c464fc0526934f3e3ca889f10cca56abb802d27bad5d9ca55782fc57fc9cdea8'
k='N0096'
chosen='045bf92401c304af9c8f7a426cbcf6bbded4c341f3c22d5ce100f8760d69667c'
old='3076c9b3a44f604ad421c3bb03f6af22ad266e454a1f5089bc500abc86a89c41'
appendix=['c5e75d8e9c99438d550453bc0edc02bfe5270a17bcc604f8fcc1c60e06af07b5']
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
    table=here/'release-067.csv'
    verify(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    verify(len(rows)==40,'证据段数')

    seen=[]
    for f in sorted(args.cloud.glob('review-[0-9][0-9][0-9].csv')):
        for x in read(f):
            if x.get('编号')==k and x.get('存本SHA256')==chosen:
                verify((x['非空白字符'],x['分件数'],x['附录数'])==('618','1','1'),k)
                seen.append(f.stem[-3:])
    if (args.cloud/'review-067.csv').exists():verify('067' in seen,'067选本指纹')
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


        value=raw['704196',66]
        verify(sha(value.encode())==old,'存本')
        body=value.splitlines()
        verify(len(body)==61 and body[0]=='……','边界')
        verify(all(body[h].startswith('甲：' if h%4==2 else '乙：') for h in range(2,61,2)),'十五轮')
        verify(body[6].endswith('"'),'字形')
        body[6]=body[6][:-1]+'”'
        verify(sha(nl(body))==chosen,'选本')
        verify([sha(nl(raw['704196',16].splitlines()[-3:]))]==appendix,'附录')
        if args.sjk:verify(value==nl(mirror['704196',52].splitlines()[8:]).decode(),'镜像')
        verify('尽管拿去' in raw['117150',1018] and 'WIKI' in raw['117150',1018],'答复对象')
        verify('要求' in raw['707385',16370] or '删掉' in raw['707385',16370],'作者请求')
        verify('相关章节已删除' in raw['707385',17168],'答复范围')
        print('已核',len(raw)+len(mirror),'段来源，含答复、原版及分件')
    archive=args.library.parent/'cloud' if args.library else args.archive
    if archive:
        for tag in seen:
            root=archive/tag/k
            full=(root/'02 整理正文.txt').read_bytes()
            verify(sha(full)==chosen and sha((root/'00 存本.txt').read_bytes())==old,k+' 私存')
            verify([p.read_bytes()for p in sorted((root/'分章').glob('*.txt'))]==[full],k+' 分件')
            verify([sha(p.read_bytes()) for p in sorted((root/'附录').glob('*.txt'))]==appendix,k+' 附录')
        print('已核校读本及分件',len(seen),'项')
    def overlap(a,b):
        return SequenceMatcher(None,a,b,autojunk=False).find_longest_match().size
    if args.library:
        r=archive/'048/2393/02 整理正文.txt'
        verify(sha(r.read_bytes())=='c2bad111196495d2b2a57885aa751c1b25c7fb6ddc3f0b95c84dff554902ad60','2393')
        original=norm(r.read_text(encoding='utf-8'))
        for row in rows:
            if not row['原节号']:continue
            h=row['1001项目件序'].zfill(4)
            p=next(args.library.glob('*总集/*/1001 */正文/'+h+' *txt'))
            verify(sha(p.read_bytes())==row['项目件SHA256'],h)
            tex=norm(p.read_text(encoding='utf-8'))
            verify('莫水' not in tex and tex.count('盛天仕')==int(row['盛天仕次数']),h)
            verify(overlap(tex,original)==int(row['项目对2393最长连续同文']),h)
            if args.sources:
                name,i=re.search(r'/([^/]+)\.md#L(\d+)-',row['出处']).groups()
                lines=raw[name,int(i)].splitlines()
                rawpart=norm(''.join(lines if name=='707385' else lines[6:]))
                verify('莫水' not in rawpart and rawpart.count('盛天仕')==int(row['盛天仕次数']),h)
                verify(overlap(rawpart,tex)==int(row['本源对项目最长连续同文']),h)
        print('项目1001九件与2393各自独立，指纹与对表结果相符')
        if args.sources or seen:
            target=norm(nl(body).decode() if args.sources else full.decode())
            for mask,size in [('*十三辑/分书/S0191 */02*txt',5),('*总集/历史底稿/21xx/2122 *txt',5),('*总集/*/1001 */正文/0051 *txt',2)]:
                verify(overlap(target,norm(next(args.library.glob(mask)).read_text(encoding='utf-8')))==size,mask)
            for rel,size in [('027/2122',5),('013/开工/2400',2),('060/N0088',2),('024/N0034',3),('024/N0047',2)]:
                verify(overlap(target,norm(next((archive/rel).glob('*整理正文.txt')).read_text(encoding='utf-8')))==size,rel)
            print('N0096近题及项目排重复算通过')
if __name__=='__main__':main()
