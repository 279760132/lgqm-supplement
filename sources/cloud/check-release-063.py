"""核验西加勒比公司番外四题与历史分件、两帖异文。"""
import argparse,csv,re,subprocess
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from urllib.parse import unquote

here=Path(__file__).resolve().parent
digest='7968676e4292e4fd09b16cd1b5785a6ce94cc13e5259fabc8d1b218d987c7f51'
a,b='2785-01','2785-02'
chosen={a:(6512,'b8ee6cead3403e23b89d84ab5756a2348e5c5fa1518a73c26c040116107bd0ea'),b:(6361,'a6555a10445d4900b3f6e95963a01ad40a08a1d2c40f30f958fc535e5d3e5f18')}
old={a:'64098ccf8b48a2abd593151ca1325f9d3e034bd5c9035abc3e0225388ea583c8',b:chosen[b][1]}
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
    table=here/'release-063.csv'
    verify(sha(table.read_bytes())==digest,'证据表变更')
    rows=read(table)
    verify(len(rows)==25,'证据段数')
    records={}
    prior=args.cloud/'chapters-009.csv'
    if prior.exists():
        records={int(x['顺序']):x for x in read(prior)if x['编号']=='2785'}
        verify(len(records)==22,'原书十八章与四篇番外')
        verify(records[18]['整理SHA256']==chosen[b][1],'第四篇指纹')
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
        w='西加勒比公司'
        n='759985'
        v='787287'
        stories={};selected={}
        for j,i,h in [(2,172,210),(3,212,236),(4,238,288),(18,1878,2092)]:
            start=172 if j!=18 else 1878
            lines=raw[w,start].splitlines()[i-start:h-start+1]
            text=nl(['\n\n'.join(x.strip('=')for x in lines if x and not x.startswith(('<','[[')))])
            stories[j]=text
            if j==2:
                note=nl([raw[n,222].splitlines()[6]])
                verify(note in text,'第一篇时间线')
                text=text.replace(note,b'')
            selected[j]=text
            if records:
                verify(sha(stories[j])==records[j]['存本SHA256'] and sha(text)==records[j]['整理SHA256'],j)
        for j,i,skip in [(2,232,0),(3,300,2),(4,352,6)]:
            source_text=''.join(raw[n,i].splitlines()[skip:])
            verify(norm(source_text)==norm(selected[j].decode()),j)
        def noimages(lines):
            return norm(''.join(line.split('![](')[0].strip()for line in lines if not line.startswith(('**番4','2019-2-18'))))
        y=selected[18].decode().splitlines()
        verify(noimages(raw[n,8000].splitlines()[6:])==norm(''.join(y[:202]+y[203:])),'本帖仅缺答')
        verify(noimages(raw[v,682].splitlines())==norm(''.join(y[1:])),'另发本完整')
        verify(y[202]==raw[v,908].splitlines()[14] and len(y[202])==20,'工匠答话')
        verify('李嗣水'in y[190] and '刘嗣水'in y[192] and '刘德山'in y[144],'姓名保留')
        verify('董明珰'in selected[2].decode()and '董明铛'in selected[2].decode(),'异字保留')
        verify('lightino 于 'in raw[v,548] and '巴拉莱卡大尉 于 'in raw[v,678],'分署')
        verify('已经改完'in raw[n,8446] and '未完结'in raw[w,49],'作者说明与系列状态')
        for k,items in [(a,[2,3,4]),(b,[18])]:
            verify(sha(b'\n'.join(stories[j] for j in items))==old[k],k+' 原分件')
            data=b'\n'.join(selected[j] for j in items)
            verify((len(''.join(data.decode().split())),sha(data))==chosen[k],k+' 整理分件')
        if args.sjk:
            for thread,line,num,pos in [(n,222,6,132),(n,232,0,134),(n,300,2,172),(n,352,6,204),(n,8446,16,5850),(v,678,2,596)]:
                verify(norm(raw[thread,line].splitlines()[num])==norm(mirror[thread,132 if pos==134 else pos].splitlines()[2 if pos==134 else 0]),pos)
            for thread,line,pos in [(n,8422,5828),(v,908,802)]:
                verify(norm(''.join(raw[thread,line].splitlines()[2:]))==norm(mirror[thread,pos]),pos)
        print('来源',len(raw)+len(mirror),'段，四件与异文已还原')
    archive=args.library.parent/'cloud' if args.library else args.archive
    if archive:
        orig=archive/'009/2785'
        pieces=[(orig/'分章'/f'{j:03}.txt').read_bytes()for j in [2,3,4,18]]
        verify(sha(b'\n'.join(pieces[:3]))==chosen[a][1] and sha(pieces[3])==chosen[b][1],'009分章')
        verify(b'\n'.join(pieces)==(orig/'03 四篇番外.txt').read_bytes(),'009合本')
        for k,tag in seen.items():
            root=archive/tag/k
            full=(root/'02 整理正文.txt').read_bytes()
            verify(sha(full)==chosen[k][1] and sha((root/'00 存本.txt').read_bytes())==old[k],k+' 私存')
            split=sorted((root/'分章').glob('*.txt'))
            verify(len(split)==(3 if k==a else 4) and b''.join(t.read_bytes() for t in split)==full,k+' 分章')
        print('已复验009合本与分章，另验新分题',len(seen),'项')
if __name__=='__main__':main()
