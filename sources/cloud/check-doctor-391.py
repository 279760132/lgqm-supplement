"""《神灯计划》二、四部。补遗根 私存根 [北朝库根 [灰机快照 [北朝原归档]]]。"""
from pathlib import Path
import csv,io,re,sys,hashlib,subprocess,gzip,json
if not __debug__:raise SystemExit('须开启断言')
BASE='e12b6421ff5187c7d7c6d94c41c535d6bf19b61d'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
H='1cd7eba34e3a3d00791aa5be65a630b187e80d676c5c92dad3b38d84961e974a'
M=['S0738','S0601']
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def git(d,rev,path):return subprocess.check_output(['git','-C',str(d),'show',rev+':'+path])
def build(p,v,n=None,snap=None,archive=None):
    def tab(name):return list(csv.DictReader(io.StringIO(git(p,BASE,name+'.csv').decode('utf-8-sig'))))
    def cloud(name,k):return [z for z in tab('sources/cloud/'+name)if z['编号']==k]
    j={z['编号']:z for z in tab('production/list')}
    assert {k for k,r in j.items()if re.search('点亮神灯|你的选择',r['作品'])}==set(M)
    rec=[f for f in (v/'records/audio').glob('*')if f.suffix in ('.csv','.json')]
    assert len(rec)==7
    for f in rec:
        x=f.read_text(encoding='utf-8-sig')
        assert not any(z in x for z in ['神灯计划','石出由','晚到的约瑟','点亮神灯','你的选择','733303','532216998',*[j[k]['版本指纹']for k in M]])
    a={};ch={};b={}
    for k,batch,count in zip(M,['079','055'],[7,9]):
        cat,=cloud('catalog',k)
        assert cat['署名']=='晚到的约瑟' and cat['分类']=='B' and j[k]['可开始制作']=='待核'
        assert all(j[k][col]=='未见'for col in ['已生成音频','已制成视频','已上传B站'])
        d=v/'cloud'/batch/k
        ch[k]=cloud('chapters-'+batch,k)
        parts=[]
        for i,r in enumerate(ch[k],1):
            block=(d/'分章'/f'{i:03}.txt').read_bytes()
            assert int(r['顺序'])==i and sha(block)==r['SHA256']
            parts.append(block)
        b[k]=(d/'02 整理正文.txt').read_bytes()
        assert len(parts)==count and b''.join(parts)==b[k]and sha(b[k])==cat['存本SHA256']and sha(b[k])[:12]==j[k]['版本指纹']
        a[k]=['']+b[k].decode().splitlines()
    s,t=[a[k]for k in M]
    assert [(i,l.index('**')+1)for i,l in enumerate(s)if '**'in l]==[(369,80)]
    assert [(i,l.index('**')+1)for i,l in enumerate(t)if '**'in l]==[(151,86),(473,23)]
    assert t[151][70:75]==t[203][35:40]=='石三的脾气'and '扣你一顶帽子'in t[203] and '瞎指挥'in t[479]
    assert t[159][57:61]=='被很难被'and t[159][101:104]=='可以被'
    assert t[153][154:158]=='正经危坐'
    assert sum(x.count('活性碳')for x in t)==t[159].count('活性碳')==3
    assert sum(x.count('活性炭')for x in t)==74
    orig={}
    for i,r in enumerate(cloud('chapters-005','S0601'),1):
        block=(v/'cloud/005/S0601/原分件'/f'{i:03}.txt').read_bytes()
        assert sha(block)==r['原段SHA256']and r['来源']==ch[M[1]][i-1]['来源']
        for pos,line in enumerate(block.decode().splitlines(),int(r['存本起行'])):orig[pos]=line
    assert all(orig[i]==t[i]for i in (151,153,183,203,473,477))
    assert orig[159].replace('“催化剂饱和”','‘催化剂饱和’')==t[159]
    points=[(3,26,674),(7,30,676),(13,36,679),(173,204,737),(185,216,743),(255,292,788),(269,306,794),(307,344,813),(315,352,817),(327,364,823),(349,390,839),(383,424,855)]
    pids=[11042672,11042691,11042710,11042720,11042727,11042737,11042747]
    if n:
        data=git(n,N,'content/beichao/733303.md')
        assert sha(data)=='d610798d3b281db765648284a2b696e9e4825c59e40a324180cc5325e9185167'
        raw=['']+data.decode().splitlines()
        assert all(raw[w].strip()==s[i]for i,w,y in points)
        assert raw[628].startswith('钟利时 于 2018-1-6 04:31:45') and raw[694].startswith('晚到的约瑟 于 2018-1-8 10:50:43')
        assert '钟利时' in raw[696] and '钟博士' in raw[706] and '执行阶段的技术监理'in raw[706]
        assert '钟利时'in raw[720]and raw[706]in raw[724]and '晚到的约瑟'in raw[752] and '钟博士'in raw[754]
        assert '晚到的约瑟'in raw[794] and '钟博士'in raw[802] and '神灯计划（四）'in raw[802]
    if snap:
        from lxml import html
        data=snap.read_bytes();assert sha(data)==H
        doc=html.fromstring(data.decode())
        page=['']+data.decode().splitlines()
        for i,w,y in points:
            tag,=re.findall('钟利时|钟时利|钟博士',s[i])
            assert tag in page[y]
        e,=doc.xpath('//*[@id="comment-583"]//div[contains(@class,"f-message")]//span')
        assert e.sourceline==3027 and e.text_content().startswith(s[173][72:]) and '钟利时博士'in e.text_content()[len(s[173][72:]):]
    if archive:
        with gzip.open(archive,'rt',encoding='utf-8')as f:
            for line in f:
                if '733303'not in line[:1000]:continue
                obj=json.loads(line)
                if int(obj['tid'])==733303:break
            else:raise AssertionError('未定位北朝原帖')
        posts={int(x['pid']):x for x in obj['posts']}
        assert all(int(posts[pid]['uid'])==110056 for pid in pids+[11059936,11064183,11305066])
        assert all(int(posts[pid]['uid'])==4666 for pid in [11052069,11063914])
        for pid,i in [(11052069,628),(11059936,694),(11063914,720),(11064183,752),(11305066,794)]:assert posts[pid]['post_time']in raw[i]
        for pid in (11059936,11063914):assert raw[706]in posts[pid]['content']
        assert '神灯计划（四）'in posts[11305066]['content']
    loc=[['编号','选本行','起位','原称','分件','发文号','北朝733303行','修订21219回放行','原行SHA256','来源']]
    trial=[['编号','选本行','起位','原字','试校','编辑依据','单处试校行SHA256','单处试校全稿SHA256']]
    def mark(k,i,x,y,note):
        l=a[k][i];assert l.count(x)==1
        q=l.index(x);t1=l[:q]+y+l[q+len(x):]
        z=b[k].splitlines(True)
        z[i-1]=z[i-1].replace(x.encode(),y.encode(),1)
        digest=sha(b''.join(z));assert z[i-1].decode().rstrip('\r\n')==t1
        z[i-1]=(t1[:q]+x+t1[q+len(y):]).encode()+z[i-1][len(t1.encode()):]
        assert b''.join(z)==b[k]
        trial.append([k,i,q+1,x,y,note,sha(t1),digest])
    for k in M:
        for i,l in enumerate(a[k]):
            if k==M[0]and i==425:continue
            for m in re.finditer('钟时利|钟利时|钟博士',l):
                r,=[e for e in ch[k]if int(e['起行'])<=i<=int(e['止行'])]
                seq=int(r['顺序']);w=y=''
                if k==M[0]:
                    (w,y),=[(w,y)for j0,w,y in points if j0==i];pid=pids[seq-1]
                    if archive:assert m.group()in posts[pid]['content']
                else:
                    pid=r['来源'].split('#pid')[-1];assert orig[i].count(m.group())==l.count(m.group())
                loc.append([k,i,m.start()+1,m.group(),seq,pid,w,y,sha(l),r['来源']])
                if m.group()=='钟时利':
                    mark(k,i,m.group(),'钟利时','同句勘误与作者设定相合' if k==M[0] and i==173 else '按作者设定与同人称谓统一，未见该处逐字勘误')
    assert len(loc)==24 and len(trial)==9
    mark('S0601',153,'正经危坐','正襟危坐','按成语备校，未据异本')
    mark('S0601',159,'被很难被','很难被','与同段可以被平行，原分件也有两被')
    return {'doctor-391':loc,'doctor-trials-391':trial}
if __name__=='__main__':
    assert 3<=len(sys.argv)<=6
    for key,z in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(key+'.csv').open(encoding='utf-8-sig')as f:assert list(csv.reader(f))==[list(map(str,r))for r in z]
    print('二、四部16件核合，23处称谓，8处倒名及2处字词单项回退。已核可选原件',len(sys.argv)-3)
