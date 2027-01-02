"""2640 校读。参数为补遗根目录 私存根目录 [原库根目录 回放文件]。"""
import csv,hashlib,io,re,subprocess,sys
from pathlib import Path
if not __debug__:raise SystemExit("请开启断言")
BASE='ebe5404ed7c1b30341f45ec2ed6e76cca0da4aae'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
K='2640'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def build(p,v,original=None,snap=None):
    def get(r,n):return subprocess.check_output(['git','-C',str(r),'show',n])
    def tab(n):return list(csv.DictReader(io.StringIO(get(p,BASE+':'+n+'.csv').decode('utf-8-sig'))))
    def cloud(n):return [r for r in tab('sources/cloud/'+n)if r['编号']==K]
    jobs=tab('production/list')
    j,=[r for r in jobs if r['编号']==K]
    cat,=cloud('catalog')
    assert j['可开始制作']=='待核' and cat['分类']=='B' and cat['署名']=='电子之灵'
    assert all(j[f]=='未见' for f in ['已生成音频','已制成视频','已上传B站'])
    keys=['白大褂的往事','白大褂往事','典林','黄秋寒','5488750738','电子之灵',j['版本指纹']]
    assert [r['编号']for r in jobs if any(k in r['作品'] for k in keys)]==[K]
    rec=[f for f in (v/'records/audio').glob('*') if f.suffix in ('.csv','.json')]
    assert len(rec)==7
    for f in rec:
        s=f.read_text(encoding='utf-8-sig').lower()
        assert not any(k in s for k in keys)
    h,=v.glob('library/*总集/历史底稿/26xx/2640 *.txt')
    g,=v.glob('library/*编校/*/2640 */02 正文.txt')
    b=g.read_bytes()
    assert b==h.read_bytes() and sha(b)==cat['存本SHA256'] and sha(b)[:12]==j['版本指纹']=='4e7b61800858'
    ls=b.splitlines(True)
    assert len(ls)==135
    a={i:q.decode().rstrip('\r\n') for i,q in enumerate(ls,1)if i!=41}
    link,=cloud('wayback-121')
    assert link['修订号']=='17805'
    mapping={int(r['存稿行']):r for r in cloud('lab-positions-239')}
    if original:
        old=get(original,OLD+':data/wikitext/白大褂的往事.txt').splitlines()
        assert '5488750738'in old[10].decode() and '完结'in old[25].decode()
    if snap:
        from lxml import html
        data=snap.read_bytes();assert sha(data)==link['页面SHA256']
        nodes={e.sourceline:e for e in html.fromstring(data.decode()).xpath('//*[@id="mw-content-text"]//p')}
    def verify(i):
        loc=mapping[i]
        assert sha(a[i])==loc['原行SHA256']
        if original:assert old[int(loc['旧页行'])-1].decode()==a[i]
        if snap:assert nodes[int(loc['回放HTML行'])].text_content().strip()==a[i]
        return [loc['旧页行'],loc['回放HTML行']]
    order=[
      (25,'实验员','现场受伤人员所用称谓'),(25,'一周例会','下段开会的时间提示'),
      (27,'走上了台','典林登台'),(29,'10人','小组人数'),(29,'撤你的职','组长责任'),
      (31,'每天下班以后','典林要求各小组读手册的时间'),(31,'相互考试','这次学习的考核办法'),
      (43,'归化民实验员','本段前文将日常要求落实到个人'),(43,'各组每周上报','汇编材料由小组提供'),
      (43,'内部报纸','汇编成报'),(43,'所有归化民实验室','读报要求写成机构名称'),
      (43,'定期考试','考试指向人员，机构也可能泛指其成员'),
      (45,'常态化','工作转入常态'),(45,'接我的班','寻找具体接任者'),
      (53,'黄秋寒来负责','点名拟任人'),(67,'接手化学实验室','当面交办，明确机构与个人'),
      (77,'工作时间','季退思认为安全教育占用工时'),(77,'挪到了下班以后','后述涉及安全教育，未限定为读手册'),
      (79,'外部','对外应接'),(79,'内部','转向岗位职责'),
      (109,'问道','引出答语'),(111,'回答到','回答上一行提问')]
    proof=[['编号','存稿行','起位','锚点','旧页行','回放HTML行','核读','原行SHA256']]
    for i,w,n in order:
        assert a[i].count(w)==1
        proof.append([K,i,a[i].index(w)+1,w,*verify(i),n,sha(a[i])])
    assert [(i,s.index('下班以后')+1)for i,s in a.items()if '下班以后'in s]==[(31,8),(77,105)]
    assert a[7].startswith('?叒叕') and mapping[41]['旧页行']=='90' and mapping[41]['回放HTML行']=='487'
    tests=[['编号','存稿行','起位','原字','试校','旧页行','回放HTML行','性质','依据与保留意见','单处试校后行SHA256','单处试校后全文SHA256']]
    for i,x,y,kind,n in [
      (9,'发的起','发得起','同音备校','表示有能力承担抚恤开支'),
      (25,'很要必要','很有必要','备校','例会将至并有事故，程度副词后接有必要。不能排除作者重字'),
      (29,'心理','心里','同音备校','“慌”和随后的害怕均为内心感受，保留原写也可理解'),
      (43,'归化民实验室','归化民实验员','两读并存','前有25行及本段称谓，后有考试。也可能指单位全员，不径改'),
      (79,'本质工作','本职工作','备校','45、53、67行明确接任安全工作，79行与外部应酬相对'),
      (111,'回答到','回答道','同音备校','109行问道，111行人名后以答语归属收句')]:
        s=a[i];assert s.count(x)==1
        at=s.index(x); t=s[:at]+y+s[at+len(x):]
        trial=ls.copy()
        trial[i-1]=ls[i-1].replace(x.encode(),y.encode(),1)
        assert trial[i-1].decode().rstrip('\r\n')==t
        digest=sha(b''.join(trial))
        trial[i-1]=(t[:at]+x+t[at+len(y):]).encode()+ls[i-1][len(s.encode()):]
        assert b''.join(trial)==b
        tests.append([K,i,at+1,x,y,*verify(i),kind,n,sha(t),digest])
    return {'duty-387':proof,'duty-trials-387':tests}
if __name__=='__main__':
    assert len(sys.argv)in (3,4,5)
    for k,data in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(k+'.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in data]
    print('2640 核合22个位置与6组独立备校，逐处回退一致。原稿未改。旧页、回放已直接复验',len(sys.argv)>=4,len(sys.argv)==5)
