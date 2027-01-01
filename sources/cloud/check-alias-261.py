"""《刺马案》离线复核。参数依次为私存、补遗、原书库，可追加修订17681的本地HTML。"""
from pathlib import Path
import csv,io,hashlib,subprocess,sys
if not __debug__:raise SystemExit('请启用断言')
K='2218'
BASE='5f338cd43124b563a6f256e75de86b83779a0a2c'
OLD='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def read(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def one(seq):
    x,=seq
    return x
def git(p,r,f):return subprocess.check_output(['git','-C',str(p),'show',r+':'+f])
def verify(v,p,o,archive=None):
    get=lambda f:read(git(p,BASE,f))
    item=lambda f:one(r for r in get(f)if r['编号']==K)
    c='sources/cloud/'
    cat=item(c+'catalog.csv');job=item('production/list.csv');edition=item(c+'editions-027.csv')
    assert cat['分类']=='B' and cat['署名']=='pbearg' and job['可开始制作']=='待核'
    assert all(job[f]=='未见'for f in ['已生成音频','已制成视频','已上传B站'])
    d=v/'cloud/027'/K
    data=(d/'02 整理正文.txt').read_bytes();raw=(d/'00 存本.txt').read_bytes()
    assert sha(data)==cat['存本SHA256']==edition['整理SHA256']and sha(data)[:12]==job['版本指纹']
    assert sha(raw)==edition['基线SHA256']
    chunks=[f.read_bytes()for f in sorted((d/'分章').glob('*.txt'))]
    manifest=[r for r in get(c+'chapters-027.csv')if r['编号']==K]
    assert len(chunks)==len(manifest)==9 and data==b''.join(chunks)
    assert [sha(x)for x in chunks]==[r['SHA256']for r in manifest]
    old=['']+git(o,OLD,'data/wikitext/刺马案.txt').decode().splitlines()
    assert 'pbearg' in old[10] and '5488916280' in old[11]
    rec=item(c+'wayback-121.csv')
    assert rec['修订号']=='17681' and rec['页面SHA256']=='04f65781b57b9e11a150924fda760c40f7299e6b273dbd958575ffa493db6862'
    if archive:
        from lxml import html
        b=archive.read_bytes()
        assert sha(b)==rec['页面SHA256'] and b'"wgRevisionId":17681' in b
        outer=html.fromstring(b.decode()).get_element_by_id('mw-content-text')
        lines=['']+(outer.xpath('.//*[@class="mw-parser-output"]')or [outer])[0].text_content().splitlines()
    pairs=[(31,77,56,'另一下划线，未试校'),(35,81,58,'化名及码头登记'),(37,83,59,'仇人列举与识字'),(39,85,60,'日期、两个人名再述'),(47,94,66,'拟书职衔'),(49,96,67,'拟书姓名'),(51,101,73,'名末笔画及绰号'),(53,103,74,'码头横幅'),(63,119,84,'错听、写字与收笔'),(65,121,85,'人名与成语边界'),(69,125,87,'旁观者转述'),(71,132,92,'第四节原题'),(155,241,153,'总路线前双星，未试校')]
    a=['']+data.decode().splitlines();s=['']+raw.decode().splitlines()
    assert len(a)==len(s)==200
    mapping=[['编号','节次','分章行','027选本行','原书库行','灰机净行','核对内容','原书库行SHA256','027存本行SHA256','027选本行SHA256','来源','灰机快照']]
    for i,j,r,note in pairs:
        m=one(row for row in manifest if int(row['起行'])<=i<=int(row['止行']))
        x=int(m['顺序']);y=i-int(m['起行'])+1
        assert chunks[x-1].decode().splitlines()[y-1]==a[i]
        t=old[j].strip('=')
        if archive:assert t==lines[r]
        if i==39:
            assert t[47]==t[65]=='曰' and t[112:114]=='，，'
            t=t[:47]+'日'+t[48:65]+'日'+t[66:]
        assert t==s[i]
        assert a[i].replace('“','"').replace('”','"')==s[i].replace('“','"').replace('”','"').replace('，，','，')
        mapping.append([K,x,y,i,j,r,note,sha(old[j]),sha(s[i]),sha(a[i]),cat['来源'].split('#')[0]+f'#L{j}',rec['历史地址']])
    assert a[31][22]=='_' and a[51][57]=='_' and sum(x.count('_')for x in a)==2
    assert a[35][2:4]=='蒋锁' and a[35][7:10]==a[35][34:37]=='蒋文祥'and a[35][41:44]==a[35][74:77]=='张文祥'
    assert a[37][56:58]=='两人'and a[37][59:61]==a[37][64:66]=='一日'and a[37][96:98]=='识字'
    assert a[39][108:110]==a[39][113:115]=='一个' and a[39][63:66]=='21日'
    assert a[47][:8]==a[63][41:49]=='协同参赞赏罚头领'
    assert a[49][7:10]=='姬逆倍'and a[51][:2]=='姬倍' and a[63][37:39]=='姬信'
    assert a[51][21:23]==a[51][52:54]=='名字' and a[51][57:59]=='_竖'
    assert a[53][12:14]=='马千' and a[63][11:15]==a[63][90:94]=='马千嘱率'
    assert a[63][99:104]=='马千 主帅' and a[63][142:146]==a[63][165:169]=='马千二字'
    assert a[63][179:183]=='千字收笔'and a[63][191:193]=='一竖' and a[63][202:206]=='马千主帅'
    assert a[65][111:113]=='马千'and a[65][113:117]=='千里迢迢'and a[65][43:47]=='要去要去'
    assert a[69][55:60]=='马千主大人'and a[71][4:7]=='马千嘱'
    assert a[155][126:128]=='**' and sha(old[241])==rec['旧行SHA256']==rec['快照行SHA256']
    fixes=[(37,61,'日','曰','本段人数和39行分列句式'),(37,66,'日','曰','同段第二项'),(37,79,'宇','字','本段97位识字'),(51,5,'宇','字','本段22、53位名字'),(51,58,'_','一','63行同一笔画明文')]
    checks=[['编号','选本行','选本位','原字符','建议读法','依据','性质','原选本行SHA256','单处试校行SHA256','回退行SHA256']]
    for i,j,before,after,reason in fixes:
        line=a[i];assert line[j-1]==before
        trial=line[:j-1]+after+line[j:];back=trial[:j-1]+before+trial[j:]
        assert back.encode()==line.encode()
        checks.append([K,i,j,before,after,reason,'同篇编辑试校，非同句异本',sha(line),sha(trial),sha(back)])
    return {'alias-map':mapping,'alias-edits':checks}
if __name__=='__main__':
    for n,vals in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(n+'-261.csv').open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in vals]
        print(n,len(vals)-1)
    print('原存、选本及九件回拼通过。'+('灰机17681净行已回验。'if len(sys.argv)==5 else'未传灰机存页，只核固定旧页及本地记录。'))
