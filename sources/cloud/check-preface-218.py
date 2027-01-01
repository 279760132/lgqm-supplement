"""分选2140章前篇。原书库、总集、附录、既有分集及前文旧版可分别复核。"""
import argparse,csv,hashlib,html,io,re,subprocess,unicodedata
from pathlib import Path
from difflib import SequenceMatcher
from urllib.parse import unquote
if not __debug__:raise SystemExit('校验需要启用断言')
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('public',type=Path)
for arg in 'original private candidate extract old-index cloud-index'.split():cli.add_argument('--'+arg,type=Path)
q=cli.parse_args()
c=q.public/'sources/cloud'
rev='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
base='c4365fcdbbe20f09367923ea37b06eae433c71f0'
def git(repo,r,f):return subprocess.check_output(['git','-C',repo,'show',r+':'+f])
def h(z):return hashlib.sha256(z if isinstance(z,bytes)else z.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def rows(name):return read((c/name).read_bytes())
def one(records,k):
    r,=[x for x in records if x['编号']==k];return r
def norm(t):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(t)).casefold())
def longest(a,b):return SequenceMatcher(None,a,b,autojunk=False).find_longest_match()
def clean(s):return re.sub(r"'''|\[\[|\]\]|</?big>|==|http://tieba\.baidu\.com/p/4867724263\?pn=9",'',s).strip()
def body(k):return (c/'text'/k/'manuscript.txt').read_bytes()
def table(name,digest):
    b=Path(__file__).with_name(name+'-218.csv').read_bytes();assert h(b)==digest
    return read(b)
m,=table('preface','c2916b5ad367b1ef0c117e6aa7ba7f107240b360f2956e414b903b5efdad751c')
pos=table('positions','36f31562a505fc51dc29a7179e220fe9e165a7db204984131102875e8e9e5492')
echo=table('echoes','c99ae84dd879a79924ed639ee8387dc76467808021e4b68cdf1d44b368b47b84')
k=m['编号'];di=m['选本SHA256'];u=m['来源'];title=m['作品']
assert k=='2140-00' and title=='二十年后·背景介绍'
ann,=[a for a in rows('annex-032.csv')if a['编号']=='2140' and a['顺序']=='1']
assert (ann['来源'],ann['SHA256'])==(u,di)
jobs=read(git(q.public,base,'production/list.csv'))
assert not any(r['编号']==k for r in jobs)
mother=one(jobs,'2140')
assert '第一章'in mother['底稿范围']and '另存'in mother['底稿范围']and mother['已生成音频']=='未见'
assert '日记'in one(jobs,'2460')['底稿范围']
assert '第三十章'in one(jobs,'2460-30')['底稿范围']
assert one(jobs,'2841')['底稿范围'].endswith('2014第58集')
ls=[int(p['旧页行'])for p in pos]
assert ls==list(map(int,m['旧页正文行'].split('、')))and len(ls)==len(set(ls))==int(m['段数'])==48
if q.original:
    def old(url,digest):
        path=unquote(url.split('/'+rev+'/')[1].split('#')[0]);raw=git(q.original,rev,path)
        assert h(raw)==digest
        return ['']+raw.decode().splitlines()
    a=old(u,'1c6c12af01a5fe360161ab1dd4c6c745f55d15e63a90a05e53c49b3280122f52')
    d=old(echo[0]['前文出处'],'1291175a5eda51f4a958b4653c6affd1a8a0a1fcef511f7f398592a9709df8a3')
    assert m['署名']in a[10] and m['题录原帖']in a[11] and m['前文回链']in a[39]
    assert '未完结'in a[26] and '第一次会议就此落幕'in a[78] and '方非回忆'in a[108]
    assert 'cut1'in a[112] and '潞王'in a[118] and 'cut2'in a[122] and '三年东北'in a[122]
    assert '不得不承认'in a[132] and '背景介绍完毕'in a[179] and a[186]=='==第一章=='
    assert '表情生动泰瑞尔'in d[10] and '4867724263'in d[12] and '二十年后'in d[2977]
    assert ls==[i for i in range(37,186) if a[i].strip() and not a[i].startswith(('<div','</div','<blockquote','</blockquote','<!--'))]
    for i,p in zip(ls,pos):
        assert p['旧页行SHA256']==h(a[i]) and p['来源']==u.split('#')[0]+'#L'+str(i)
    raw=('\n\n'.join(clean(a[i])for i in ls)+'\n').encode()
    assert h(raw)==di
    for r in echo:
        x=norm(clean(a[int(r['本篇旧页行'])]));y=norm(d[int(r['前文旧页行'])]);z=longest(x,y)
        assert [len(x),len(y),z.a+1,z.b+1,z.size]==[int(r[f]) for f in '本篇归一字数 前文归一字数 本篇起字 前文起字 最长连续同文'.split()]
        assert h(x[z.a:z.a+z.size])==r['同文SHA256']
    assert longest(norm(raw.decode()),norm(d[3107])).size==522
if q.extract:
    assert q.original and not q.candidate
    folder=q.extract/k;folder.mkdir(parents=True,exist_ok=False);(folder/'分章').mkdir()
    for name in ['00 存本.txt','02 整理正文.txt','分章/001.txt']:(folder/name).write_bytes(raw)
    with (folder/'目录.csv').open('w',encoding='utf-8-sig',newline='')as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow('编号 顺序 分件名 起行 止行 非空白字符 SHA256 来源'.split())
        w.writerow([k,1,title,1,95,m['非空白字符'],di,u])
if q.extract or q.candidate:
    folder=(q.extract or q.candidate)/k
    b=(folder/'02 整理正文.txt').read_bytes()
    assert b==(folder/'00 存本.txt').read_bytes()==(folder/'分章/001.txt').read_bytes()
    part,=read((folder/'目录.csv').read_bytes())
else:
    b=body(k); assert b==(c/'text'/k/'chapters/001.txt').read_bytes()
    part=one(rows('chapters-218.csv'),k);idx=one(rows('text/index.csv'),k)
    assert idx['署名']==m['署名']and idx['选本SHA256']==di
    job=one(read((q.public/'production/list.csv').read_bytes()),k)
    assert job['作品']==title and len(job['版本指纹'])>=12 and di.startswith(job['版本指纹'])
assert (part['编号'],part['分件名'],part['来源'],part['顺序'],part['SHA256'])==(k,title,u,'1',di)
assert h(b)==di and len(''.join(b.decode().split()))==int(m['非空白字符'])==9829
text=b.decode();lines=['']+text.splitlines();v=norm(text)
assert len(lines)==96 and len(v)==int(m['归一字数'])==8570
assert text.count('影歌')==text.count('歌')and not re.search('[*唱曲�]',text)
for j,p in enumerate(pos):
    i=2*j+1;assert p['选本行']==p['附录行']==p['总集行']==str(i)
    assert h(lines[i])==p['片段SHA256']and len(''.join(lines[i].split()))==int(p['非空白字符'])
for key,n in zip(['2140','2460','N0004','N0004-13','N0004-24','N0004-55','2592','N0008'],[8,6,6,8,6,7,3,4]):
    data=body(key);job=one(jobs,key);assert h(data).startswith(job['版本指纹'])
    assert longest(v,norm(data.decode())).size==n
    if key in ('2592','N0008'):
        assert job['已生成音频']==one(rows('ledger-119.csv'),key)['项目音频']=='是'
        parts=[p.read_bytes()for p in sorted((c/'text'/key/'chapters').glob('*.txt'))]
        assert b''.join(parts)==data
        assert [longest(v,norm(z.decode())).size for z in parts]==([2,3,2,2]if key=='2592'else[4])
if q.private:
    lib=q.private/'library/临高启明同人底稿总集';refs=read((lib/'底稿索引.csv').read_bytes())
    def saved(volume,seq):
        item,=[r for r in refs if r['卷号']==volume and r['原序']==seq]
        raw=(lib/item['文件']).read_bytes(); assert h(raw)==item['SHA256']
        return raw
    src=saved('2140','1')
    assert h(src)=='850c9c9da88eb3846e2232c4ac4a6da34fa6c0a33eef2972d3f98e76e17c555e'
    assert src.decode('utf-8-sig').splitlines()[:95]==[x+(m['前文回链']if i==3 else'')for i,x in enumerate(lines[1:],1)]
    assert b==(q.private/'cloud/032/2140/附录/001.txt').read_bytes()
    for tag,j,n in [('082','2460-30',10),('014','2841',2)]:
        raw=(q.private/'cloud'/tag/j/'02 整理正文.txt').read_bytes()
        assert h(raw).startswith(one(jobs,j)['版本指纹']) and longest(v,norm(raw.decode())).size==n
    rec=q.private/'records/audio';audio={}
    for name in '全书总表 八部制作清单 八部备份核验 公开稿件 底稿对照 逐集视频 投稿记录'.split():
        f=rec/(name+('.json'if name=='投稿记录'else'.csv'));s=f.read_text(encoding='utf-8-sig')
        assert not any(w in s for w in '二十年后 背景介绍 秦瑞雨 大主教黎塞留 表情生动泰瑞尔 秦元老 秦兰德 秦影歌 秦洛宁 朱徽钰 4998087083 4867724263 秦家的一天 二十年後'.split())
        if f.suffix=='.csv':audio[name]=read(f.read_bytes())
    case=saved('2014','58')
    sel,=[r for r in audio['底稿对照']if r['卷号']=='2014'and r['原序']=='58']
    ep,=[r for r in audio['逐集视频']if r['卷号']=='2014'and r['分P']=='58']
    assert sel['标题']=='艾斯爱慕'and sel['标题']in ep['标题']and sel['SHA256']==h(case)
    assert longest(v,norm(case.decode('utf-8-sig'))).size==2
# 连续15字一定含有起点对齐参考稿8字步长的8字块，命中后向两端延伸。
anchors={}
for i in range(len(v)-7):anchors.setdefault(v[i:i+8],[]).append(i)
def reaches15(t):
    for i in range(0,len(t)-7,8):
        for j in anchors.get(t[i:i+8],()):
            for back in range(min(7,i,j)+1):
                if i-back+15<=len(t) and t[i-back:i-back+15]==v[j-back:j-back+15]:return True
    return False
def compare(f,digest,n,expected):
    assert h(f.read_bytes())==digest
    hits=set()
    with f.open(encoding='utf-8')as st:
        for num,line in enumerate(st,1):
            key,s=line.rstrip('\n').split('\t',1)
            if reaches15(s):
                a,b,z=expected[key];assert v[a:a+z]==s[b:b+z];hits.add(key)
    assert num==n and hits==set(expected)
if q.old_index:
    compare(q.old_index,'3655199685c82c488bfff614e5124b374a13a349ad0ccdc2eb54155ad568726a',15582,{
        'L2140/2697':(53,84,8517),'L2460/3021':(3937,231888,522),
        'W二十年后':(2630,3065,5932),'W新任的文宣相秦元老':(3937,233554,522)})
if q.cloud_index:
    compare(q.cloud_index,'bc92880629d29465191ae5e543ced76c80fd4482517af3e79e6128521eab4594',1508,{})
print('2140-00 一件48段9829字，校验通过',','.join(k for k,vv in vars(q).items() if vv))
