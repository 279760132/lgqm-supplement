"""第320批 S0633 可逆编辑校读。只读三份本地资料。"""
import argparse,csv,hashlib,io,re,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
HOME=Path(__file__).resolve().parent
PUB='6c3513e48c6639ea98c59a952d333646c820fdfe'
NORTH='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
KEY='S0633'
OLD='4c11c16f1d0d113ed526dd71f5c4f069d3a368a25b0e3afc06c1ac3c5f4ff887'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes) else b.encode()).hexdigest()
def size(t):return len(''.join(t.split()))
def get(repo,rev,name):return subprocess.check_output(['git','-C',str(repo),'show',rev+':'+name])
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def checktable(p,rs):
    assert read(p.read_bytes())==[{k:str(v)for k,v in r.items()}for r in rs],p
def single(paths):
    ps=list(paths);assert len(ps)==1,ps
    return ps[0]
def build(p,v,n):
    def tab(name):return read(get(p,PUB,name+'.csv'))
    jobs={r['编号']:r for r in tab('production/list')}
    cat={r['编号']:r for r in tab('sources/cloud/catalog')}
    assert {k for k,r in cat.items() if r['署名']=='梅东的狮子'}=={KEY,'S0255'}
    assert cat['S0255']['作品']=='外派风云' and cat['S0255']['分类']=='E'
    assert cat[KEY]['存本SHA256']==OLD and cat[KEY]['分类']=='B'
    assert jobs[KEY]['可开始制作']=='待核' and jobs[KEY]['版本指纹']==OLD[:12]
    assert all(jobs[KEY][x]=='未见' for x in ('已生成音频','已制成视频','已上传B站'))
    assert not any(jobs[KEY][x] for x in ('制作范围','BV'))
    wiki=single(r for r in tab('sources/cloud/recheck-141') if r['编号']==KEY)
    assert [wiki[x] for x in ('目录序','题名','目录署名','目录末更','目录状态')]==['1261','外派风云外传_江南髡戏','梅东的狮子','2019-08-17','完结']
    d=v/'cloud/012'/KEY
    base=(d/'00 存本.txt').read_bytes()
    assert sha(base)==OLD and base==(d/'02 整理正文.txt').read_bytes()
    old=base.decode().splitlines()
    assert len(old)==187 and old[-1]=='【暂完结】'
    raw=single(r for r in (v/'library').glob('*/分书/S0358 */对照/原楼整理稿.txt'))
    assert sha(raw.read_bytes())=='c5f9ebabfee5335ad45050aa59c21a9d873113fd0b7ad6328764db0c1edb5ef3'
    e=[];edits=[];segments=[];parts=[];assembled=[]
    def proof(ident,ref,b,i,phrase,note,link):
        l=b.decode('utf-8-sig').splitlines()[i-1]
        assert l.count(phrase)==1,(ident,ref,i,phrase)
        e.append(dict(编号或帖号=ident,材料=ref,行=i,列=l.index(phrase)+1,定位短语=phrase,证据范围=note,原件SHA256=sha(b),行SHA256=sha(l),来源=link))
        return l
    def north(t,i,phrase,note):
        path=f'content/beichao/{t}.md'
        return proof(t,'北朝历史导出',get(n,NORTH,path),i,phrase,note,f'https://github.com/lzjluzijie/beichao/blob/{NORTH}/{path}#L{i}')
    pilot=single(r for r in tab('sources/forum-chapters')if r['章节号或发文号']=='532186785')
    original=proof('S0358','官坛原楼整理稿',raw.read_bytes(),41,'基建**','同站原楼双星，2019-07-20',pilot['阅读地址'])
    alt=north(790612,48,'基建高潮','异署北朝同段，提供同站旧校例对应的明字')
    chapter=single((raw.parent.parent/'分件').glob('002 *.txt')).read_bytes()
    assert sha(chapter)==pilot['校读分件 SHA-256']
    corrected=proof('S0358','校读第2件',chapter,23,'基建高潮','旧校读来自北朝，不能作官坛明字反例',pilot['阅读地址'])
    assert original.replace('基建**','基建高潮')==corrected
    common='接着进入了基建高潮，潘律又开上了工程车'
    assert common in corrected and common in alt
    north(667321,10480,'同人创作小高潮','仅旁证创作活动兴盛的用词')
    north(769358,22,'迎来了第一次小高潮','仅旁证迎来和小高潮的搭配')
    north(677763,1442,'最终的高潮','仅旁证情节安排的搭配')
    for pid,idx,where,w in [('532187006',5,'附录','高峰'),('532187002',115,'分件','结局')]:
        r=single(x for x in tab('sources/collection-13-parts')if x['发文号或旧稿定位']==pid)
        f=single(f for f in (v/'library').glob('*/分书/S0650 */'+where+'/*.txt') if sha(f.read_bytes())==r['分件 SHA-256'])
        proof('S0650','官坛'+pid,f.read_bytes(),idx,w,'同站2019-07-21明字，仅供反查',r['阅读地址'])
    rs=[r for r in tab('sources/collection-3-parts') if r['编号']==KEY]
    assert [r['章节或发文号']for r in rs]==['532197416','532199459','532199461','532200058','532202555','532197415','532202555','532202556']
    for j,r in enumerate(rs):
        f=d/('分章' if j<5 else '附录')/(r['顺序'].zfill(3)+'.txt')
        assert sha(f.read_bytes())==r['分件 SHA-256']
        if j<5:assembled.append(f.read_bytes())
    assert b'\n'.join(assembled)==base
    def note(j,i,word,why):
        target=(d/'附录'/f'{j:03}.txt').read_bytes()
        return proof(KEY,'附录'+str(j),target,i,word,why,rs[4+j]['阅读地址'])
    note(1,7,'18、19楼','作者目录将两个楼位同编为第二节')
    note(1,11,'火器少女小圆','第四节副题只入目录')
    note(2,1,'暂完结','暂回主作，有新构思可能再写')
    note(3,1,'部分名称说明','作者对照表另存')
    starts=[1,53,59,89,127,188]
    for i,w,why in [(29,'皮影戏班子','戏剧创作先有皮影戏'),(29,'布袋戏，使得','新戏种加入，创作一时兴盛'),
                   (29,'迎来了小**','对象是艺术创作'),(29,'荣升为','房新因这次机会升职'),
                   (121,'小丑皇决战','剧本梗概的最后决战'),(123,'结尾处','第三节对结尾已有明字'),
                   (127,'击败了代善','刚演到中途一役'),(127,'距最终的**','进度尚未到剧情顶点'),
                   (127,'胜利','同一段明字'),(129,'最终决战','同楼另一出戏明字，不挪补前文'),
                   (185,'江南艺术团团长','人事任命落定'),(187,'【暂完结】','四节至此收束')]:
        j=max(j for j,a in enumerate(starts)if a<=i)
        proof(KEY,'012存本',base,i,w,why,rs[j]['阅读地址'])
    slots=[(i,m.start()+1) for i,l in enumerate(old,1) for m in re.finditer(r'\*+',l)]
    assert slots==[(29,297),(127,66)]
    new=old.copy()
    for (i,c),j,why in zip(slots,[0,4],['新戏种接连引入，戏剧创作迎来一时兴盛','该剧演至代善败阵，距离全剧情节顶点尚远']):
        l=old[i-1];assert l[c-1:c+1]=='**'
        new[i-1]=l[:c-1]+'高潮'+l[c+1:]
        edits.append(dict(编号=KEY,原稿行=i,起列=c,止列=c+1,原形='**',编辑推校='高潮',依据=why,证据等级='同站遮法及语境推校，未取得作者未遮同句',原分件=j+1,分件行=i-starts[j]+1,原行SHA256=sha(l),校行SHA256=sha(new[i-1]),来源=rs[j]['阅读地址']))
    full=('\n'.join(new)+'\n').encode()
    recover=new.copy()
    for i,c in slots:
        l=recover[i-1];recover[i-1]=l[:c-1]+'**'+l[c+1:]
    assert ('\n'.join(recover)+'\n').encode()==base
    assert size(full.decode())==12142 and b'*' not in full
    for left,right in ['“”','‘’','《》','【】']:
        depth=0
        for l in new:
            for x in l:
                depth+=(x==left)-(x==right)
                assert depth>=0
        assert depth==0
    for j,r in enumerate(rs[:5]):
        start=starts[j];end=starts[j+1]-1
        chunk='\n'.join(new[start-1:end])+'\n'
        parts.append(chunk.encode())
        segments.append(dict(编号=KEY,顺序=j+1,分件名=r['分件'] if j<4 else '第四节 火器少女小圆',起行=start,止行=end,非空白字符=size(chunk),SHA256=sha(chunk),来源=r['阅读地址']))
    assert b''.join(parts)==full
    terms=[KEY,'外派风云','梅东的狮子','江南髡戏','江南髠戏','江南髡戲','江南髠戲','thread-2562-','霹雳布袋戏','百老汇','战斗暴龙兽大战黄台吉','火器少女小圆',OLD[:12],sha(full)[:12]]
    terms.extend(r['章节或发文号'] for r in rs)
    terms.extend(r['SHA256'][:12] for r in segments)
    terms.extend(r['分件 SHA-256'][:12]for r in rs[:5])
    used=0
    for f in (v/'records/audio').glob('*'):
        if f.suffix in ('.csv','.json'):
            t=f.read_text(encoding='utf-8-sig')
            assert not [w for w in terms if w in t],f.name
            used+=1
    assert used==7
    return {'stage-320.csv':edits,'evidence-320.csv':e},segments,parts,full
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for k in ['public','private','north']:ap.add_argument(k,type=Path)
    ap.add_argument('--draft',type=Path,help='校验临时选本 S0633 目录')
    a=ap.parse_args()
    tables,rows,parts,body=build(a.public,a.private,a.north)
    for name,rs in tables.items():checktable(HOME/name,rs)
    if a.draft:
        full=a.draft/'02 整理正文.txt';chapters=a.draft/'分章'
        checktable(a.draft/'目录.csv',rows)
    else:
        d=a.public/'sources/cloud/text'/KEY;full=d/'manuscript.txt';chapters=d/'chapters'
        prior=read((HOME/'chapters-320.csv').read_bytes())
        assert [r for r in prior if r['编号']==KEY]==[{k:str(v)for k,v in r.items()}for r in rows]
    assert full.read_bytes()==body
    assert [f.read_bytes()for f in sorted(chapters.glob('*.txt'))]==parts
    print(KEY,'两项推校可逆，四节五件逐字节拼合，非空白字符',size(body.decode()),'SHA256',sha(body))
