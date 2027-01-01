"""第184批。参数为公库根、私存根，不改正文。"""
import csv,sys,hashlib
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
def sh(x):return hashlib.sha256(x.encode()if isinstance(x,str)else x).hexdigest()
def data(p):
    with p.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def norm(t):return ''.join(c for c in t if c.isalnum() or c=='*')
points={
'S0600':{9:'张家玉 游船 杜易斌',131:'彭孟阳 张乔 集体婚礼 ** 红裙子',149:'彭孟阳 集体婚礼 ** 红裙子',151:'彭孟阳 张乔 红裙子',159:'张乔 69学社 证婚',171:'彭孟阳 张乔 张家玉',173:'彭孟阳 结婚',285:'宋应升 69学社 佛山 小元老'},
'S0605':{1:'广州 佛山',3:'96学社 张家玉 佛山',5:'小元老 佛山',25:'杜易斌 佛山',31:'彭孟阳 新婚妻子 张乔',105:'彭孟阳 新婚妻子 张乔',189:'集体婚礼 张乔',219:'集体婚礼 花船 杜易斌',491:'彭孟阳 张乔 佛山',495:'彭孟阳 张乔 佛山 广州 小元老'},
'S0292':{51:'申奥学社 老杜 张家玉',95:'肇庆 申奥学社',289:'肇庆动物园',291:'肇庆动物园',323:'肇庆动物园'},
'S0171':{53:'动物园 杜易斌 肇庆',85:'动物园 宋应升',113:'动物园 肇庆',191:'申奥学社 韶关分社',219:'申澳学社',275:'申奥学社 肇庆'}}
def verify(p,v):
    rows=[['编号','选本行或条目','类型','分件','原件行','发文号','选本行SHA256','原件行SHA256','原始来源']]
    books={r['编号']:r for r in data(p/'sources/cloud/catalog.csv')}
    src=p/'sources'
    parts=data(src/'collection-3-parts.csv')+data(src/'collection-5-parts.csv')
    for k,j in [('S0600','079'),('S0605','019'),('S0292','019'),('S0171','021')]:
        d,=v.glob('library/*/分书/'+k+' *')
        f=v/'cloud'/j/k/'02 整理正文.txt'
        assert books[k]['署名']=='杜易斌' and sh(f.read_bytes())==books[k]['存本SHA256']
        a=['']+f.read_text().splitlines()
        lines={}
        for r in parts:
            if r['编号']!=k:continue
            a1=r['分区']
            if a1!='正文' and k!='S0292':continue
            pid=r.get('发文号',r.get('章节或发文号'))
            order=int(r['顺序'])
            g,=(d/('分件'if a1=='正文'else '附录')).glob(f'{order:03} *.txt')
            assert sh(g.read_bytes())==r['分件 SHA-256'] and pid in r['阅读地址']
            raw=g.read_text().splitlines()
            if a1=='附录':
                assert pid=='532509485' and 'OPGLGPT'in raw[0] and '模板'in raw[0]
                for i in (1,3,11,13):
                    if i>1:assert '肇庆动物园' in raw[i-1]
                    rows.append([k,'附录','模板声明'if i==1 else'生成模板',str(order),str(i),pid,'',sh(raw[i-1]),r['阅读地址']])
                continue
            for pos,s in enumerate(raw,1):
                lines.setdefault(norm(s),[]).append([str(order),str(pos),pid,sh(s),r['阅读地址']])
        for i,words in points[k].items():
            assert all(w in a[i] for w in words.split()),(i,k)
            (order,pos,pid,sha,url),=lines[norm(a[i])]
            tag='明字与双星分核'if '**'in words else '肇庆动物园情节'if '动物园'in words else '学社用名'if '学社'in words else '人物与事件'
            rows.append([k,str(i),tag,order,pos,pid,sh(a[i]),sha,url])
    for k,part,i,terms in [('2006','0068',22,'六九学社 申奥学社 杜易斌'),('2017','0008',72,'杜易斌 申奥学社'),('2017','0019',30,'五仙观 申奥学社'),('2017','0019',78,'张家玉 申奥学社'),('2017','0027',16,'申澳学社'),('2017','0027.01',16,'申澳学社')]:
        rel=f'content/{k}/{part}.md'
        t=(p/rel).read_text().splitlines()[i-1]
        assert all(w in t for w in terms.split())
        rows.append([k,part,'异作称呼',part,str(i),'','',sh(t),'../../'+rel+'#L'+str(i)])
    f,=v.glob('library/*/历史底稿/*/2844 *txt')
    x=f.read_text().splitlines()[1972]
    y=(v/'cloud/036/2844-R/02 整理正文.txt').read_text().splitlines()[1900]
    assert x==y and '69学社'in x and '杜易斌'in x
    rows.append(['2844-R','1901','旧版与重开版同句','2844','1973','',sh(y),sh(x),books['2844-R']['来源']])
    return rows
if __name__=='__main__':
    rows=verify(*map(Path,sys.argv[1:]))
    assert rows==list(csv.reader(Path(__file__).with_name('society-184.csv').read_text(encoding='utf-8-sig').splitlines()))
    print('OK',len(rows)-1)
