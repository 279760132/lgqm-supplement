"""第433批项目备份和异题成品。只读私库及公库，不改制作端。"""
import csv,hashlib,re,unicodedata,html,sys
from difflib import SequenceMatcher
from pathlib import Path
V,P=map(Path,sys.argv[1:]);C=P/'sources/cloud';D=Path(__file__).resolve().parent
if not __debug__:raise SystemExit('请启用断言')
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(b):return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',html.unescape(b.decode('utf-8-sig'))).casefold())
def only(data,**filters):
    r,=[q for q in data if all(q[k]==v for k,v in filters.items())]
    return r
def index(p):
    data=rows(p);out={r['编号']:r for r in data};assert len(out)==len(data)
    return out
prod=index(P/'production/list.csv')
cat=index(C/'catalog.csv')
ready=index(C/'ready.csv')
page=index(C/'text/index.csv')
assert page.keys()==ready.keys()=={k for k,r in cat.items() if r['分类']=='A'}=={k for k,r in prod.items()if r['可开始制作']=='是'}
n=count=0
for k,row in ready.items():
    x=page[k];q=prod[k];p=C/'text'/k
    data=(p/'manuscript.txt').read_bytes()
    parts=sorted((p/'chapters').glob('*.txt'))
    assert len(parts)==int(x['正文分件'])and b''.join(part.read_bytes()for part in parts)==data,k
    n+=len(parts);count+=int(x['非空白字符'])
    assert int(x['非空白字符'])==len(''.join(data.decode().split())),k
    assert sha(data)==row['存本SHA256']==x['选本SHA256']==cat[k]['存本SHA256'],k
    assert q['版本指纹']in(sha(data),sha(data)[:12]),k
    assert q['底稿范围']==row['选用范围']==cat[k]['选用范围'],k
    assert q['作品']==row['作品']==x['作品']==cat[k]['作品'],k
print(f'{len(page)}项、{n}件、{count}字，开工表、目录、公开选本与分章一致。')
if str(V)=='-':raise SystemExit
a={name:rows(V/'records/audio'/(name+'.csv'))for name in ('八部制作清单','八部备份核验','公开稿件','全书总表','底稿对照','逐集视频')}
excl=rows(C/'excluded.csv')
for k,num in [('2148',95),('2211',42),('2814',51),('2844',48)]:
    rec=prod[k];t=rec['作品']
    assert rec['可开始制作']=='否'and rec['已生成音频']=='是'and f'{num}/{num}'in rec['制作范围']
    r=only(excl,编号=k)
    assert r['分类']=='F'and f'{num}/{num}' in r['已核范围']
    xx=[q for q in a['八部制作清单']if q['卷号']==k]
    yy=[q for q in a['八部备份核验']if q['书名']==t]
    assert len(xx)==len(yy)==num and len({q['朗读正文SHA256']for q in xx})==num
    for i in range(1,num+1):
        f=only(xx,分集=str(i));g=only(yy,集号=str(i))
        assert f['书名']==t and g['全书集数']==str(num)
        assert f['主讲']==g['主讲'] and f['分集名']==g['分集名']
        assert g['文件校验']=='SHA-256 一致'and float(g['时长秒'])>0
        assert all(re.fullmatch('[a-f0-9]{64}',f[h])for h in ('朗读正文SHA256','底稿SHA256'))
    print(k,t,num,'集，清单与备份核验记录对应。')
hist=V/'library/临高启明同人底稿总集'
data=rows(hist/'底稿索引.csv')
ver=rows(C/'variants-014.csv')
prior=rows(C/'episodes-014.csv')
witness=rows(C/'witnesses-014.csv')
bv='BV1nz12zwEnt'
vol=only(a['全书总表'],卷号='2014')
assert vol['公开分P']=='139'and '缺原目录89'in vol['范围与差异']
assert only(a['公开稿件'],卷号='2014',BV=bv)['分P数']=='139'
for k,i,cid,t in [('2881','39','44041375420','髡菜'),('2841','58','44550720440','艾斯爱慕')]:
    doc=only(a['底稿对照'],卷号='2014',原序=i)
    mp=only(a['逐集视频'],卷号='2014',分P=i)
    record=only(prior,编号=k,分P=i)
    assert mp['BV']==bv==record['BV']and mp['CID']==cid and doc['标题']==t
    assert mp['标题']==record['分集题名']and mp['标题'].endswith(t)
    assert only(excl,编号=k)['证据']==record['回执链接'] and prod[k]['可开始制作']=='否'
    h=only(data,卷号='2014',原序=i)
    old=(V/'cloud/014'/k/'02 整理正文.txt').read_bytes()
    episode=(hist/h['文件']).read_bytes()
    assert sha(episode)==h['SHA256']==doc['SHA256']==only(witness,编号=k,对照='项目分集底稿')['SHA256']
    assert sha(old)==cat[k]['存本SHA256']==only(witness,编号=k,对照='旧页存稿')['SHA256']
    x,y=norm(old),norm(episode)
    ops=SequenceMatcher(None,x,y,autojunk=False).get_opcodes()
    assert [list(r.values())[3:]for r in ver if r['编号']==k]==[list(map(str,z)) for z in ops]
    common=sum(b-a for op,a,b,c,d in ops if op=='equal'and b-a>=15)
    r=only(rows(D/'project-433.csv'),编号=k)
    assert list(r.values())[:11]==[k,'2014',i,t,bv,cid,str(len(x)),str(len(y)),str(common),sha(old),sha(episode)]
    print(k,'分P',i,cid,'连续15字以上命中',common,len(x),len(y))
