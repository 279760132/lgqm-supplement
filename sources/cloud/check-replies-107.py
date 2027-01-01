"""离线核对五份另署回帖。参数与样本范围见 replies-107.md。"""
from pathlib import Path
from collections import Counter
import sys, hashlib, io, csv, re, subprocess, runpy, unicodedata, tarfile
orig='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
old='8f230206025d0cdf9686bd2cbf62e90e3984727a'
north='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
mirror='d739be8b7104ac65f39880cc9f0e01a2737dcb7a'
pr='e418344951b3dde587b57ddeb74b3898775a50f5'
receipt='3205c4921a330bbbf4b6b5d9f9736cc122b0f976'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(s):return ''.join(x for x in unicodedata.normalize('NFKC',s).casefold() if x.isalnum())
def data(repo,rev,name):return subprocess.check_output(['git','-C',repo,'show',rev+':'+name])
def text(repo,rev,name):return data(repo,rev,name).decode('utf-8-sig').splitlines()
def table(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def encode(lines):return ('\n\n'.join(lines)+'\n').encode()
def pack(pub,files):
    proc=subprocess.Popen(['git','-C',pub,'archive',pr,'--',*files],stdout=subprocess.PIPE)
    with tarfile.open(mode='r|',fileobj=proc.stdout)as t:
        for f in t:
            if f.isfile():yield Path(f.name).parent.name,t.extractfile(f).read()
    assert proc.wait()==0
def check(book,bc,sjk,pub,private=None):
    def n(i):return text(bc,north,f'content/beichao/{i}.md')
    def page(title):return text(book,orig,'data/wikitext/'+title+'.txt')
    def rows(name,rev=pr):return {r['编号']:r for r in table(data(pub,rev,name+'.csv'))}
    t=page('琼山五君子墓碑记');w=page('刘氏财团的黑历史')
    assert '3660484'in t[6] and '盗泉子'in t[5] and '琼山五君子墓碑记'in n(652460)[745]
    assert [t[i-1]for i in (68,70,92)]==['==戴鄂回复==','下水道里的鳄鱼：','==汉家天子使 复曰==']
    assert '2851660862?see_lz=1'in w[10]and '互市牙郎徐大人'in w[55]and 'filo2001'in w[72]
    assert '原注'in w[98]and '未完结'in w[25]
    x=n(773055);y=text(sjk,mirror,'content/9025/773055.md');z=text(book,old,'hugo/content/9025/773055.md')
    assert x[11].startswith('改编自：') and 'dajia.qq.com'in x[11]
    assert x[119].startswith('钟利时 于 ')and x[127].startswith('bart 于 ')and '另写'in x[135]
    assert x[139]==y[123]==z[418] and x[139].startswith('项天鹰 于 ')
    pieces=[t[71:88:2]+[re.sub(r'<[^>]+>','',t[89]).strip()],t[93:118:2],w[58:63:2],
            [s.replace('{{quote|','').replace('}}','').strip()for s in w[75:96:2]+[w[98],w[101]]],x[147:158:2]]
    assert len(''.join(w[98].split()))==143
    assert [s+'  'for s in pieces[-1]]==z[432:443:2]
    assert all(a.replace(' ','')==b.replace(' ','')for a,b in zip(pieces[-1],y[129:140:2]))
    assert sum(len(s)for s in y[129:140:2])-sum(len(s)for s in pieces[-1])==3
    ids=['b5e6fce63d9d8f21ea8cd351f2b4a3bf24e5b42f673d4c1cee50064041327d7a',
         'e309ade23805c0cf2ddffb38aba1e8d46917d6b4c63aa840194b3e6ce16b21d7',
         '922c51beb91ba55006c579a16013330a39475ae496b5fedf25fea06ede72134f',
         '22666a2bab08a240607ee9e01c3108ddbe138d1b355e1de6e8c4edf311367cb5',
         'b1561a8bb0137767a4b9352ea5f0bfe0bfd23099cd5d86c5bde9457d58e7ae32']
    assert [sha(encode(v))for v in pieces]==ids
    assert [len(''.join(''.join(v).split()))for v in pieces]==[670,200,266,1148,915]
    assert '邓铂鋆'in n(732352)[2361] and '商业转载'in n(732352)[2367]
    assert '论坛转'in n(726605)[1009] and '米泽藩'in n(726605)[1005]
    print('五处取文、版次、署名和附注通过。')
    prod=rows('production/list');ready=rows('sources/cloud/ready');pubset=rows('sources/cloud/text/index')
    for entry in [prod['2622'],rows('production/list',receipt)['2622']]:
        assert entry['版本指纹']=='e440e9f23026'and '戴鄂回帖另存'in entry['底稿依据'] and '1/1'in entry['制作范围']
    selected={k for k,r in prod.items()if r['已生成音频']in ('是','部分')}
    assert sorted(k for k in selected if k.startswith('26'))=='2610 2621 2622 2626 2635 2639 2646 2658 2676 2682 2695 2696'.split()
    assert not set(ids)&{r['存本SHA256']for r in ready.values()}
    targets=selected&ready.keys()
    result=dict(pack(pub,sorted('sources/cloud/text/'+k+'/manuscript.txt'for k in targets&pubset.keys())))
    assert set(result)==targets&pubset.keys()and len(result)==246 and len(targets)==256
    if private:
        def annex(file,j=1):
            return (private/'cloud'/file/'附录'/('%03d.txt'%j)).read_bytes()
        a=annex('017/2622')
        assert sha(a)=='ec9a3be4cbae0ec347c5d8c12df4d346c7ac9697927147f83291daa6f0f1dbbd'
        assert [a.decode().splitlines()[i-1:j:2]for i,j in [(5,23),(27,51)]]==pieces[:2]
        assert [annex('095/2207',i).decode().splitlines()[2::2]for i in (1,2)]==pieces[2:4]
        assert sha(annex('028/S0594'))==ids[4]
        for mode in ['续校','编校']:
            p,=(private/'library').glob('*底稿'+mode+'/主线可开工/2622 *')
            assert (p/'02 正文.txt').read_bytes()==result['2622']and(p/'03 附录.txt').read_bytes()==a
        for k in targets-pubset.keys():
            b={f.read_bytes()for f in (private/'cloud').glob('*/'+k+'/02 整理正文.txt')}
            result[k],=[bs for bs in b if sha(bs)==ready[k]['存本SHA256']]
        files=['全书总表','公开稿件','逐集视频','底稿对照','八部制作清单','八部备份核验']
        logs=[table((private/'records/audio'/(f+'.csv')).read_bytes())for f in files]
        assert list(map(len,logs))==[50,57,2358,1681,348,348]
        assert Counter(r['卷号']for r in logs[4]if r['卷号'].startswith('26'))=={'2621':34,'2695':23}
        assert Counter(r['卷号']for r in logs[3]if '项天鹰'in str(r))=={'1011':4,'1012':1,'1013':7,'1014':2,'1015':4,'1016':2,'1019':2,'2024':23}
        keys='五君子 五人祭文 戴鄂回复 海南边鄙之民 互市牙郎徐大人 刘氏财团 西明 弘光政权 3660484 2851660862 773055'.split()+ids
        assert not any(k in str(r)for log in logs for r in log for k in keys)
    grams=set()
    for v in pieces:
        s=canon(''.join(v));grams.update(s[i:i+16]for i in range(len(s)-15))
    for k,b in result.items():
        assert sha(b)==ready[k]['存本SHA256'] and sha(b).startswith(prod[k]['版本指纹'])
        s=canon(b.decode('utf-8-sig'))
        assert not any(s[i:i+16]in grams for i in range(len(s)-15)),k
    print('2622分录及已制或部分已制选本比对通过。选本数',len(result))
    if '--byline'in sys.argv:
        scan=pub/'sources/cloud/check-rights-100.py'
        assert sha(scan.read_bytes())=='b5f01390a8fa6f4340acae12fcd3cc698e55c7ca49dafc0a8edd11b8b9e9b181'
        expected=[['下水道里的鳄鱼', '247', '638', '5', '1', '5', 'f0e9962d3b0b4f135c34a595cc7cb702d843b93594eb878f973236ffb40e2b67'],
                  ['汉家天子使', '60', '155', '2', '0', '0', '267088ff622f75022a73a99d0c9054eb2836b312953d3238d2009a7c11c05a69'],
                  ['互市牙郎徐大人', '0', '0', '0', '0', '0', 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'],
                  ['filo2001', '0', '0', '0', '0', '0', 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'],
                  ['项天鹰', '159', '511', '25', '1', '4', '6985a44c77e7a5ed4fd902bf27a47f2715a8077def665f6b37a8f3bbc7ce3c8f'],
                  ['潘菲诺夫师1', '0', '0', '0', '0', '0', 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'],
                  ['盗泉子', '34', '100', '0', '0', '0', '36b87e965fe72158a3043e18a550b03db7298f68d5eef81bcf3bad9af749535e'],
                  ['钟利时', '194', '488', '13', '1', '2', '5836a27561d2b72095f12f1353b2d5f39b4529af771e40253c9975100322ba21'],
                  ['bart', '182', '968', '16', '2', '6', '3fd104c9908bce37c3ab92b3aafa56202ee273b092564083979e7e91d3593276']]
        assert list(runpy.run_path(str(scan))['inspect'](bc,[r[0]for r in expected]))==expected
        print('北朝九名检索定位通过。')
if __name__=='__main__':
    args=[Path(s)for s in sys.argv[1:]if s!='--byline']
    if len(args)not in(4,5)or not __debug__:raise SystemExit('python3 -B check-replies-107.py 原书库 北朝库 同源镜像 补遗库 [授权存档] [--byline]')
    check(*args)
