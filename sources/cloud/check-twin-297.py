"""python3 check-twin-297.py 私存根 补遗根 原书库根 [新稿目录]。只读，重算两稿、分章与校记。"""
from pathlib import Path
import csv,difflib,hashlib,io,subprocess,sys,unicodedata

K='2795'
BASE='ffe1af624bb5b3796cb025ca08b9f0a2381dc7b4'
REF='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
OLD='c739a480e1514431783c020e66e38990ad5027571acdfe0e1bf5cc913cf9bdd4'
NEW='a6337c9f2a33f0e7f96d5e2408e861b652d295f84528b92a99b09df278f11476'
CHECKS=[
(85,114,135,'李闯','099已试校，未见同句异文'),
(89,110,139,'的','099已试校，未见同句异文'),
(125,46,180,'给','供应后接给字，疑叠，保留'),
(161,72,216,'也','邻接来越，或有形误，不能只删一字'),
(247,58,302,'是','判断句，疑叠，保留'),
(315,120,370,'日','据额外篇第5行删首日，保留日本'),
(379,30,434,'后','后金为专名，邻字关系未明，不单删'),
(511,102,567,'名','数词后量词，疑叠，保留'),
(695,92,756,'在','方位短语前，疑叠，保留'),
(815,198,879,'地','铺天盖地后另接状语助词，保留'),
(997,5,1061,'军','后军与后文衔接处，保留')]
def sha(b):
    return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def size(b):
    return len(''.join(b.decode().split()))
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold()if c.isalnum())
def read(path):
    with path.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def table(rows):
    return [list(rows[0])]+[list(r.values())for r in rows]
def git(p,ref,file):
    return subprocess.check_output(['git','-C',str(p),'show',ref+':'+file]).decode('utf-8-sig')
def build(v,p,o):
    if not __debug__:raise SystemExit('请启用断言')
    c=p/'sources/cloud'
    job,=[r for r in csv.DictReader(io.StringIO(git(p,BASE,'production/list.csv')))if r['编号']==K]
    assert job['可开始制作']=='待核'and job['版本指纹']==OLD[:12]
    assert all(job[k]=='未见'for k in ['已生成音频','已制成视频','已上传B站'])
    old=v/'cloud/108'/K
    b=(old/'02 整理正文.txt').read_bytes()
    edition,=read(c/'editions-108.csv')
    assert sha(b)==edition['整理SHA256']==OLD and size(b)==76839
    name=edition['作品']
    assert name==job['作品']
    w=['']+git(o,REF,'data/wikitext/'+name+'.txt').splitlines()
    text=b.decode()
    s=['']+text.splitlines()
    ann=(v/'cloud/028'/K/'附录/002.txt').read_bytes()
    assert sha(ann)=='e62d90dfb02c9d88deb732c1f431429c41e9614c967db685390aa31b0c491971'
    a=['']+ann.decode().splitlines()
    assert a[1]=='额外篇'and w[1129]=='==额外篇==' and s[1063]=='本中篇同人完本了'in w[1127]
    assert w[1141]=='<blockquote>'and w[1146]=='</blockquote>'and a[13]==w[1144]and a[13].startswith('****')
    assert s[219]==w[274] and s[219].count('**')==2
    rows=[['编号','旧页正文行','108正文行','旧页额外篇行','028附录二行','正文归一字','附录归一字','有序相同字','正文原行SHA256','附录原行SHA256','处理']]
    for i,note in enumerate(['附录少一处口语，照留主稿','据地名去一叠字，其他异文保留','标点、空格及字形有别','保留两版','附录止于正文段内，按存字保留']):
        l,j=313+i*2,3+i*2
        assert s[l]==w[l+55] and a[j]==w[j+1128]
        x,y=norm(s[l]),norm(a[j])
        pairs=difflib.SequenceMatcher(None,x,y,autojunk=False).get_matching_blocks()
        count=sum(z.size for z in pairs)
        if i==4:assert x.startswith(y)and len(y)<len(x)
        rows.append([K,l+55,l,j+1128,j,len(x),len(y),count,sha(s[l]),sha(a[j]),note])
    assert [r[7]for r in rows[1:]]==[112,196,162,115,108]
    assert s[315][116:124]=='它穿过日日本附近'and a[5][119:126]=='它穿过日本附近'
    assert s[315].count('日本')==2 and a[5].count('日本')==2
    assert '日本暖流'in s[315] and '日本暖流'in a[5]
    lines=text.splitlines(keepends=True)
    offset=sum(map(len,lines[:314]))+119
    assert text[offset:offset+3]=='日日本'
    updated=text[:offset]+text[offset+1:]
    assert updated[:offset]+'日'+updated[offset:]==text
    out=updated.encode()
    assert sha(out)==NEW and size(out)==76838
    trial=[['编号','108行','首位','旧页行','复现串','处理依据','108行SHA256','297行SHA256']]
    for n,pos,orig,word,why in CHECKS:
        assert s[n][pos-1:].startswith(word*2)
        assert s[n][max(0,pos-9):pos+10]in w[orig]
        trial.append([K,n,pos,orig,word*2,why,sha(s[n]),sha(updated.splitlines()[n-1])])
    oldparts=read(c/'chapters-108.csv')
    assert oldparts==read(old/'目录.csv')and len(oldparts)==6
    parts=[];metadata=[]
    for j,r in enumerate(oldparts,1):
        assert r['顺序']==str(j)and r['编号']==K
        part=(old/'分章'/f'{j:03}.txt').read_bytes()
        l,u=int(r['起行'])-1,int(r['止行'])
        assert part==''.join(lines[l:u]).encode()and sha(part)==r['SHA256']
        revised=''.join(updated.splitlines(keepends=True)[l:u]).encode()
        assert (revised!=part)==(j==2)
        parts.append(revised)
        metadata.append(dict(r,非空白字符=str(size(revised)),SHA256=sha(revised)))
    assert b''.join(parts)==out and size(parts[1])==12256
    edition=dict(edition,基线字符='76839',基线SHA256=OLD,整理字符='76838',整理SHA256=NEW,归一SHA256=sha(norm(updated)))
    docs={'twins-297.csv':rows,'repeat-sites-297.csv':trial,'chapters-297.csv':table(metadata),'editions-297.csv':table([edition])}
    return out,parts,docs

if __name__=='__main__':
    v,p,o=map(Path,sys.argv[1:4])
    home=Path(sys.argv[4])if len(sys.argv)>4 else v/'cloud/297'/K
    out,parts,docs=build(v,p,o)
    assert (home/'02 整理正文.txt').read_bytes()==out
    assert sorted(x.name for x in (home/'分章').glob('*.txt'))==[f'{j:03}.txt'for j in range(1,7)]
    for j,b in enumerate(parts,1):
        assert b==(home/'分章'/f'{j:03}.txt').read_bytes()
    assert table(read(home/'目录.csv'))==docs['chapters-297.csv']
    for name,rows in docs.items():
        with Path(__file__).with_name(name).open(encoding='utf-8-sig',newline='')as fp:
            assert [list(map(str,r))for r in rows]==list(csv.reader(fp))
    print('2795六章、五段与11处重字定位通过，删一日可还原，非空白字符76838。')
