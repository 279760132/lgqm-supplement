"""361批同篇用字，复验S0183和S0863，不改选本。"""
from pathlib import Path
import csv,io,subprocess,hashlib,sys,re
if not __debug__:raise SystemExit('请启用断言')
PUB='7aa8eb1eb7ee9695f50a5aa3b1222d5a8d037ff1'
W='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
HOME=Path(__file__).resolve().parent
def git(p,r,name):return subprocess.check_output(['git','-C',str(p),'show',r+':'+name])
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def build(p,v,w):
    def tab(name):return read(git(p,PUB,name+'.csv'))
    cat={r['编号']:r for r in tab('sources/cloud/catalog')}
    jobs={r['编号']:r for r in tab('production/list')}
    bodies={};masks=[];terms=[];counts=[]
    keys=('S0183','S0863')
    for k,bt in zip(keys,['016','102']):
        d=v/'cloud'/bt/k
        b=(d/'02 整理正文.txt').read_bytes()
        assert sha(b)==cat[k]['存本SHA256'] and sha(b)[:12]==jobs[k]['版本指纹']
        assert cat[k]['分类']=='B'and jobs[k]['可开始制作']=='待核'and jobs[k]['已生成音频']=='未见'
        assert b==(d/'00 存本.txt').read_bytes()
        chunks=[z.read_bytes()for z in sorted((d/'分章').glob('*.txt'))]
        refs=[z for z in tab('sources/cloud/chapters-'+bt)if z['编号']==k]
        assert [sha(x)for x in chunks]==[r['SHA256']for r in refs]and b''.join(chunks)==b
        bodies[k]=b
    files=[z for z in (v/'records/audio').glob('*')if z.suffix in ('.csv','.json')]
    assert len(files)==7
    for z in files:
        t=z.read_text(encoding='utf-8-sig').lower()
        assert not any(a.lower()in t for a in [*keys,'王赐的最期','王赐的末期','王赐的最后','图片也会删','墨氏四兄弟','墨衫','董亦直','springwood1987','532213196','4650096003',*[sha(b)[:12]for b in bodies.values()]])
    paths={'S0638':'013','S0133':'021','S0183':'016','S0443':'079','S0635':'016','S0595':'038'}
    for k,r in cat.items():
        if '董亦直'not in r['署名']:continue
        if r['分类']=='A':buf=git(p,PUB,f'sources/cloud/text/{k}/manuscript.txt')
        else:buf=(v/'cloud'/paths[k]/k/'02 整理正文.txt').read_bytes()
        assert sha(buf)==r['存本SHA256'],k
        text=buf.decode()
        counts.append(dict(编号=k,署名=r['署名'],穿着=text.count('穿着'),身着=text.count('身着'),无不=text.count('无不'),无不穿着=text.count('无不穿着'),选本SHA256=sha(buf),来源=r['来源']))
    assert len(counts)==11 and [sum(q[c]for q in counts)for c in ['穿着','身着','无不','无不穿着']]==[29,2,1,0]
    def point(key,i,pos,term,why,url,ref,lines=None):
        l=(bodies[key].decode().splitlines()if lines is None else lines)[i-1]
        assert l[pos-1:pos-1+len(term)]==term,(i,pos,term)
        terms.append(dict(编号=key,行=i,首位=pos,定位词=term,性质及限度=why,原位=ref,行SHA256=sha(l),来源=url))
    def trial(k,b,i,pos,before,after,note):
        s=b.decode().splitlines(keepends=True)
        old=s[i-1];assert old[pos-1:pos-1+len(before)]==before
        s[i-1]=old[:pos-1]+after+old[pos-1+len(before):]
        test=''.join(s).encode()
        s[i-1]=s[i-1][:pos-1]+before+s[i-1][pos-1+len(after):]
        rev=''.join(s).encode()
        assert rev==b
        masks.append(dict(编号=k,底本=note,行=i,首位=pos,原字=before,编辑备校=after,校前SHA256=sha(b),单处试读SHA256=sha(test),回退SHA256=sha(rev)))
    k='S0183';b=bodies[k];d=v/'cloud/016'/k
    records=[r for r in tab('sources/collection-12-parts') if r['编号']==k]
    assert len(records)==9 and [r['发文号或旧稿定位']for r in records]==list('532211939 532212202 532213196 532213497 532213762 532215072 532215340 532217251 532217253'.split())
    base=[]
    for j,r in enumerate(records):
        ix=int(r['顺序']);sec='分件'if j<6 else '附录'
        f,=(v/'library').glob(f'*/分书/{k} */{sec}/{ix:03} *.txt')
        raw=f.read_bytes()
        assert sha(raw)==r['分件 SHA-256'] and r['分件署名']=='董亦直'
        path=d/('分章' if j<6 else '附录')/f'{ix:03}.txt'
        assert path.read_bytes()==raw+(b'\n'if j<5 else b'')
        base.append(raw.decode().splitlines())
    s=b.decode().splitlines()
    assert [(i,m.start()+1)for i,l in enumerate(s,1)for m in re.finditer(r'\*\*',l)]==[(25,156),(37,223),(43,126),(49,68)]
    assert b.decode().count('穿着')==10
    for i,pos,word,why in [(19,199,'穿着','第三件动词'),(23,219,'穿着','同楼另一处动词'),(23,274,'无不','同楼紧邻的全称句式'),
                          (25,155,'无**着','中间双星，非作者明字'),(33,539,'穿着','下一楼，紧接同一衣物名词'),
                          (37,223,'**','首版词位保留'),(43,126,'**','首版词位保留'),(49,68,'**','首版词位保留')]:
        ix=next(j for j,end in enumerate([8,14,26,36,48,63])if i<=end)
        loc=i-[0,8,14,26,36,48][ix]
        assert base[ix][loc-1]==s[i-1]
        point(k,i,pos,word,why,records[ix]['阅读地址'],f'第{ix+1}件第{loc}行')
    assert s[24][161:163]==s[32][540:542]=='裙子'
    point(k,27,286,'**','另结局同类词位亦遮，不能反补原版',records[7]['阅读地址'],'附录2第27行',base[7])
    assert base[7][26][283:285]=='感官'and s[36][219:222]=='感官的'
    trial(k,b,25,156,'**','不穿','016原稿，异作身着亦见，不据此定原字')
    k='S0863';b=bodies[k];s=b.decode().splitlines()
    old=git(w,W,'data/wikitext/'+cat[k]['作品']+'.txt').decode().splitlines()
    for i in [1,3,5,7]:assert old[35+i]==s[i-1]
    assert s[4][83]=='*' and s[2][27:31]=='苏府离青'
    for pos,t,why in [(10,'制衣','同段起首叙手艺'),(28,'习得','领起下文所学'),(34,'釗法','同段两端夹证，备校首字为制'),(47,'制法','同段下文对具体衣物用词'),(84,'*','无原图及同篇明文，保留')]:
        point(k,5,pos,t,why,cat[k]['来源']+'#L41','旧页41行')
    trial(k,b,5,34,'釗','制','102原稿，只试一处')
    a=b.decode().splitlines(keepends=True)
    prior=tab('sources/cloud/mo-edits-165')
    assert len(prior)==7
    for r in prior:
        ix=int(r['102行'])-1;pos=int(r['起位'])-1
        assert a[ix][pos]==r['底字']
        a[ix]=a[ix][:pos]+r['试校字']+a[ix][pos+1:]
    b165=''.join(a).encode()
    assert sha(b165)==next(r['试校SHA256'] for r in tab('sources/cloud/mo-trials-165')if r['范围']=='母稿')
    trial(k,b165,5,34,'釗','制','165七处试校，另加一处，不入选本')
    assert sha(chunks[1])==cat['S0863-02']['存本SHA256']
    return {'terms-361.csv':terms,'trial-361.csv':masks,'usage-361.csv':counts}
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('用法：python3 check-terms-361.py 公库 私存 原书库')
    for name,rows in build(*map(Path,sys.argv[1:])).items():
        assert read((HOME/name).read_bytes())==[{k:str(v)for k,v in r.items()}for r in rows],name
        print(name,len(rows))
    print('两部原稿与三项回退均已核验，仍保留B')
