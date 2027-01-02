"""第358批 2575称谓、北朝三章及同署估字。离线只读。"""
from pathlib import Path
import csv,io,subprocess,hashlib,json,sys,gzip,re,html
from urllib.parse import quote
if not __debug__:raise SystemExit('请启用断言')
PUB='3f6229a649b5caae2708724deaf09f235038983b'
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
N='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
HOME=Path(__file__).resolve().parent
KEY='2575'
PIDS={10790313:'f6b9fe46fc86bccd42838348e63c4ebdf4e11b20cd83ee874d8561abd1f9f99f',
10790317:'32bee4ea53a60c9f9c6caf8d268e9814b8e9731690e3a4bce39b7f2c8b571b33',
10790319:'86d76bdff0ec4457e313fc714123d41dfc0d949649bab75622eceea96a40eed4',
10791701:'f6ad1c14fd5d965573f544580dc25ab66d2b0b6a6b505d22cc676f59983d8e49',
10792789:'29090a731b5f3aaec77a5a20bd8422d1cc27d8e8d25b797c070cfa456795b73a'}
def git(p,r,name):return subprocess.check_output(['git','-C',str(p),'show',r+':'+name])
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def clean(t):return ''.join(t.split())
def raw(f):
    with gzip.open(f)as stream:
        for line in stream:
            if b'725684'not in line:continue
            t=json.loads(line)
            if int(t['tid'])==725684:
                posts={int(z['pid']):z['content'] for z in t['posts']if int(z['uid'])==109692}
                assert {k:sha(x)for k,x in posts.items()}==PIDS
                return {k:clean(html.unescape(re.sub(r'<[^>]*>','',x)))for k,x in posts.items()}
    raise AssertionError('缺北朝725684')
def build(p,v,w,n,f=None):
    def tab(name):return read(git(p,PUB,name+'.csv'))
    cat={r['编号']:r for r in tab('sources/cloud/catalog')}
    jobs={r['编号']:r for r in tab('production/list')}
    j=jobs[KEY]
    assert j['可开始制作']=='待核' and cat[KEY]['分类']=='B'
    assert all(j[c]=='未见'for c in ('已生成音频','已制成视频','已上传B站'))
    files=[z for z in (v/'records/audio').glob('*')if z.suffix in ('.csv','.json')]
    other=[]
    assert len(files)==7
    for z in files:
        t=z.read_text(encoding='utf-8-sig')
        assert not any(a in t for a in ('顺天人在广州','顺天人在临高','潘建龙','杨静波','炸酱面',j['版本指纹']))
        other.extend(l.split(',')[0]for l in t.splitlines()if '2575'in l)
    assert sorted(other)==['0102','2003','2010','2017','2019']
    stats=[];ev=[];comp=[];trial=[]
    for k,batch,est,oldline,line in [('2572','020',25000,1234,27),('2575','029',31000,1452,3)]:
        t=cat[k];assert t['署名']=='杨静波'
        path='data/wikitext/'+t['作品']+'.txt'
        wiki=git(w,W,path).decode().splitlines()
        link='https://github.com/lzjluzijie/lgqm/blob/'+W+'/'+quote(path)+'#L'
        d=v/'cloud'/batch/k
        b=(d/'02 整理正文.txt').read_bytes()
        parts=sorted((d/'分章').glob('*.txt'))
        assert len(parts)==13 and b==b''.join(h.read_bytes()for h in parts) and sha(b)==t['存本SHA256']
        aux=(d/'附录/001.txt').read_text()
        assert f'约{est}字'in wiki[oldline-1] and f'约{est}字'in aux.splitlines()[line-1]
        body=len(clean(b.decode()));app=len(clean(aux))
        assert (body,app)==((25704,1236)if k=='2572'else (29985,1115))
        stats.append(dict(编号=k,署名=t['署名'],作者约数字数=est,正文非空白=body,附录非空白=app,正文减估数=body-est,合计减估数=body+app-est,附录行=line,选本SHA256=sha(b),附录SHA256=sha(aux),旧页=link+str(oldline)))
    assert sha(b)[:12]==j['版本指纹']
    s=b.decode().splitlines()
    assert len(s)==1157 and sum(l.count('潘家的')for l in s)==53
    assert [i for i,l in enumerate(s,1)if '的的'in l]==[489,1059]
    assert s[488][30:34]=='潘家的的' and s[1058][37:39]=='的的'
    assert '（8）'in wiki[23]and '（10+11）'in wiki[24]
    assert not any(l.strip()for l in wiki[1000:1003])and s[802]=='第十章 春忙'
    def point(i,q,term,why):
        l=s[i-1];z=wiki[q-1]
        assert term in l and term in z.replace("'''",'')
        ev.append(dict(编号=KEY,选本行=i,首位=l.index(term)+1,定位词=term,依据及界限=why,旧页行=q,选本行SHA256=sha(l),旧页行SHA256=sha(z),来源=link+str(q)))
    for a in [(31,80,'都叫她“潘家的”','邻居称谓在此明示'),(43,92,'潘家的笑着打断丈夫','对话动作明确称谓所指'),(353,454,'潘家的拿流通券','称谓独立作主语'),
              (459,575,'姓名：沙洋','合同中的名字'),(477,600,'潘家的讲出了','转回惯称'),(489,614,'潘氏夫妇运气不错','先说夫妇二人'),
              (489,614,'潘家的的运气也不错','后说妻子，前一的在称谓内，后一的连接运气'),
              (749,941,'潘家的现在用上了自己的名字','直接对应沙洋'),(801,1000,'签合同','第八章末，约次日来签约'),
              (803,1004,'第十章 春忙','旧页第九个正文题头'),(1059,1334,'买到的的都是','非称谓，099另一处仍作试校')]:point(*a)
    assert '名字——沙洋'in s[748]
    def dropped(indices):
        lines=s.copy()
        for i,pos in indices:
            l=lines[i-1];assert l[pos-2:pos]=='的的';lines[i-1]=l[:pos-1]+l[pos:]
        return ('\n'.join(lines)+'\n').encode()
    before=dropped([(489,34),(1059,39)])
    after=dropped([(1059,39)])
    ref,=[r for r in tab('sources/cloud/variants-099')if r['编号']==KEY]
    assert sha(before)==ref['试校SHA256'] and sha(b)==ref['选本SHA256'] and dropped([])==b
    assert before.replace('潘家的运气也不错'.encode(),'潘家的的运气也不错'.encode())==after
    assert after.replace('买到的都是其他十二个字'.encode(),'买到的的都是其他十二个字'.encode())==b
    for data,where,notes in [(b,'无','029主稿原字保留'),(before,'489行34位、1059行39位','099历史试校，保留证据，不整体采用'),(after,'1059行39位','358单处备校，489行不删字，不入正文')]:
        trial.append(dict(编号=KEY,试删=where,性质=notes,非空白字符=len(clean(data.decode())),SHA256=sha(data)))
    path='content/beichao/725684.md'
    text=git(n,N,path).decode().splitlines()
    assert [i for i,l in enumerate(text,1)if l.startswith('杨静波 于 ')]==[10,16,198,364,394]
    orig=raw(f)if f else {}
    for nr,(pid,lo,hi)in enumerate(zip(PIDS,[12,18,200,372,402],[12,194,290,372,402]),1):
        z=clean(''.join(text[lo-1:hi])).replace('**','')
        if nr<=3:
            word='第'+'一二三'[nr-1]+'章'
            a=z[z.index(word):]
            if f:assert orig[pid][orig[pid].index(word):]==a
            jtxt=clean(parts[nr-1].read_text())
            fix=jtxt
            if nr==3:
                for i,q,r in [(305,400,238),(307,402,240),(309,404,242)]:
                    l=s[i-1];assert l.startswith('“')and l.endswith('。”')
                    assert clean(l[:-1])==clean(wiki[q-1])==clean(text[r-1])
                    fix=fix.replace(clean(l),clean(l[:-1]),1)
            assert fix==a and len(a)==[2831,3539,2361][nr-1]
            notes='除空白与标题格式外逐字相同'if nr<3 else '仅选本305、307、309行末各增加右双引号'
        else:
            a=z;jtxt=''
            assert a==('知乎上的那个也是我'if nr==4 else '是的所以没打算转正')
            if f:assert a in orig[pid]
            notes='知乎稿作者自认'if nr==4 else '仅谈转正意愿，不是章节'
        comp.append(dict(编号=KEY,北朝发文号=pid,原内容节点SHA256=PIDS[pid],北朝镜像行=f'{lo}–{hi}',原正文或答语非空白=len(a),选本非空白=len(jtxt)if jtxt else '',对照=notes,对照文字SHA256=sha(a),来源=f'https://github.com/lzjluzijie/beichao/blob/{N}/{path}#L{lo}-L{hi}'))
    return {'pan-358.csv':ev,'pan-readings-358.csv':trial,'pan-length-358.csv':stats,'pan-posts-358.csv':comp}
if __name__=='__main__':
    if len(sys.argv)not in (5,6):raise SystemExit('用法：python3 check-pan-358.py 公库 私存 原书库 北朝库 [北朝原归档.gz]')
    for name,rows in build(*map(Path,sys.argv[1:])).items():
        assert read((HOME/name).read_bytes())==[{k:str(v)for k,v in r.items()}for r in rows],name
        print(name,len(rows))
    print('2575 称谓保留、北朝五楼、两份作者估数和七份项目记录已核。第九章仍待核。')
