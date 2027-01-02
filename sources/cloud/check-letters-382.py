"""S0049 书信、目录、双星与尾声。参数：补遗库 私存根。"""
import sys,hashlib,re,csv,subprocess,io
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
BASE='41e2f4ad62cdc19caf492e90d63f32432a1c3192'
K='S0049'
T='S0049-39'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def build(p,v):
    def file(a):return subprocess.check_output(['git','-C',str(p),'show',BASE+':'+a])
    def tab(a):return list(csv.DictReader(io.StringIO(file(a+'.csv').decode('utf-8-sig'))))
    def cloud(a):return [r for r in tab('sources/cloud/'+a)if r['编号']==K]
    jobs={r['编号']:r for r in tab('production/list')}
    assert {k for k,r in jobs.items()if re.search(r'扬子江战役|镇江－扬州|董事长与钨矿|架海紫金梁',r['作品'])}=={K,T}
    assert jobs[K]['可开始制作']=='待核'and jobs[T]['可开始制作']=='是'
    assert all(jobs[k][w]=='未见'for w in ('已生成音频','已制成视频','已上传B站')for k in (K,T))
    records=[f for f in (v/'records/audio').glob('*')if f.suffix in ('.json','.csv')]
    assert len(records)==7
    for f in records:
        s=f.read_text(encoding='utf-8-sig').lower()
        assert not any(z in s for z in ['扬子江战役','镇江－扬州','chensf','架海紫金梁','董事长与钨矿','532647171','532648586',jobs[K]['版本指纹'],jobs[T]['版本指纹']])
    d=v/'cloud/013'/K
    h,=(v/'library').glob('*官坛五辑/分书/S0049 *')
    parts=[r for r in tab('sources/collection-5-parts')if r['编号']==K]
    headings=cloud('toc-013')
    ch=cloud('chapters-013')
    a=(d/'附录/001.txt').read_bytes()
    assert a==next((h/'附录').glob('001 *.txt')).read_bytes()
    assert sha(a)==parts[-1]['分件 SHA-256'] and parts[-1]['发文号']=='532646206'
    toc=a.decode().splitlines()
    assert [(i,s)for i,s in enumerate(toc,1)if s.startswith('〔')] ==[(65,'〔原表 1〕'),(75,'〔原表 2〕')]
    assert len(parts)==42 and len(headings)==len(ch)==41
    raw=[];chunks=[];index=[]
    for i,(t,r,z)in enumerate(zip(headings,ch,parts),1):
        assert int(z['顺序'])==int(t['顺序'])==int(r['顺序'])==i
        assert t['发文号']==z['发文号']==r['发文号或分区']
        assert toc[int(t['目录行'])-1]==t['目录题名']
        f,=(h/'分件').glob(f'{i:03} *.txt')
        old=f.read_bytes(); b=(d/'分章'/f'{i:03}.txt').read_bytes()
        assert sha(old)==z['分件 SHA-256']==r['原分件SHA256']
        assert sha(b)==r['整理SHA256']
        assert '〔原表'not in old.decode() and '〔原表'not in b.decode()
        raw.append(old.decode().splitlines());chunks.append(b)
        if i in (31,32,35,36):
            assert t['目录题名']==z['分件名']==r['题名']
            assert b.decode().splitlines()==[s.replace('\u200b','')for s in raw[i-1]]
            index.append([i,t['目录行'],t['目录题名'],z['楼层'],z['发文号'],z['日期'],r['起行'],r['止行'],old.decode().count('\u200b'),sha(old),sha(b),r['来源']])
    body=(d/'02 整理正文.txt').read_bytes()
    assert b'\n'.join(chunks)==body and sha(body)==cloud('catalog')[0]['存本SHA256']and sha(body)[:12]==jobs[K]['版本指纹']
    tail=file('sources/cloud/text/'+T+'/manuscript.txt')
    assert b''.join(chunks[38:])==tail and sha(tail)[:12]==jobs[T]['版本指纹']
    lines=body.decode().splitlines()
    assert len(lines)==3765
    pts=[]
    def point(i,term,note):
        r,=[z for z in ch if int(z['起行'])<=i<=int(z['止行'])]
        j=int(r['顺序']); local=i-int(r['起行'])+1
        before=raw[j-1][local-1];line=lines[i-1]
        assert before.replace('\u200b','')==line
        pos=line.index(term)+1
        pts.append([i,pos,term,j,local,r['发文号或分区'],note,sha(before),sha(line),r['来源']])
    for i,term,note in [
      (2659,'金掌柜','魏藻德联络对象'),(2691,'陈海洋','南京事件当事人'),(2691,'魏爱文','另一位前线当事人'),
      (2697,'密信','第31题末叙述致信'),(2697,'魏相','信件收受者'),
      (2701,'太祖','信中说明出行缘由'),(2701,'孝陵','地点'),(2701,'嬉游观望','失礼举止'),
      (2701,'严正指陈','已向军方反映'),(2701,'直接管束惩戒','陈明权限局限'),
      (2701,'夜长梦多','提醒尽早议定条约'),
      (2719,'回复','第32题已获答复'),(2723,'金某','交代转述来源'),
      (2725,'太祖','同一人物'),(2725,'孝陵','同一地点'),
      (2729,'嬉 游 观 望','同一举止，保留字间空格'),
      (2741,'已训诫','群臣低语，不是信中文字'),(2745,'低语','交代说话层次'),
      (2757,'金掌柜','再次指明来信者'),(2757,'夜长梦多','直接回扣来信措辞'),
      (2921,'江西','第35题矿权与条件'),(2931,'禀告东主','金掌柜答复待办事项'),
      (2931,'董事长','所欲争取的职位'),(2941,'江西','魏藻德拟函去向'),(2941,'董事长','须向皇帝推荐人选'),
      (2945,'素笺','第36题接到另一封无署名来信'),(2947,'金掌柜','由笔迹识别来信人'),
      (2949,'董事长','有了眉目，可以着手'),(2955,'大明朝廷','后续政治判断'),
      (2971,'金某','向三位大臣复述进展'),(2527,'**','第29件，保留原符'),
      (2529,'众人拾柴','评述指明前一个词组'),(2529,'多数','对态度的解释，不是原句复述')]:point(i,term,note)
    assert raw[28][188][135:140]=='，**\u200b '
    found=[i for i,l in enumerate(lines,1)for _ in re.finditer('方能',l)]
    assert found==[1195,1205,1559,2527,2815,2831,3251]
    for i in found:
        l=lines[i-1];offset=l.index('方能')
        s='，** 'if i==2527 else '！'if i==1559 else '，'
        assert l[:offset].endswith(s)
        point(i,'方能',{'，':'紧连逗号','！':'紧连叹号','，** ':'逗号后隔双星和空格'}[s])
    return {'letters':[['选本行','选本首位','定位词','正文件','原件行','发文号','核对','原行SHA256','选本行SHA256','来源'],*pts],
            'letters-parts':[['正文件','目录行','题名','存楼','发文号','发文日期','选本起行','选本止行','原件零宽数','原分件SHA256','选本分件SHA256','来源'],*index]}
if __name__=='__main__':
    for k,data in build(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(k+'-382.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in data],k
    print('382 S0049 四件两组书信，七处方能及尾声三篇验证通过')
