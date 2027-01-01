"""离线核两份未完旧稿的叙事范围、续署和引唱边界。仅验证或向全新暂存目录提取。"""
import argparse,hashlib,csv,re,io,subprocess,difflib
from pathlib import Path
from urllib.parse import unquote
if not __debug__:raise SystemExit('请启用断言')
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('private',type=Path)
cli.add_argument('original',type=Path)
modes=cli.add_mutually_exclusive_group()
modes.add_argument('--candidate',type=Path)
modes.add_argument('--extract',type=Path)
q=cli.parse_args()
V,O=q.private,q.original
hist=V/'library/临高启明同人底稿总集'
base=Path(__file__).resolve().parent
D=q.extract or q.candidate or V/'cloud/213'
if q.extract:
    assert not D.exists() or not any(D.iterdir())
    assert all(not D.resolve().is_relative_to(repo.resolve())for repo in [V,O])
    base=D
idx={r['卷号']:r for r in csv.DictReader((hist/'底稿索引.csv').open(encoding='utf-8-sig'))}
def h(s):return hashlib.sha256(s if isinstance(s,bytes)else s.encode()).hexdigest()
def n(s):return len(''.join(s.split()))
def lines(b):return ['']+b.decode('utf-8-sig').splitlines()
def raw(url):
    rev,path=url.split('blob/')[1].split('/',1)
    assert rev=='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
    return subprocess.check_output(['git','-C',O,'show',rev+':'+unquote(path).split('#')[0]])
def save(f,b):
    if q.extract:
        f.parent.mkdir(parents=True,exist_ok=True)
        with f.open('xb')as stream:stream.write(b)
    assert f.read_bytes()==b,f.name
def table(name,header,rows):
    s=io.StringIO();w=csv.writer(s,lineterminator='\n')
    w.writerow(header.split());w.writerows(rows)
    save(base/('song-'+name+'-213.csv'),s.getvalue().encode('utf-8-sig'))
W=[];L=[];M=[];N=[];J=[];E=[];P=[]
for k,od,rd,vd in [
 ('2671','bde8d822494053962c0427ef545a484392535d557a6313ce4ba529c5f9fb71f8','1848d7427a5a8937d2ba5695e247cd590c3534a5b42f6d4a4864f416da827fd7','36c1011e1a20b6076a20fb5805996fed3245f133812adab799ef46394bb838d4'),
 ('2909','266c4eef19ded322e86018e9e0a3c3f9a92f47b5d6f114884d45acb50f0e946e','7f2e3a3c25b7fd90781c0cd9e6dbb757b0a85f86536eb872eeb936a0a98ffc3b','266c4eef19ded322e86018e9e0a3c3f9a92f47b5d6f114884d45acb50f0e946e')]:
    d=D/k;r=idx[k];url=r['来源'];b=(hist/r['文件']).read_bytes();w=raw(url)
    f,=V.glob('library/*续校/*/'+k+' */02 *.txt');v=f.read_bytes()
    assert od==h(b)==r['SHA256'] and h(w)==rd and h(v)==vd
    a=lines(b);z=lines(w);c=lines(v)
    assert len(c)==len(a) and '未完结'in z[26]
    ids=[i for i,t in enumerate(a)if t]
    assert ids==list(range(1,len(a),2))
    mapping={};last=0
    for i in ids:
        preset=({'2671':{17:55,35:73},'2909':{1:56,65:123,105:171,113:183,189:264}}[k]).get(i)
        j=preset or next(j for j in range(last+1,len(z))if a[i]in z[j])
        assert j>last
        mapping[i]=last=j
    start=37 if k=='2671'else 56
    assert set(mapping.values())=={j for j in range(start,len(z))if z[j].strip()and not z[j].strip().startswith(('<div','</div','<blockquote','</blockquote','[[分类:'))}
    diff={i for i,j in mapping.items()if a[i]!=z[j]}
    assert diff==({17,35} if k=='2671'else {1,11,13,63,65,105,111,113,187,189})
    if k=='2909':
        assert a[1]==z[56].replace('[[','').replace(']]','')
        for i in [11,13,63,111,187]:assert a[i]==z[mapping[i]].strip('='+chr(39)).strip()
        for i in [65,113,189]:assert a[i]==re.sub(r'<[^>]+>|'+chr(39)+'{2,}','',z[mapping[i]])
    def link(j,what):
        L.append([k,what,j,re.search(r'https?://[^\s\]]+',z[j]).group(),h(z[j])])
    def mark(i,l,u,x,y,what):
        j=mapping[i];assert 1<=l<=u<=len(a[i]) and 1<=x<=y<=len(z[j])
        M.append([k,i,l,u,h(a[i][l-1:u]),j,x,y,h(z[j][x-1:y]),what,url+'#L'+str(j)])
    # 只在确认的边界外选取。被略过的部分绝不写入文件。
    safe={i:a[i]for i in ids if (k,i)not in [('2671',17),('2671',35),('2909',105)]}
    if k=='2671':
        assert r['作者']=='遥想当年少年阉' and r['作者']in z[10] and '5034672421'in z[11]
        link(11,'贴吧主帖')
        assert len(a)==72 and mapping[71]==113 and all(not x.strip()or x.startswith(('</div>','[[分类:'))for x in z[114:])
        for i,start,hi,phi,why in [(17,102,132,158,'行尾引唱及链接只留原位'),(35,42,56,82,'尾部与前段同形并含同一对链接，疑似复唱只留原位')]:
            x=z[mapping[i]]
            assert len(a[i])==hi and len(x)==phi
            assert a[i][start-2:start]==x[start-2:start]=='：“' and a[i][-1]==x[-1]=='”'
            assert len(re.findall(r'\[\[[^\]]+\]\]',x))==2
            assert a[i][:start-1]==x[:start-1]
            safe[i]=a[i][:start-1]
            mark(i,start,hi,start,phi,why)
        assert a[17][-9:]==a[35][-9:] and z[55][123:]==z[73][47:]
        assert [i for i in ids if a[i]!=c[i]]==[61,63,65,67,69,71]
        for i in range(61,72,2):
            assert a[i]==z[mapping[i]]
            delta=[(l+1,u,x+1,y)for op,l,u,x,y in difflib.SequenceMatcher(None,a[i],c[i],autojunk=False).get_opcodes()if op!='equal']
            J.append([k,i,mapping[i],h(a[i]),h(c[i]),len(delta),'、'.join(f'{l}–{u}'for l,u,x,y in delta),'、'.join(f'{x}–{y}'if x<=y else '删'for l,u,x,y in delta),'保留总集与原页一致写法，续校未回填'])
        parts=[(range(1,12,2),'清晨（编者分段）'),(range(13,36,2),'前往驻地（编者分段）'),(range(37,72,2),'骑兵训练（编者分段）')]
        annex=[]
        editor='原页单署，旧61至71行保留原写法。17和35行末只记位置'
    else:
        assert r['作者']=='盗泉子 / 落洛的萧（续）' and '盗泉子'in z[13] and '落洛的萧'in z[10]
        assert '5102664509'in z[11] and '3633088'in z[14] and '3633088'in z[40]
        assert all('落洛的萧'in z[i]and '续'in z[i]for i in [123,183,264])
        assert '授权'in z[127] and '盗泉子'in z[127] and a[67]==z[127] and a==c
        link(14,'SC原帖');link(40,'旧页另标北朝论坛，实际仍为同一SC网址');link(11,'续篇贴吧帖')
        prev=idx['2282']['来源'];prior=lines(raw(prev))
        assert '黎人歌'in prior[106] and '在黎区的路上'in z[56]
        L.append([k,'前篇2282反向指引',106,prev.split('#')[0]+'#L106',h(prior[106])])
        other=r['其他来源'].split()
        assert len(other)==2
        for u in other:
            src=raw(u);lineset=lines(src);assert '黎人歌'not in src.decode()
            assert not any(t and t in lineset for t in a[1:])
            L.append([k,'总集另列异题页，未据以补文',u.split('#')[-1],u,h(src)])
        assert len(a)==200 and mapping[199]==274 and all(not x.strip()or x.startswith(('</div>','[[分类:'))for x in z[275:])
        assert [i for i,x in enumerate(z)if '丧歌'in x]==[64]
        assert len(a[105])==74 and len(z[171])==106
        assert a[105][:7]==a[105][48:55]=='〔歌段见原页〕'
        assert a[105][7:48]==z[171][18:59]and a[105][55:]==z[171][87:]
        mark(105,1,7,1,18,'总集首次占位，原页引唱只留位置')
        mark(105,49,55,60,87,'总集第二次占位，原页引唱只留位置')
        safe[105]=a[105][7:48]+a[105][55:]
        parts=[(range(11,62,2),'第一章 情歌 · 盗泉子'),([63,*range(73,110,2)],'情歌 续 · 落洛的萧'),([111,*range(115,186,2)],'第二章 探病歌 · 落洛的萧'),([187,*range(191,200,2)],'第三章 战歌 · 落洛的萧')]
        annex=[(range(1,10,2),'前篇指引及四章预告'),(range(65,72,2),'情歌续署名、获准续写自述与前言'),([113],'探病歌续署'),([189],'战歌续署')]
        editor='原署盗泉子首章，续署落洛的萧。丧歌只见预告，原171两处仅留位置'
    assert set(safe)==set(ids)
    chosen=('\n\n'.join(safe[i]for i in ids)+'\n').encode()
    save(d/'00 存本.txt',chosen)
    W.append([k,r['作品'],r['作者'],url,rd,od,vd,26,'未完结',h(chosen),n(chosen.decode()),editor])
    def quote(i,j,before,after,why):
        x=safe[i];assert x[j-1:j-1+len(before)]==before
        safe[i]=x[:j-1]+after+x[j-1+len(before):]
        E.append([k,i,j,before,after,why,h(x),h(safe[i])])
    if k=='2671':
        assert safe[67][118]=='：'and safe[67][-1]=='”'
        quote(67,120,'','“','冒号后口令已有闭引，补开引')
    else:
        assert safe[195][106]=='”'
        quote(195,1,'"','“','首引与本段第107位闭引统一')
    body='';used=[]
    for typ,ls in [('分章',parts),('附录',annex)]:
        start=1
        for j,(seq,title)in enumerate(ls,1):
            ls0=list(seq);used+=ls0
            text=''.join(safe[i]+'\n'for i in ls0)
            save(d/typ/f'{j:03}.txt',text.encode())
            rg=[];l=p=ls0[0]
            for t in ls0[1:]:
                if t!=p+2:rg.append((l,p));l=t
                p=t
            rg.append((l,p))
            P.append([k,typ,j,title,'、'.join(str(x)if x==y else f'{x}–{y}'for x,y in rg),start,start+len(ls0)-1,n(text),h(text)])
            for off,i in enumerate(ls0):
                N.append([k,i,mapping[i],h(a[i]),h(z[mapping[i]]),typ,j,off+1,start+off,h(safe[i])])
            start+=len(ls0)
            if typ=='分章':body+=text
    assert sorted(used)==ids and body.count('“')==body.count('”')and body.count('‘')==body.count('’')
    assert all(x.count('"')%2==0 for x in body.splitlines())
    assert not re.search('[＊*■□�]',body)
    save(d/'02 整理正文.txt',body.encode())
    assert n(body)==(6556 if k=='2671'else 5599)
    assert not any(a0 for a0 in (d/'分章').glob('*.txt')if int(a0.stem)>len(parts))
    assert not any(a0 for a0 in (d/'附录').glob('*.txt')if int(a0.stem)>len(annex))
    print(k,len(parts),len(annex),n(body),h(body))
table('positions','编号 类别 顺序 件名 旧稿范围 起行 止行 非空白字符 SHA256',P)
table('edits','编号 旧行 旧列 原符 新符 校记 改前段SHA256 改后段SHA256',E)
table('variants','编号 旧行 原页行 总集行SHA256 续校行SHA256 差异组数 总集位置 续校位置 处理',J)
table('marks','编号 旧行 旧首列 旧末列 旧区间SHA256 原页行 原首列 原末列 原区间SHA256 处理 原页',M)
table('witness','编号 作品 署名 快照 旧页SHA256 底稿SHA256 续校SHA256 完结栏行号 状态 去引唱存本SHA256 去引唱存本字数 核验',W)
table('links','编号 定位性质 旧页行 原发或作者入口 对照SHA256',L)
table('nodes','编号 旧行 原页行 旧段SHA256 页行SHA256 类别 顺序 件内行 类内行 选段SHA256',N)
