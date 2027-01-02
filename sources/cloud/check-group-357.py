"""检查第二题原件和公开版。运行 python3 check-group-357.py 私存根或- 补遗根 [暂存分书目录] [--all]。"""
import argparse
import csv
import hashlib
import html
import io
from pathlib import Path
import re
import subprocess
import unicodedata

K='S0289'
CHILD='S0289-02'
TITLE='我要回临高'
NAME='张随便的回忆·我要回临高'
AUTHOR='这随便'
URL='https://lgqmonline.top/thread-14567-1-1.html#pid532521638'
H='e17a2243c3ed783bb79e5e0883ab7f1aa3ff2f2d4d6566d8251aa5bda29ea4f3'
M='ad0f61167e2fc9d532320b85baf14191c265f62ac73837c83ade1de91ad6eecd'
BASE='3f6229a649b5caae2708724deaf09f235038983b'
ROOT=Path(__file__).resolve().parent
POINTS=[
 (63,'给我接一下张随便','前篇预示来电，前篇不并入'),
 (65,'元老院精神文明工作协调小组成立','前篇公告，不重复安排'),
 (67,'张随便握着','照片引出独居思乡'),
 (69,'海南/粤语','斜线在两种口音之间留短停'),
 (71,'D日','穿越时的回忆'),
 (73,'干一番事业没，想不到','原串保留，没后短停，不添删字'),
 (73,'发配到昌化','人物回顾经历，与感恩地名称呼照存'),
 (75,'感恩县长','与前文呼应，不统一地名'),
 (77,'有人在门外有人','重启句式，两处均存，门外之后可断读'),
 (79,'您的电话','随大林冒雨来报'),
 (81,'马国务卿','秘书说明来电人'),
 (83,'忙不迭','行动与抱怨相反'),
 (85,'保证完成任务','接令'),
 (87,'船，！','逗叹连用照存，读作一次感叹停顿'),
 (87,'箨雒','人名照录'),
 (87,'副县长代理县长','交接'),
 (87,'胡汉三','张随便自况'),
 (89,'不是姓张吗','随大林误会，末句落点'),
 (91,'走马上任','下一题已换办公室场景'),
]
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()

def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def select(p,k):
    return [r for r in read(p) if r['编号']==k]

def length(b):
    return len(''.join(b.decode().split()))

def directory():
    return [CHILD,1,TITLE,1,23,2236,H,URL]

def evidence(lines,chapters):
    for i,key,why in POINTS:
        line=lines[i-1]
        assert line.count(key)==1,(i,key)
        row,=[r for r in chapters if int(r['起行'])<=i<=int(r['止行'])]
        yield [K,row['顺序'],row['题名'],row['发文号或分区'],i,i-int(row['起行'])+1,line.index(key)+1,len(key),why,sha(line),row['来源']]

def old_project(p):
    b=subprocess.check_output(['git','-C',str(p),'show',BASE+':production/list.csv'])
    project={r['编号']:r for r in csv.DictReader(io.StringIO(b.decode('utf-8-sig')))}
    assert {k for k,r in project.items()if re.search('精文组|张随便|精神文明工作协调小组',r['作品'])}=={K,'S0289-01'}
    assert project[K]['版本指纹']==M[:12] and project[K]['可开始制作']=='待核'
    assert all(project[K][key]=='未见'for key in ['已生成音频','已制成视频','已上传B站'])
    assert not any(r['版本指纹']==H[:12] for r in project.values())
    assert all(project[n]['已生成音频']=='是' for n in ('1010','2025','2844'))
    return project

def project_receipts(v):
    folder=v/'records/audio'
    for name in ('全书总表.csv','八部制作清单.csv','八部备份核验.csv','公开稿件.csv','底稿对照.csv','逐集视频.csv','投稿记录.json'):
        data=(folder/name).read_bytes()
        assert not any(t in data.decode('utf-8-sig')for t in ('我要回临高','精文组','张随便','这随便','精神文明工作协调小组','532521638','532521281'))
        yield [name,sha(data),0]

def norm(s):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(s)).casefold())

def full_project(v,b):
    root=v/'library/临高启明同人底稿总集'
    rows=read(root/'底稿索引.csv')
    t=norm(b.decode())
    # 15字内必有一段按原库8字步长对齐的完整8字，命中后再查连续15字。
    short={t[i:i+8]for i in range(len(t)-7)}
    long={t[i:i+15]for i in range(len(t)-14)}
    counts={}
    for r in rows:
        if not r['文件']:continue
        raw=(root/r['文件']).read_bytes()
        assert sha(raw)==r['SHA256']
        y=norm(raw.decode('utf-8-sig'))
        k=r['卷号']
        counts[k]=counts.get(k,0)+1
        if any(y[i:i+8]in short for i in range(0,len(y)-7,8)):
            assert not any(y[i:i+15]in long for i in range(len(y)-14)),(k,r['原序'])
    assert len(rows)==3555 and sum(counts.values())==3523
    assert [counts[x] for x in ['1010','2025','2565','2753','2844']]==[495,141,1,1,1]

def private_verify(v,parts,appendix,ch,positions,b,all_files):
    root=v/'cloud/013'/K
    orig,=v.glob('library/*官坛九辑/分书/S0289 *')
    chunks=[]
    for r,post in zip(ch,parts,strict=True):
        n=int(r['顺序'])
        path,=(orig/'分件').glob(f'{n:03} *.txt')
        before=path.read_bytes()
        data=(root/f'分章/{n:03}.txt').read_bytes()
        assert sha(before)==post['分件 SHA-256']==r['原分件SHA256']
        assert sha(data)==r['整理SHA256']
        if n==2:assert b==before==data
        chunks.append(data)
    mother=(root/'02 整理正文.txt').read_bytes()
    assert sha(mother)==M and b'\n'.join(chunks)==mother
    assert sha(chunks[0])=='b440c37c09e7ee464f29249e80b088364d52a2aafbc8711484b6cba4fd817d94'
    assert mother.startswith(chunks[0]+b'\n'+chunks[1])
    text=mother.decode().splitlines()
    assert len(text)==2527 and all('*' in text[i-1]for i in (257,929,1045,1527,1535))
    assert [list(map(str,row))for row in evidence(text,ch)]==positions
    for n,post in enumerate(appendix,1):
        path,=(orig/'附录').glob(f'{n:03} *.txt')
        data=(root/f'附录/{n:03}.txt').read_bytes()
        assert data==path.read_bytes() and sha(data)==post['分件 SHA-256']
        if n==1:
            assert data.decode().splitlines()[2]=='2楼：精文组的诞生'
    assert [list(map(str,row))for row in project_receipts(v)]==[list(r.values())for r in read(ROOT/'group-receipts-357.csv')]
    if all_files:full_project(v,b)

def verify(v,p,stage=None,all_files=False):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    if not stage:
        d=c/'text'/CHILD
        b=(d/'manuscript.txt').read_bytes()
        chapter=(d/'chapters/001.txt').read_bytes()
        toc,=select(c/'chapters-357.csv',CHILD)
        for file in ['catalog.csv','ready.csv']:
            r,=select(c/file,CHILD)
            assert r['存本SHA256']==H and r['分类']=='A' and r['署名']==AUTHOR
        current,=select(p/'production/list.csv',CHILD)
        assert current['版本指纹']==H[:12]
    else:
        b=(stage/'02 整理正文.txt').read_bytes()
        chapter=(stage/'分章/001.txt').read_bytes()
        toc,=read(stage/'目录.csv')
        r,=select(stage/'来源与校记.csv',CHILD)
        assert r['存本SHA256']==H and r['署名']==AUTHOR
    assert list(toc.values())==list(map(str,directory()))
    assert b==chapter and sha(b)==H and len(b)==6723 and b.endswith(b'\n')and not b.endswith(b'\n\n')
    s=b.decode();a=s.splitlines()
    assert len(a)==23 and sum(bool(row)for row in a)==12 and length(b)==2236
    assert s.count('“')==s.count('”')==14 and all(l.count('“')==l.count('”')for l in a)
    assert not re.search(r'[*□�]|[xX]{2}|唱|配图|插图',s)
    assert '船，！'in a[20] and a[-1].endswith('姓张吗？”')
    ch=select(c/'chapters-013.csv',K)
    idx=select(c/'toc-013.csv',K)
    rows=select(p/'sources/collection-9-parts.csv',K)
    parts=[r for r in rows if r['分区']=='正文']
    appendix=[r for r in rows if r['分区']=='附录']
    assert len(ch)==len(idx)==len(parts)==30 and len(appendix)==2
    assert all(r['署名']==AUTHOR for r in rows)
    assert appendix[0]['发文号']=='532521281'and appendix[1]['发文号']=='532540363'
    assert [r['题名']for r in ch[:3]]==['精文组的诞生',TITLE,'第一天']
    assert idx[0]['目录题名']=='2楼：精文组的诞生'
    assert ch[0]['起行']=='1'and ch[0]['止行']=='65'and ch[1]['起行']=='67'
    assert ch[1]['整理SHA256']==parts[1]['分件 SHA-256']==H and ch[1]['来源']==URL and ch[1]['止行']=='89' and idx[1]['目录题名']=='5楼：我要回临高'
    for r,i,post in zip(ch,idx,parts,strict=True):
        assert r['发文号或分区']==i['发文号']==post['发文号']
        assert r['题名']==post['分件名']==i['存件题名']
    pos=[list(r.values())for r in read(ROOT/'group-lines-357.csv')]
    assert len(pos)==len(POINTS)
    for row,(i,key,why)in zip(pos,POINTS,strict=True):
        assert row[4]==str(i) and row[8]==why
        if not 67<=i<=89:continue
        assert row==list(map(str,[K,2,TITLE,'532521638',i,i-66,a[i-67].index(key)+1,len(key),why,sha(a[i-67]),URL]))
    if str(v)!='-':
        old_project(p)
        private_verify(v,parts,appendix,ch,pos,b,all_files)
    elif all_files:raise ValueError('总集复验需提供私存根')
    print('S0289-02，第二题23行2236字，尾部一个换行，目录及分章通过。','母稿、七表及发文对照通过。'if str(v)!='-'else'公开模式。','总集3523件通过。'if all_files else'')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('private',type=Path)
    a.add_argument('public',type=Path)
    a.add_argument('stage',type=Path,nargs='?')
    a.add_argument('--all',action='store_true')
    args=a.parse_args()
    verify(args.private,args.public,args.stage,args.all)
