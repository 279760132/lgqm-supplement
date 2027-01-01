"""第307批旧域名、原位、异文与试校。只读，默认离线。"""
from pathlib import Path
import argparse,csv,hashlib,io,json,re,subprocess
if not __debug__:raise SystemExit('请打开断言')
HERE=Path(__file__).resolve().parent
PUB='045eb2894095ac65e1312f7dff4588514a5aab49'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
REFS=[
 ('S0775','037','wayback-121',2),('S0443','079','wayback-121',19),
 ('S0768','082','variants-146',2),('S0294','003','variants-146',3),('S0600','079','variants-146',4),
 ('S0638','013','recheck-141',2),('S0183','016','recheck-141',3),('S0635','016','recheck-141',4),
 ('S0585','012','recheck-141',5),('S0633','012','recheck-141',6),('S0358','081','recheck-141',7)]
HOLD={'S0638','S0183','S0635','S0633'}
PAIR={'S0294':'2007','S0600':'S0605'}
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def git(repo,ref,path):return subprocess.check_output(['git','-C',str(repo),'show',ref+':'+path])
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def receipts(folder):
    data={}
    for k,*_ in REFS:
        b=(folder/(k+'.json')).read_bytes()
        data[k]={'SHA256':sha(b),'响应':json.loads(b)}
    return data

def snapshot(north,wiki):
    from lxml import html
    n=git(north,NORTH,'content/beichao/790612.md').decode().splitlines()
    b=wiki.read_bytes()
    assert sha(b)=='17240106678954cbaca2e470a3621a913bbe6fd9a6d7ea61eb9068792a35af08'
    e=html.fromstring(b.decode()).get_element_by_id('mw-content-text')
    w=(e.xpath('.//*[@class="mw-parser-output"]')or[e])[0].text_content().splitlines()
    assert 'panshu' in n[233] and 'panshu' in n[279]
    assert w[132].startswith(n[259].replace(r'\*','*'))
    assert n[341:352:2]==w[156:162]
    return {'北朝':{str(i):sha(n[i-1])for i in (234,260,280,342,344,346,348,350,352)},
            '修订20752':{str(i):sha(w[i-1])for i in (133,157,158,159,160,161,162)},
            '灰机133行首段':sha(w[132][:len(n[259].replace(r'\*','*'))])}

def tables(p,v,pack):
    def cloud(n):return read(git(p,PUB,'sources/cloud/'+n+'.csv'))
    cat={x['编号']:x for x in cloud('catalog')}
    jobs={x['编号']:x for x in read(git(p,PUB,'production/list.csv'))}
    dirs={};texts={};trials=[];access=[];points=[];versions=[]
    for k,batch,name,num in REFS:
        info=cloud(name)[num-2]
        assert info['编号']==k
        job=jobs[k]
        assert job['已生成音频']=='未见' and job['可开始制作']=='待核' and cat[k]['分类']=='B'
        url=info.get('原址',info.get('检索地址')).replace('lgqm.huijiwiki.com','lgqm.huiji.wiki')
        item=pack['旧域名'][k]
        assert item['响应']=={'url':url,'archived_snapshots':{}}
        assert item['SHA256']==sha(json.dumps(item['响应'],ensure_ascii=False,indent=1)+'\n')
        title=info.get('题名')or info.get('对照题名')or info['页面']
        rid=PAIR.get(k,k)
        assert title==jobs[rid]['作品'] or (k=='S0633' and title.endswith('_'+job['作品']))
        d=dirs[k]=v/'cloud'/batch/k
        raw=(d/('00 存本.txt' if k in HOLD else '02 整理正文.txt')).read_bytes()
        assert sha(raw)==cat[k]['存本SHA256'] and sha(raw).startswith(job['版本指纹'])
        lines=texts[k]=['']+raw.decode().splitlines()
        acc=dict(编号=k,作品=job['作品'],署名=cat[k]['署名'],依据表=name+'.csv',依据行=num,拟查题=title,
                 对应编号=rid,关系='异题交叉' if rid!=k else '扩题' if k=='S0633' else '本题',
                 查询地址=url,回执SHA256=item['SHA256'],回执='未返回快照',存本SHA256=sha(raw))
        access.append(acc)
        for i,line in enumerate(lines):
            for m in re.finditer(r'\*+',line):
                note='待核，未据异作或同时期用例补字'
                if k=='S0768' and i==17:note='注号，见第168批'
                if k=='S0358' and i==211:note='原名位置三颗星，北朝转义标记与灰机同，旧纯文导出丢符'
                points.append(dict(编号=k,存本行=i,行内首位=m.start()+1,连续星数=len(m[0]),原行SHA256=sha(line),定位=note))
    assert len(points)==35
    # 以北朝另存本反验原站 Markdown 转义和页内连续六段。旧纯文转存已脱去三星。
    north=pack['异文']['北朝'];wiki=pack['异文']['修订20752']
    copies=list((v/'library').glob('**/未完或待补/S0358 */02 正文.txt'))
    assert copies and all(sha(q.read_bytes())=='a9ccb8b8de7e1700e0e430aa290a3a1ecc3499e255cec42ff49b1bedd62ca7d1'for q in copies)
    a=['']+copies[0].read_text().splitlines()
    b=texts['S0358']
    z=b[211]
    assert z[23:28]=='原名***' and a[193].replace('原名，','原名***，')==z.replace('政治倾向','生活秘书2名……政治倾向')
    assert sha(a[193].replace('原名，',r'原名\*\*\*，'))==north['260']
    assert sha(a[193].replace('原名，','原名***，'))==pack['异文']['灰机133行首段']
    assert b[277]==a[257] and a[259]=='公益行政诉讼状' and b[279]=='诉讼状' and b[417]=='公益诉讼状'
    assert a[261:268:2]==b[281:288:2]==b[419:426:2] and b[427]=='诉讼请求：'
    for ni,wi,ai,bi,ci in [(260,133,193,211,0)]+[(342+2*i,157+i,257+2*i,277+2*i,0 if not i else 415+2*i)for i in range(6)]:
        if ni!=260:assert north[str(ni)]==wiki[str(wi)]==sha(a[ai])
        versions.append(dict(编号='S0358',北朝790612行=ni,灰机20752行=wi,北朝旧导出行=ai,官坛选本行=bi,官坛后文行=ci or '',
           北朝行SHA256=north[str(ni)],灰机行SHA256=wiki[str(wi)],旧导出行SHA256=sha(a[ai]),选本行SHA256=sha(b[bi]),
           后文行SHA256=sha(b[ci])if ci else '',校记={260:'原名三星，旧导出脱符，北朝另有秘书人数一句',342:'接卷动作同字',344:'题名三式，依各版本原题'}.get(ni,'当事人栏同字')))
    assert all('帝国法官' in b[i] for i in (1059,1061,1063))
    assert b[1937].count('杜雯元老')==3 and '杜雯元老' in b[1935] and '杜雯元老' in b[1939]
    assert '伸出双手接过文件' in b[867] and '潘律接过文件' in b[1415] and '潘律双手接过来' in b[2741]
    assert '拥有卓越' in b[2453]
    c=texts['S0600']
    assert '一来你不是是93学社的社员，二来你不是我们归化民' in c[133] and '回去就办理入社手续' in c[143] and '又入了93学社' in c[145]
    for k,i,before,after,why in [
        ('S0600',133,'不是是93','不是93','二来句平行，143、145行仍待入社。保留否定和社名'),
        ('S0358',187,'共和国的的箴言','共和国的箴言','一个领属关系。北朝旧导出169行也重字'),
        ('S0358',277,'伸手结果','伸手接过','下接递卷与开卷，参867、1415、2741行动作。北朝同字存疑，非异本校正'),
        ('S0358',1061,'法官法官','法官','相邻1059、1063均用帝国法官'),
        ('S0358',1937,'元老元老','元老','同段前两称与1935、1939行单称'),
        ('S0358',2453,'拥有拥有','拥有','保留同句下一并列分句的谓语')]:
        line=texts[k][i]
        assert line.count(before)==1
        if i==187:assert before in a[169]
        rec=next(r for r in read((dirs[k]/'目录.csv').read_bytes())if int(r['起行'])<=i<=int(r['止行']))
        seq=rec['顺序'].zfill(3)
        item,=(v/'library').glob(f'**/{k} */分件/{seq} *.txt')
        y,=[j for j,x in enumerate(item.read_text().splitlines(),1)if x==line]
        pos=line.index(before);t=line.replace(before,after)
        assert t[:pos]+before+t[pos+len(after):]==line
        trials.append(dict(编号=k,存本行=i,行首起算位置=pos+1,原文=before,编辑试校=after,依据=why,原发位置=rec['来源'],
                          原分件=seq,原件行=y,原件SHA256=sha(item.read_bytes()),原行SHA256=sha(line),试校行SHA256=sha(t)))
    return {'early-307.csv':access,'early-points-307.csv':points,'witness-307.csv':versions,'trial-307.csv':trials}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('private',type=Path);p.add_argument('public',type=Path)
    p.add_argument('--receipt',type=Path,help='指定回执摘要路径')
    p.add_argument('--raw',type=Path,nargs=3,help='按序指定本批回执目录、北朝Git副本、灰机20752临时页面')
    args=p.parse_args()
    data=(args.receipt or args.private/'cloud/307/early-307.json').read_bytes()
    assert sha(data)=='2a8b8c3b2004c6c68881e1cef06159368a5706e58d04fd359380633f2cb18507'
    pack=json.loads(data)
    if args.raw:
        q,n,w=args.raw
        assert receipts(q)==pack['旧域名'] and snapshot(n,w)==pack['异文']
    for name,rows in tables(args.public,args.private,pack).items():
        assert read((HERE/name).read_bytes())==[{k:str(x) for k,x in r.items()} for r in rows],name
        print(name,len(rows),'行一致')
