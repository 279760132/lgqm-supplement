"""《新任的文宣相秦元老》同源占位与引文。补遗根 私存根 [原库根 [修订18710的121批回放件]]。"""
import sys,csv,re,hashlib,json,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
BASE='208e6338e1ffed3a496cf0833dcb440dcddcd322'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
BR='49b05466de07f6abf6c4753d05a6255e1b60af07021135fd05002f05871b9b91'
K,L='2460-25','2460-30'
def h(x):return hashlib.sha256(x if isinstance(x,bytes)else x.encode()).hexdigest()
def g(p,v,f):return subprocess.check_output(['git','-C',str(p),'show',v+':'+f])
def norm(x):return re.sub(r'[\W_]+','',x)
def marks(x):return [(a.start()+1,a.group())for a in re.finditer('xx+',x)]
def build(p,v,o=None,snap=None):
    def tab(f):return list(csv.DictReader(io.StringIO(g(p,BASE,f+'.csv').decode('utf-8-sig'))))
    jobs={x['编号']:x for x in tab('production/list')}
    cat={x['编号']:x for x in tab('sources/cloud/catalog')}
    aud=[a for a in (v/'records/audio').glob('*')if a.suffix in ['.csv','.json']]
    assert len(aud)==7
    for f in aud:
        s=f.read_text(encoding='utf-8-sig')
        assert not any(w in s for w in ['新任的文宣相秦元老','天津议和','秦瑞雨的日常','终于当选',jobs[K]['版本指纹'],jobs[L]['版本指纹']])
    lines={}
    for k,c,r,b,n in [(K,'B','待核','080',6),(L,'D','否','082',10)]:
        d=v/'cloud'/b/k
        x=(d/'02 整理正文.txt').read_bytes()
        parts=[j.read_bytes()for j in sorted((d/'分章').glob('*.txt'))]
        assert len(parts)==n and b''.join(parts)==x
        assert [h(t) for t in parts]==[t['SHA256']for t in tab('sources/cloud/chapters-'+b)if t['编号']==k]
        assert h(x)==cat[k]['存本SHA256'] and jobs[k]['版本指纹']==h(x)[:12]
        assert cat[k]['署名']=='表情生动泰瑞尔'and cat[k]['分类']==c and jobs[k]['可开始制作']==r
        assert all(jobs[k][y]=='未见'for y in ('已生成音频','已制成视频','已上传B站'))
        lines[k]=['']+x.decode().splitlines()
    assert '拔出了几座后'in lines[K][155]
    idx=json.loads((v/'inventory/library.json').read_text())
    name,=[n for n,a in idx.items()if a[1]==BR]
    br=(v/'library'/name).read_bytes()
    assert h(br)==BR
    branch=['']+br.decode().splitlines()
    if o:
        wb=g(o,OLD,'data/wikitext/新任的文宣相秦元老.txt')
        assert h(wb)=='1291175a5eda51f4a958b4653c6affd1a8a0a1fcef511f7f398592a9709df8a3'
        wiki=['']+wb.decode().splitlines()
    if snap:
        from lxml import html
        raw=snap.read_bytes()
        assert h(raw)=='09b0064f8dada585ff6478739d273ab0fc90f740c63e1ffacb727317648809fd'
        web={e.sourceline:e.text_content().strip()for e in html.fromstring(raw.decode()).xpath('//*[@id="mw-content-text"]//p')}
    data=[['编号或参照','整理行','支线行','原库行','18710回放源码行','起位','原符','位置解释与保留事项','支线段SHA256','整理段SHA256']]
    rows=[('',0,41,0,552,58,'xx','接在军队一词后，未能确定指代，不能据相邻主题补字'),
          ('',0,245,0,745,881,'xxx','教师直接称呼学生，三字母不对应人数或金额'),
          (K,405,1575,1909,1537,28,'xx','木料体积数量，单位为方，不以403及407行船数代入'),
          (K,527,1703,2041,1605,189,'xx','被动句的动作位置，非数量，不猜动词'),
          (L,529,2307,2761,1974,228,'xxx','217至235位模拟标题中月收入额，非已知情节数字'),
          (L,535,2313,2767,1977,138,'xx','129至185位话语内食堂指称，不代填地名'),
          (L,693,2471,2929,2067,136,'xx','106与179位两引文之间的叙述中指部门，不用后称替换')]
    assert [(i,j,x)for i,t in enumerate(branch)for j,x in marks(t)]==[(r[2],r[5],r[6])for r in rows]
    assert [(k,i,j,x)for k,a in lines.items()for i,t in enumerate(a)for j,x in marks(t)]==[(r[0],r[1],r[5],r[6])for r in rows if r[0]]
    for k,i,u,w,z,j,x,e in rows:
        t=branch[u]
        if k:assert norm(t)==norm(lines[k][i])
        if o and w:assert norm(t)==norm(wiki[w])and marks(wiki[w])==[(j,x)]
        if snap:assert norm(t)==norm(web[z])and marks(web[z])==[(j,x)]
        data.append([k or '支线参照',i or '',u,w or '',z,j,x,e,h(t),h(lines[k][i])if k else ''])
    a=lines[L]
    assert a[529][225:233]=='月入xxx流通券'and 'xx食堂'in a[535]and 'xx部门'in a[693]
    table=[['编号','整理行','支线行','原库行','原位','原符','试校','依据（编辑判断）','试校后引号对数','原行SHA256','试校行SHA256']]
    openq=lambda at,why:(at,'”','“',why)
    patches={
      529:[openq(19,'感叹引语起'),openq(419,'段末发言起')],
      533:[openq(189,'乐平发言起')],
      535:[(109,'”','','85位已经结束引语，随后为交付动作'),openq(195,'乐平问话起'),(242,'','”','241位句点后闭合，537行换人')],
      537:[openq(21,'乐平回复'),openq(64,'秦瑞雨解释'),openq(135,'乐平回应'),openq(199,'秦瑞雨提问'),(321,'，','。”','304位起的话语在演示动作前止，322位起为第三人称叙述'),openq(359,'演示后再次发言')],
      693:[openq(1,'首句引语'),(22,'“','”','转入叙述')],
      695:[openq(5,'人物称号起'),(10,'“','”','称号止于人名前')]}
    for i in [*range(529,538),*range(693,726)]:
        s=a[i];u=i+1778;w=i+(2232 if i<600 else 2236)
        assert s==branch[u]
        if o:assert s==wiki[w]
        if snap and i<=537 and s:assert s==web[1974+(i-529)//2]
        q=patches.get(i,[]);t=s
        for j,x,y,_ in q[::-1]:
            assert j<=len(s)+1 and s[j-1:j-1+len(x)]==x
            t=t[:j-1]+y+t[j-1+len(x):]
        r=t
        for j,x,y,_ in q:
            assert r[j-1:j-1+len(y)]==y
            r=r[:j-1]+x+r[j-1+len(y):]
        quotes=re.findall('[“”]',t)
        assert r==s and quotes==list('“”'*(len(quotes)//2)) and norm(t)==norm(s)
        for j,x,y,why in q:table.append([L,i,u,w,j,x,y,why,len(quotes)//2,h(s),h(t)])
    return {'codes-407':data,'codes-quotes-407':table}
if __name__=='__main__':
    for k,t in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(k+'.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in t]
        print(k,len(t)-1)
