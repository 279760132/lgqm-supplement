"""S0635 只在内存中试校一处双星。参数为私存根目录、补遗根目录。"""
from pathlib import Path
import csv,hashlib,re,sys
if not __debug__: raise SystemExit('请启用断言')
def sha(t):
    return hashlib.sha256(t if isinstance(t,bytes)else t.encode()).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='')as f:
        return list(csv.DictReader(f))
def verify(v,p):
    s=p/'sources'
    batch={'S0635':'016','S0133':'021','S0032':'038','2139':'091'}
    bodies={k:(v/f'cloud/{b}/{k}/02 整理正文.txt').read_bytes()for k,b in batch.items()}
    parts={(r['编号'],int(r['顺序'])):r for r in rows(s/'collection-12-parts.csv')if r['分区']=='正文'}
    prior={int(r['选本行']):r for r in rows(s/'cloud/places-173.csv')if r['编号']=='S0635'}
    assert set(prior)=={43,145,157}
    subj=bodies['S0635']
    assert sha(subj)=='d932c7e1979331c83aa09eb160f8be4699edc2c03b3021a1b1335bf10cd928d6'
    l=['']+subj.decode().splitlines(keepends=True)
    assert [(i,m.start()+1)for i,x in enumerate(l)for m in re.finditer(r'\*+',x)]==[(43,392),(145,105),(157,8)]
    notes=[
        ('S0635',43,366,'激烈的争吵','争吵用词'),
        ('S0635',43,392,'**','强度用词仍不明'),
        ('S0635',59,193,'激烈的争吵','再写商人争吵，未复述星位'),
        ('S0635',137,60,'发抖','受冷动作'),
        ('S0635',137,63,'海风','风引发喷嚏'),
        ('S0635',145,70,'海风','先谈身体受风'),
        ('S0635',145,87,'冷','前句体感'),
        ('S0635',145,96,'围观','后半句原因'),
        ('S0635',145,105,'**','仅此处试校火辣，原星未改'),
        ('S0635',145,180,'害羞','同段明写当事人的情绪'),
        ('S0635',157,1,'海风','再述吹风'),
        ('S0635',157,8,'**','动词无同句依据，不试校'),
        ('S0635',157,22,'哆嗦','受冷动作再次出现'),
        ('S0133',57,26,'火辣辣的','同署异作用词，修饰眼神'),
        ('2139',181,16,'脸上火辣辣的。','异署作品的完整句末搭配'),
        ('S0032',553,9,'阳光','另一用词的日晒语境'),
        ('S0032',553,17,'热辣辣的','异署近似形式，保留另一可能')]
    out=[['编号','批次','选本行','起位','长度','分件','分件行','选本行SHA256','指向','来源']]
    for k,i,j,key,label in notes:
        b=batch[k]
        t,=[r for r in rows(s/f'cloud/chapters-{b}.csv')if r['编号']==k and int(r['起行'])<=i<=int(r['止行'])]
        n=int(t['顺序'])
        q=i-int(t['起行'])+1
        chapter=(v/f'cloud/{b}/{k}/分章/{n:03}.txt').read_bytes()
        assert sha(chapter)==t['SHA256']
        line=chapter.decode().splitlines()[q-1]
        assert line==bodies[k].decode().splitlines()[i-1] and line.startswith(key,j-1)
        if k in ('S0635','S0133'):
            a=parts[k,n]
            f,=v.glob(f'library/*官坛十二辑/分书/{k} */分件/{n:03} *.txt')
            assert a['分件署名']=='董亦直' and a['阅读地址']==t['来源'] and sha(f.read_bytes())==a['分件 SHA-256']
            assert f.read_text(encoding='utf-8').splitlines()[q-1]==line
        if k=='S0635' and key=='**':
            assert sha(line)==prior[i]['原行SHA256']==prior[i]['选本行SHA256']
            assert prior[i]['固定阅读位置']==t['来源'] and int(prior[i]['行内首位'])==j
        out.append([k,b,str(i),str(j),str(len(key)),str(n),str(q),sha(line),label,t['来源']])
    assert l[145][102:109]=='脸上**辣的。'
    edited=l.copy()
    edited[145]=l[145][:104]+'火辣'+l[145][106:]
    assert edited[145][104:108]==bodies['S0133'].decode().splitlines()[56][25:29]
    assert edited[145][102:109]==bodies['2139'].decode().splitlines()[180][15:22]
    assert sha(''.join(edited))=='bf84b53813e2a5032545a9bdbd5839b108ff9c4d38cbd721342b9797a12af1a6'
    edited[145]=edited[145][:104]+'**'+edited[145][106:]
    assert ''.join(edited).encode()==subj
    return out
if __name__=='__main__':
    out=verify(*map(Path,sys.argv[1:]))
    with Path(__file__).with_name('blush-209.csv').open(encoding='utf-8-sig',newline='')as f:
        assert list(csv.reader(f))==out
    print('S0635 三处星位、四篇十七处及内存试校回退核合')
