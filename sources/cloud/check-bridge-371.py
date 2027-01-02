"""371 S0639 五回、两处姓名与三组遮字。参数：公库 私存根。"""
from pathlib import Path
import csv,hashlib,io,re,subprocess,sys
if not __debug__:raise SystemExit('请启用断言')
BASE='86efe0bc3541b719be088201e112b616010f1f1a'
K='S0639'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def rows(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def build(p,v):
    def tab(name):return rows(subprocess.check_output(['git','-C',str(p),'show',BASE+':'+name+'.csv']))
    def cloud(name):return tab('sources/cloud/'+name)
    jobs={r['编号']:r for r in tab('production/list')}
    cat={r['编号']:r for r in cloud('catalog')}
    assert cat[K]['分类']=='B' and jobs[K]['可开始制作']=='待核'
    assert all(jobs[K][c]=='未见'for c in ('已生成音频','已制成视频','已上传B站'))
    assert {k for k,r in jobs.items()if '探云手'in r['作品']}=={K}
    records=[f for f in (v/'records/audio').glob('*')if f.suffix in ('.json','.csv')]
    assert len(records)==7
    for f in records:
        assert not re.search('探云手|谢雨晨|项楚|周韦森|陈云轩|吴瘸子|李德甲|53221580[789]|53221581[0123]|66274af8db87',f.read_text())
    d=v/'cloud/078'/K
    body=(d/'02 整理正文.txt').read_bytes()
    assert sha(body)==cat[K]['存本SHA256'] and sha(body)[:12]==jobs[K]['版本指纹']
    chapters=[x for x in cloud('chapters-078')if x['编号']==K]
    chunks=[f.read_bytes()for f in sorted((d/'分章').glob('*.txt'))]
    assert len(chapters)==5 and b''.join(chunks)==body
    assert [sha(x)for x in chunks]==[x['SHA256']for x in chapters]
    posts=[x for x in cloud('forum-parts-078')if x['编号']==K]
    originals={x['发文号']:x for x in tab('sources/continued-parts')if x['编号']==K}
    parts=[]
    for r in posts:
        z=originals[r['发文号']]
        b=(d/'对照'/('发文'+r['发文号']+'.txt')).read_bytes()
        assert sha(b)==r['原分件SHA256']==z['整理后 SHA256']
        assert z['署名']=='谢雨晨' and z['日期'].startswith('2019-9-26')
        parts.append(b)
    old=b'\n'.join(parts).decode().splitlines()
    s=body.decode(); ls=s.splitlines()
    assert len(parts)==6 and len(old)==len(ls)==229 and ls[-1].endswith('全文完')
    assert [i for i,(a,b)in enumerate(zip(old,ls),1)if a!=b]==[95]
    assert [(i,m.start()+1)for i,l in enumerate(ls,1)for m in re.finditer(r'\*\*',l)]==[(27,60),(65,17),(177,48)]
    assert [s.count(x)for x in ['项楚','马林','周韦森','周伟森','韦森']]==[90,1,6,1,7]
    proof=[];edits=[]
    def point(k,i,ls,word,why,n,idx,part,url):
        l=ls[i-1]
        assert part.decode().splitlines()[idx-1]==l
        proof.append([k,cat[k]['署名'],i,l.index(word)+1,word,n,idx,why,sha(l),sha(part),url])
    for i,word,why in [
        (27,'绳索发出','第一回先写受力'),(27,'吱吱嘎嘎','明写声音'),(27,'**','第一处在声字前'),
        (49,'门轴','第二回再写吊桥'),(49,'吱嘎声','见同一座桥'),(49,'断裂','先听见破裂声'),
        (49,'一声嘶鸣','发声者是巨蟒'),(55,'项楚','跳下并抓钩'),(55,'白龙的背上','落点'),
        (55,'一声哀嚎','发声者仍是巨蟒'),(57,'项楚与白龙','两方搏斗'),
        (59,'向项楚','桥两边的叛军冲来'),(61,'项楚和白龙','仍在缠斗'),(61,'崩裂的声音','藤条将断'),
        (63,'马林','全书唯一'),(63,'白龙的背上','与55行落点相同'),(63,'别再往桥上冲','承59至61行'),
        (65,'话音刚落','下一句紧承63行'),(65,'**','藤条断前延续声'),(65,'项楚','仍要用抓钩'),
        (65,'突然断裂','桥断'),(67,'项楚并没有摔死','落水'),(77,'项楚在混战中','第三回上回提要'),
        (127,'岩洞里走出','洞后可接里'),(175,'韦森','对讲机点名'),(177,'洞**出','第三处为子弹来向'),
        (177,'周韦森','第五回两队入场'),(177,'岩洞中杀进','同段洞后用中'),
        (179,'周韦森','三人并列'),(181,'周韦森','两队再现'),(181,'枪口喷出','另一发射动词'),
        (189,'洞口','入口'),(189,'洞内','内部'),(191,'周韦森','对讲机联系'),
        (207,'钱水协','三人再现'),(207,'叶孟言','与179行对读'),(207,'周伟森','仅此一处伟'),
        (207,'周韦森','同段后文复名')]:
        r,=[x for x in posts if int(x['起行'])<=i<=int(x['末行'])]
        point(K,i,ls,word,why,r['发文号'],i-int(r['起行'])+1,parts[int(r['分件'])-1],r['固定链接'])
    for i,col,a,b,num,why in [(63,1,'马林','项楚',2,'同一位置与连续动作'),(207,33,'周伟森','周韦森',5,'同段复名及对讲机点名')]:
        def replace(t,x,y):
            lines=t.decode().splitlines(True)
            j=i-1; l=lines[j]; q=col-1
            assert l[q:q+len(x)]==x
            lines[j]=l[:q]+y+l[q+len(x):]
            return ''.join(lines).encode()
        trial=replace(body,a,b)
        assert replace(trial,b,a)==body
        start=sum(map(len,chunks[:num-1]))
        piece=trial[start:start+len(chunks[num-1])]
        assert b''.join(chunks[:num-1]+[piece]+chunks[num:])==trial
        edits.append([K,i,col,a,b,why,num,sha(chunks[num-1]),sha(piece),sha(body),sha(trial),sha(replace(trial,b,a))])
    for k,bt,note in [
        ('S0042','138',[(7,'舱口里涌出','同署另篇的出口与动词'),(155,'缆绳的断裂','同署写断绳，未写缺词')]),
        ('2271','097',[(65,'院墙内射出','异署另篇，火箭弹')]),
        ('2527','270',[(1427,'炮膛内射出','异署另篇，霰弹')]),
        ('2795','297',[(723,'艇舱内射出','异署另篇，光柱')])]:
        root=v/'cloud'/bt/k
        f,=[f for f in root.glob('*.txt')if sha(f.read_bytes())==cat[k]['存本SHA256']][:1]
        lines=f.read_text().splitlines()
        for i,w,why in note:
            r,=[x for x in cloud('chapters-'+bt)if x['编号']==k and int(x['起行'])<=i<=int(x['止行'])]
            part=(root/'分章'/(r['顺序'].zfill(3)+'.txt')).read_bytes()
            assert sha(part)==r['SHA256']
            point(k,i,lines,w,why,r['顺序'],i-int(r['起行'])+1,part,r['来源'])
    k='S0154'
    root,=(v/'library').glob('*官坛十四辑/分书/S0154 *')
    full=(root/'02 正文.txt').read_bytes()
    assert sha(full)==cat[k]['存本SHA256']
    ls=full.decode().splitlines()
    for i,n,w in [(85,2,'低沉的呻吟'),(121,2,'门轴发出'),(147,2,'呻吟般的吱嘎'),(157,2,'吱嘎……呻吟'),(199,3,'纤维的呻吟'),(203,3,'痛苦呻吟')]:
        r,=[z for z in tab('sources/collection-14-parts')if z['编号']==k and z['分区']=='正文' and int(z['次序'])==n]
        f,=(root/'分件').glob(f'{n:03} *.txt')
        b=f.read_bytes()
        assert sha(b)==r['分件 SHA-256']and r['日期'].startswith('2025-')
        j=b.decode().splitlines().index(ls[i-1])+1
        point(k,i,ls,w,'晚近异署官坛用例',r['章节号或发文号'],j,b,r['阅读地址'])
    return {'bridge':[['编号','署名','选本行','首位','定位词','发文号或分章序','分件行','依据范围','行SHA256','分件SHA256','来源'],*proof],
            'bridge-names':[['编号','选本行','首位','原字','备校','理由','分章','原分章SHA256','独立试校分章SHA256','选本SHA256','独立试校SHA256','回退SHA256'],*edits]}
if __name__=='__main__':
    tables=build(*map(Path,sys.argv[1:]))
    for k,data in tables.items():
        with Path(__file__).with_name(k+'-371.csv').open(encoding='utf-8-sig')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in data],k
    print('371 S0639 复验通过',len(tables['bridge'])-1,'处证据，两项试校已各自还原')
