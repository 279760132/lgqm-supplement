"""S0724。补遗根 私存根 [原库根 [修订14756的原始回放文件]]。"""
from pathlib import Path
import sys,hashlib,csv,re,subprocess,io,unicodedata
if not __debug__:raise SystemExit('请启用断言')
BASE='9479f5ce42238b5962dd69211395494170a71d92'
O='d0792c9149e555cbb346868e5d5db5d8b63b2bad'
K='S0724'
def h(m):return hashlib.sha256(m.encode()if isinstance(m,str)else m).hexdigest()
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def g(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def norm(b):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',b.decode()).casefold())
def build(p,v,o=None,snap=None):
    def tab(f):return parse(g(p,BASE,f+'.csv'))
    def cloud(f):return [z for z in tab('sources/cloud/'+f)if z['编号']==K]
    jobs={z['编号']:z for z in tab('production/list')}
    c,=cloud('catalog');j=jobs[K]
    assert c['署名']=='duyiqun123456' and c['分类']=='B' and j['可开始制作']=='待核'
    assert [k for k,z in jobs.items()if '集体婚礼'in z['作品']]==[K]
    assert all(j[x]=='未见'for x in ['已生成音频','已制成视频','已上传B站'])
    root=v/'records/audio'
    files=[f for f in root.glob('*')if f.suffix in ['.csv','.json']]
    assert len(files)==7
    for file in files:
        t=file.read_text(encoding='utf-8-sig').lower()
        assert not any(w in t for w in ['集体婚礼','duyiqun123456','5114796089',j['版本指纹']])
    d=v/'cloud/120'/K
    b=(d/'02 整理正文.txt').read_bytes()
    assert b==(d/'00 存本.txt').read_bytes() and h(b)==c['存本SHA256'] and h(b)[:12]==j['版本指纹']
    chunks=[x.read_bytes()for x in sorted((d/'分章').glob('*.txt'))]
    assert b'\n'.join(chunks)==b and len(chunks)==16
    ch=cloud('chapters-120')
    pos=[r for r in cloud('positions-120')if r['类别']=='分章']
    assert list(map(h,chunks))==[r['SHA256']for r in ch]==[r['SHA256']for r in pos]
    orig=(d/'原页/题署与全文.txt').read_bytes()
    assert h(orig)=='ac262fffd3f0dc669d08525bc9346c036a4123670bf8522d31792fc38e685b4f'
    raw=['']+orig.decode().splitlines();a=['']+b.decode().splitlines()
    assert len(a)==490 and a[489]=='全文完'
    assert all(raw.count(s)==1 for s in a if s)
    loc={};seen=[]
    for j0,r in enumerate(ch,1):
        start,end=map(int,[r['起行'],r['止行']]);h0=int(pos[j0-1]['原网页首段起行'])
        assert end-start==2*(int(pos[j0-1]['原网页末段起行'])-h0-(end==489))
        for i in range(start,end+1,2):
            loc[i]=(j0,raw.index(a[i]),h0+(i-start)//2+(i==489))
            seen.append(loc[i][1])
    assert seen==sorted(set(seen))and len(seen)==245
    if snap:
        from lxml import html
        x=snap.read_bytes()
        assert h(x)=='0f52458c22899fa638c195003113a64dc2105db89e9fb4422a86c091f364e71b'
        nodes={z.sourceline:z.text_content().strip()for z in html.fromstring(x.decode()).xpath('//*[@id="mw-content-text"]//p')}
        assert all(nodes[loc[i][2]]==a[i]for i in loc)
    seq=[z for z in parse((root/'八部制作清单.csv').read_bytes()) if z['卷号']=='2515']
    assert len(seq)==28 and jobs['2515']['制作范围']=='全书 28P' and jobs['2515']['已生成音频']=='是'
    v0,=v.glob('library/*编校/*/2515 *')
    for part,num,size in [('02 正文.txt',1,11),('03 附录.txt',28,3)]:
        z=(v0/part).read_bytes();assert h(z)==seq[num-1]['底稿SHA256']
        s,t=norm(b),norm(z)
        for length in [size,size+1]:
            grams={s[i:i+length]for i in range(len(s)-length+1)}
            assert any(t[i:i+length]in grams for i in range(len(t)-length+1))==(length==size)
    assert [(i,l.index('***')+1)for i,l in enumerate(a)if '***'in l]==[(333,15)]
    assert [i for i,l in enumerate(a)if '清节堂'in l]==[33,293,307,347,401,403,407,411]
    assert [i for i,l in enumerate(a)if '清节院'in l]==[269]
    assert [(i,m.start()+1)for i,l in enumerate(a)for m in re.finditer(r'([一-龟]{3,9})\1',l)]==[(341,94)]
    assert [(i,m.start()+1)for i,l in enumerate(a)for m in re.finditer('的的',l)]==[(43,84),(459,132)]
    assert len(a[27])==389 and a[27][34:37]==a[27][225:228]=='付波军'
    ref=a[27][:34]+'伏'+a[27][35:345]
    assert h(ref)=='61e048fd0863693b0e0c0a86ef54b20d3531337f91ff011deb2e9958ef4b7c80'
    if o:
        def chapter(num):return ['']+g(o,O,f'content/0007/{num:04}.md').decode().splitlines()
        assert chapter(388)[28]==ref
        x=chapter(96);y=chapter(98)
        assert '清节堂'in x[24] and '毛修禹'in x[24] and '清节院'in x[100]
        assert all(w in y[68]for w in ['清节院','毛修禹','皇华寺'])
        assert '谣言'in chapter(393)[48]and '婆家'in chapter(396)[10]
    assert a[27][35:345]==ref[35:] and len(a[27][345:])==44
    assert a[27].count('付波军')==2 and b.decode().count('付波军')==7 and b.decode().count('扶波军')==2
    proof=[['编号','选本行','起位','原字或锚点','分件','题署与全文行','回放HTML行','核读','行SHA256']]
    trial=[['编号','选本行','起位','原字','试校','说明','单处试校行SHA256','单处试校分件SHA256','单处试校整稿SHA256']]
    def point(i,at,word,note):
        assert a[i][at-1:at-1+len(word)]==word,(i,at,word)
        proof.append([K,i,at,word,*loc[i],note,h(a[i])])
    for i,l in enumerate(a):
        for m in re.finditer('清节[堂院]|[扶付]波军',l):
            note='本篇两称并存'if '清节'in m.group()else '保留本篇写法'
            if i==27:note='正篇同段第35位作伏'if m.start()==34 else '正篇同段第226位仍作付'
            point(i,m.start()+1,m.group(),note)
    for i,w,note in [(95,'高年级','学生所属学段，保留'),(177,'和和美美','祝愿叠词，保留'),(253,'上上下下','范围叠词，保留'),(269,'年纪','先按年龄估可改嫁人数'),(269,'太多太多','强调，保留'),(269,'调查调查','动词重叠，保留'),(299,'皇华寺','毛修禹出迎'),(307,'毛修禹','与前任首长来访相连'),(313,'年纪','先按岁数分组'),(313,'接收','吩咐毛所长收生活用品'),(329,'年龄','另一年龄用字'),(333,'***','原星保留，未取得同句'),(337,'登记姓名','登记个人资料'),(341,'询问和登记','承接前段'),(343,'年纪','邻段写年龄'),(359,'人人平等','泛指，保留'),(407,'五十几','有意改嫁者'),(409,'五十多人','后续体检'),(469,'说着说着','持续动作，保留')]:
        point(i,a[i].index(w)+1,w,note)
    for i,at,x,y,why in [
      (27,35,'付','伏','仅列同句异文，未作全篇替换'),
      (43,84,'的的','的','前为条件，后为资料'),
      (313,9,'岁岁','岁','岁数与以上之间重复量词'),
      (337,42,'年级','年纪','年龄分组选人，非学生学段，年龄亦可通'),
      (337,75,'接受','接收','同批生活用品，313行两次明写接收'),
      (341,94,'就知道就知道','就知道','同一推断，前后无转折或应答'),
      (409,98,'健康的人的','健康的人','将会前主语已完整'),
      (459,132,'的的','的','该出的一句在此收束')]:
        point(i,at,x,why)
        k=loc[i][0]-1;before=chunks[k];t=a[i];left=t[:at-1];right=t[at-1+len(x):];after=left+y+right
        assert before.count(t.encode())==1
        q=chunks.copy();q[k]=before.replace(t.encode(),after.encode())
        trial.append([K,i,at,x,y,why,h(after),h(q[k]),h(b'\n'.join(q))])
        assert q[k].count(after.encode())==1
        q[k]=q[k].replace(after.encode(),t.encode())
        assert b'\n'.join(q)==b
    proof[1:]=sorted(proof[1:],key=lambda r:(r[1],r[2]))
    compare=[['选本行','选本起位','选本止位','正篇卷','正篇章','正篇行','性质','选本片段SHA256','正篇片段SHA256','链接']]
    for i,j0,label in [(1,34,'同文'),(35,35,'付与伏'),(36,345,'同文'),(346,389,'本篇续接，保留')]:
        compare.append([27,i,j0,7,388,28,label,h(a[27][i-1:j0]),h(ref[i-1:j0]) if i<346 else '',f'https://github.com/lzjluzijie/lgqm/blob/{O}/content/0007/0388.md#L28'])
    return {'roll-402':proof,'roll-variants-402':compare,'roll-trials-402':trial}
if __name__=='__main__':
    assert 3<=len(sys.argv)<=5
    for key,table in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(key+'.csv').open(encoding='utf-8-sig')as f:assert list(csv.reader(f))==[list(map(str,r))for r in table]
    print('S0724 16件245段，四段版本定位与八处单项回退一致。原库与回放复验',len(sys.argv)>=4,len(sys.argv)==5)
