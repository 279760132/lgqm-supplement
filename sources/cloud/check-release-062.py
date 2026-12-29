"""复核2542首案两源逐段对齐、另作局部同文与未取稿命中。"""
import argparse,csv,re,subprocess
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from urllib.parse import unquote

here=Path(__file__).resolve().parent
digest='791aff8e43cd26e1a0c53b52e0534e0e24a103e28475b4e3faca8f7859f97e00'
chosen={'2542':(23950,'092f39ef98b958e91c0a80547d833f73e93a8f10b201e0516fb87f2a9f764a84')}
old='533c5979b13cf91b09d043af5cdd85ab985fe6f1bc14cfac49fd34a2c83e5eae'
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
    table=here/'release-062.csv'
    verify(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    verify(len(rows)==26,'证据段数')
    col=here/'collation-2542.csv'
    verify(sha(col.read_bytes())=='a7def2e705faa2050828803b7659f4982fecc19fd28d2cb152c61223f7d89850','分段表变更')
    pairing=read(col)
    verify([int(x['旧稿行'])for x in pairing]==list(range(1,414,2)),'207段原顺序')
    verify([int(x['选本行'])for x in pairing if x['选本行']]==list(range(1,398,2)),'199段选本顺序')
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
        w=raw['法学会二三事',38].splitlines()
        n=source(repos['beichao'],'d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa','content/beichao/672008.md')
        verify('曾卷首案完结' in n[3] and '停更' in n[1855] and '法学会二三事' in raw['683200',10],'分案')
        def clean(s):return re.sub(r'\s+','',s.replace("'''","").replace('**',''))
        original={};selected=[];annex={};parts={}
        for x in pairing:
            i=int(x['旧稿行'])
            v=w[int(x['旧页行'])-38].strip().replace("'''","")
            verify(sha(nl([v]))==x['旧稿行SHA256'],i)
            original[i]=v
            if x['北朝正文行']:
                j=int(x['北朝正文行'])
                a=int(x['北朝署名行'])
                verify(n[a-1].startswith('黑屋里的粗胚 于 ')and '---------'not in n[a-1:j],a)
                z=n[j-1]
                verify(sha(nl([z]))==x['北朝行SHA256'],j)
                if i==77:verify(clean(v)!=clean(z),'董时叶异文')
                elif i==379:verify(clean(original[377]+v)==clean(z),'合段')
                elif i!=377:verify(clean(v+('”' if i==161 else ''))==clean(z),j)
            else:verify(i in [1,79],i)
            if x['选本行']:
                selected.append(v+('”' if i in (71,161) else ''))
                parts.setdefault(x['分件'],[]).append(selected[-1])
            else:annex.setdefault(x['分件'],[]).append(v)
        def blob(values):return nl(['\n\n'.join(values)])
        verify(sha(blob(original.values()))==old,'历史原稿')
        verify(sha(blob(selected))==chosen['2542'][1] and len(''.join(blob(selected).decode().split()))==23950,'首案全稿')
        verify(len(parts)==11 and len(annex)==3,'分件')
        other=raw['广州系列反革命案件大审判',101]
        verify(norm(other)==norm(raw['683200',124]),'2378两源同文')
        if args.sjk:
            for i,j in [(4,4),(256,254),(1640,1506),(1856,1704)]:
                verify(norm(n[i-1])==norm(mirror['672008',j]),j)
        from difflib import SequenceMatcher
        master=norm(blob(selected).decode())
        canon='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
        for chapter,length in [(31,15),(234,477),(235,184),(236,323),(237,237),(241,151)]:
            reference=norm(''.join(source(repos['lgqm'],canon,f'content/0007/{chapter:04}.md')))
            verify(SequenceMatcher(None,master,reference,autojunk=False).find_longest_match(0,len(master),0,len(reference)).size==length,chapter)
        if args.library:
            p=next(args.library.glob('*补稿*/注记分离/2378 */04*txt'))
            verify(sha(p.read_bytes())=='557bc0c98b93e7f9a8feabd2765f4ff19ad709b8013636c972adee178201e703','2378存本')
            txt=p.read_text()
            verify(norm(other)==norm(''.join(txt.splitlines()[48:63])),'2378对应范围')
            blocks=SequenceMatcher(None,norm(''.join(original.values())),norm(txt),autojunk=False).get_matching_blocks()
            verify([x.size for x in blocks if x.size>=15]==[19,409,613],'2378同文')
        print('来源行段',len(raw)+len(mirror),'逐段复原207段，主选199段，另附8段')
    archive=args.library.parent/'cloud' if args.library else args.archive
    if archive:
        for k,tag in seen.items():
            root=archive/tag/k
            full=(root/'02 整理正文.txt').read_bytes()
            verify(sha(full)==chosen[k][1] and sha((root/'00 存本.txt').read_bytes())==old,k+' 私存')
            split=sorted((root/'分章').glob('*.txt'))
            verify(len(split)==11 and b''.join(t.read_bytes() for t in split)==full,k+' 分章')
            if args.sources:
                for key,data in annex.items():
                    verify((root/'附录'/f'{int(key):03}.txt').read_bytes()==blob(data),key)
        print('私存整稿与分章核验',len(seen),'项')
if __name__=='__main__':main()
