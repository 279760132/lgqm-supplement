#!/usr/bin/env python3
"""离线校验 089 公示与旧案注位。用法见 cases-090.md，不写回仓库。"""
from pathlib import Path
import csv, hashlib, io, re, subprocess, sys
from urllib.parse import unquote
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
B='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
P='8425ebff9d522184b8713862081b6210f4fcca92'
def get(repo,rev,file):
    return subprocess.check_output(['git','-C',repo,'show',rev+':'+file]).decode('utf-8-sig')
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(s):return list(csv.DictReader(io.StringIO(s)))
def chars(s):return len(''.join(s.split()))
def selected(rows,key):return [r for r in rows if r['编号']==key]
def one(rows,key):
    [x]=selected(rows,key)
    return x
def raw(lines,i,j):return ('\n'.join(lines[i-1:j])+'\n').encode()
def public_check(pub,private,books,north):
    def read(path):return get(pub,P,'sources/cloud/'+path)
    def table(path):return rows(read(path+'.csv'))
    prod=rows(get(pub,P,'production/list.csv'))
    page=read('ready/089.md')
    for k,(title,orig) in books.items():
        r=one(table('ready'),k); a=one(table('release-additions-089'),k)
        b=one(table('review-089'),k); z=one(prod,k)
        digest=b['存本SHA256']
        assert r['存本SHA256']==a['选本SHA256']==digest and digest[:12]==z['版本指纹']
        assert z['可开始制作']==b['可开始制作']=='是' and r['分类']==b['分类']=='A'
        assert r['作品']==b['作品']==a['作品']==z['作品'] and r['署名']==b['署名']==a['署名']
        assert a['目录']=='ready/089.md#'+k and a['公开范围']=='仅公开书目' and not a['正文入口']
        assert not selected(table('text/index'),k)
        assert not subprocess.check_output(['git','-C',pub,'ls-tree','-r',P,'sources/cloud/text/'+k+'/'])
        part=page.split('## '+k+'\n')[1].split('\n## ')[0]
        assert all(x in part for x in (digest,r['作品'],r['署名'],r['选用范围']))
        if private: d=private/'cloud'/'089'/k
        for base,sub,count in [('chapters','分章','分章复验数'),('annex','附录','附录复验数')]:
            rr=selected(table(base+'-089'),k)
            assert len(rr)==int(a[count])
            offset,total,pieces=1,0,[]
            if private:assert len(list((d/sub).glob('*.txt')))==len(rr)
            for i,row in enumerate(rr,1):
                x=row['来源']; size=int(row['非空白字符']);total+=size
                assert int(row['顺序'])==i
                assert f"[{row['分件名']}](<{x}>)" in part and row['SHA256'] in part
                assert '/'+W+'/data/wikitext/'+title+'.txt#' in unquote(x)
                l,h=map(int,re.search(r'#L(\d+)-L(\d+)$',x).groups())
                assert 1<=l<=h<=len(orig) and raw(orig,l,h).strip()
                if base=='chapters':
                    assert int(row['起行'])==offset;offset=int(row['止行'])+1
                if private:
                    data=(d/sub/f'{i:03d}.txt').read_bytes()
                    assert sha(data)==row['SHA256'] and chars(data.decode())==size
                    if base=='chapters':assert len(data.splitlines())==offset-int(row['起行'])
                    pieces.append(data)
            if base=='chapters':
                assert total==int(b['非空白字符'])==int(r['非空白字符'])
                if private:assert sha(b''.join(pieces))==digest and b''.join(pieces)==(d/'02 整理正文.txt').read_bytes()
        for w in selected(table('witnesses-089'),k):
            u=w['来源']; name=w['版本']; g=re.search(r'#L(\d+)-L(\d+)$',u)
            if g:
                vv=raw(north if B in u else orig,*map(int,g.groups()))
                assert sha(vv)==w['SHA256'] and chars(vv.decode())==int(w['非空白字符'])
            else:
                assert name=='027选本'
                if private:assert sha((private/'cloud/027/2053/02 整理正文.txt').read_bytes())==w['SHA256']
            if private:assert sha((d/'对照'/(name+'.txt')).read_bytes())==w['SHA256']
        if private and k=='2579-07':
            orig7=(d/'00 存本.txt').read_text().splitlines()
            cc=selected(table('cites-089'),k)
            assert len(cc)==17
            for v in cc:
                line=orig7[int(v['存本行'])-1]
                assert sha(line.encode())==v['存本行SHA256']
    print('089 两项公示、四件正文、三件附录、五段原址' + ('及授权本地分件与17处注标核验通过' if private else '核验通过，未读私存分件'))
R=re.compile(r'\[(\d+)\]|［(\d+)］|\\\$&(\d+)\\\$&')
def marks(s):return [int(m[1] or m[2] or m[3]) for m in R.finditer(s)]
def plain(s):return ''.join(ch for ch in R.sub('',re.sub(r'^本帖最后由.*?编辑','',s)) if ch.isalnum())
def cases(w,b):
    output=[]
    for case,lo,hi,nlo,nhi,first,count in [(2,217,326,856,1326,329,29),(4,522,576,1544,1658,579,9),(6,768,849,2168,2510,852,13)]:
        def match(i):
            if i==576:return [1650] # 仅核注标，疑似引唱不作文字比对
            if i==288:return [1238]
            if i==385:return [1324]
            x=plain(w[i-1])
            return [j for j in range(nlo,nhi+1) if j!=1650 and plain(b[j-1])==x]
        for i in range(lo,hi+1):
            for slot,num in enumerate(marks(w[i-1])):
                target=13 if i==264 else None if i==254 else num
                line=first+2*(target-1) if target else None
                if line:assert marks(w[line-1])[0]==target
                nb=match(i);notes=match(line) if line else []
                assert nb or i in (790,792)
                assert notes or i in (254,274,790,792)
                tags={marks(b[j-1])[slot] for j in nb if marks(b[j-1])}
                if notes:assert tags=={marks(b[j-1])[0] for j in notes}
                what={254:'北朝同段无标，保留旧标待核',264:'据北朝同帖局部第4注另记对应13，原标不改',274:'北朝有标，注释据旧页',288:'正文措辞与结尾略异，注同',306:'北朝重发，两处同段',576:'疑似引唱，只核注位',790:'北朝原楼屏蔽，另有引首，正文与注释据旧页',792:'北朝原楼屏蔽，正文与注释据旧页',830:'句尾注10齐，词内单星与注号分开'}.get(i,'按旧页连续注号')
                if i==318 and num==29:what='北朝注29少军种限定，年份同'
                if i==280:what='北朝两处同注'
                if i==820:what='北朝两处同段'
                output.append([case,i,num,line or '',target or '',','.join(map(str,nb)),','.join(map(str,sorted(tags))),','.join(map(str,notes)),what])
        assert sorted(v[4] for v in output if v[0]==case and v[4])==list(range(1,count+1))
    assert len(output)==52 and [marks(w[i-1])[0] for i in range(852,877,2)]==list(range(1,14))
    assert w[829].count('*')==1 and w[829]==b[2479].replace(r'\*','*')
    assert '屏蔽' in b[2303] and plain(w[789]).startswith(plain(b[3047])) and len(plain(b[3047]))>20
    for i,j in [(217,866),(219,868),(749,2034),(759,2140),(761,2142)]:
        assert plain(w[i-1])==plain(b[j-1])
    assert '1653年' in w[216] and '1635年' in w[218]
    for i,j in [(260,1048),(288,1238),(385,1324)]:
        assert plain(w[i-1])!=plain(b[j-1])
    assert all(b[i-1]==b[i+45] for i in range(1544,1561,2))
    assert all(b[i-1]==b[i+33] for i in range(1574,1581,2))
    return output
if __name__=='__main__':
    if len(sys.argv) not in (4,5) or not __debug__:raise SystemExit('python3 check-cases-090.py 原书库 北朝备份 补遗库 [经授权的私存库]')
    w,b,p,*extra=map(Path,sys.argv[1:])
    books={k:(name,get(w,W,'data/wikitext/'+name+'.txt').splitlines()) for k,name in [('2053','【明】乙亥粤海髡变纪略'),('2579-07','澳宋帝国大案要案纪实')]}
    north=get(b,B,'content/beichao/751693.md').splitlines()
    public_check(p,extra[0] if extra else None,books,north)
    data=cases(books['2579-07'][1],north)
    with Path(__file__).with_name('cases-090.csv').open(encoding='utf-8-sig',newline='') as f:
        assert list(csv.reader(f))[1:]==[list(map(str,r)) for r in data]
    print('第二、四、六案共52个标记、51条案注复算一致')
