"""python3 check-treaty-299.py 私存根 补遗根 北朝库 原书库根 [北朝原始发文压缩包]。只读，试校仅在内存生成。"""
import csv,gzip,hashlib,html,io,json,re,subprocess,sys
from pathlib import Path

K='2460-25'
BASE='5abec403a64afe30eafd9c1bdc6cd44938b75a50'
BC='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
WIKI='a4f7b3385a6ddd115abd1633f8e205a67c60076f'
MAIN='3bfe4e0853e8dee965046cd84d9ca16aa35c41804d5fefffd08ba7acd426d960'
AUTHOR='表情生动泰瑞尔'

def sha(t):
    return hashlib.sha256(t if isinstance(t,bytes)else t.encode()).hexdigest()
def squeeze(t):
    return ''.join(t.split())
def git(folder,rev,file):
    return subprocess.check_output(['git','-C',str(folder),'show',rev+':'+file]).decode('utf-8-sig')
def verify(v,p,n,o,archive=None):
    if not __debug__:raise SystemExit('请启用断言')
    jobs={r['编号']:r for r in csv.DictReader(io.StringIO(git(p,BASE,'production/list.csv')))}
    assert {k for k,r in jobs.items() if '新任的文宣相秦元老'in r['作品']}=={'2460',K,'2460-30'}
    assert jobs[K]['可开始制作']=='待核'and jobs[K]['版本指纹']==MAIN[:12]
    assert all(jobs[K][field]=='未见'for field in ['已生成音频','已制成视频','已上传B站'])
    home=v/'cloud/080'/K
    body=(home/'02 整理正文.txt').read_bytes()
    annex=(home/'附录/003.txt').read_bytes()
    assert sha(body)==MAIN and sha(annex)=='6910832281b1f39a666468e7ff4957e01a4f8fca11e2e8544518b0fe7cfa1753'
    parts=[f.read_bytes()for f in sorted((home/'分章').glob('*.txt'))]
    assert len(parts)==6 and b''.join(parts)==body
    a=['']+annex.decode().splitlines()
    t=body.decode()
    s=['']+t.splitlines()
    x=['']+git(n,BC,'content/beichao/671638.md').splitlines()
    y=['']+git(n,BC,'content/beichao/678632.md').splitlines()
    w=['']+git(o,WIKI,'data/wikitext/新任的文宣相秦元老.txt').splitlines()
    assert '三十 各方的后续'in x[2230] and w[2001]=='==第二十九章   各方的后续=='and s[487]in w[2001]
    assert s[491].endswith('合约内容：') and '这个条件如何'in a[1]
    assert y[12:27]==a[1:]
    rows=[['编号','条次','草稿北朝678632行','080附录三行','后发北朝671638行','旧页行','080选本行','第六件行','对照','草稿行SHA256','后发行SHA256','旧页行SHA256','选本行SHA256']]
    for j,line in enumerate(range(493,506,2)):
        early,late,wi=line-479,line+1743,line+1514
        assert s[line]==x[late].strip()==w[wi].strip()==parts[5].decode().splitlines()[line-487]
        draft=y[early]
        if line==499:
            assert draft[53:56]=='一人或'and draft[72:74]=='价值'and s[line][53:55]=='两人'
            assert draft.replace('一人或两人 。','两人。').replace('白银价值的','白银的')==s[line]
            reason='代表由一人或两人改为两人，另少价值二字'
        elif line==501:
            assert draft[60:63]=='澳方以' and draft.replace('澳方以海运成本','以海运成本')==s[line]
            reason='末句不再重出澳方'
        else:
            assert squeeze(draft)==squeeze(s[line])
            reason='略空白同字'
        rows.append([K,'题头'if not j else j,early,early-11,late,wi,line,line-486,reason,sha(draft),sha(x[late]),sha(w[wi]),sha(s[line])])
    assert '若用米结算'in s[427] and '若用米结算'in x[2126]and '若用米结算'in w[1931]
    assert '筹措银子和米'in s[513]and s[513]==x[2256].strip()==w[2027].strip()
    assert '一分银，九分米'in s[499] and '两方互不侵犯'in s[421] and '冷秦两人'in s[423]
    assert all('拔出了几座后'in text for text in (s[155],x[1822],w[1656]))
    assert '王瑞相'not in ''.join(a)
    pid=[
    (671638,9321960,1822,'拔出了几座后','所拔对象仍未明'),
    (678632,9341912,20,'白银价值的','询问所拟条件'),
    (671638,9354019,2126,'若用米结算','谈折价，区分银与米'),
    (671638,9354111,2242,'白银的白银','会议传阅的合约'),
    (671638,9354111,2256,'筹措银子和米','会后筹措两种实物'),
    (678632,9363073,312,'默认停战','回帖解释停战与商道'),
    (678632,9363084,318,'承认停战事实','回帖解释私下谈判')]
    posts=[['编号','帖号','发文号','备份时间','行','依据','原行SHA256','固定地址']]
    actual={}
    if archive:
        assert sha(archive.read_bytes())=='8014a9db5fc09b3957b2b0f187effd97bb3b636eb69b5d9b69a5be8d2c758d01'
        with gzip.open(archive,'rb')as g:
            for buf in g:
                if b'678632'not in buf and b'671638'not in buf:continue
                rec=json.loads(buf)
                if str(rec['tid'])in ['678632','671638']:
                    for r in rec['posts']:actual[int(rec['tid']),int(r['pid'])]=r
        assert len({actual[tid,id]['uid']for tid,id,*_ in pid})==1
    for tid,id,line,word,note in pid:
        data=x if tid==671638 else y
        index=max(i for i in range(1,line)if data[i].endswith('发表了：'))
        assert data[index].startswith(AUTHOR+' 于 ')and word in data[line]
        date=data[index].split(' 于 ')[1].split(' 发表了')[0]
        if archive:
            r=actual[tid,id]
            assert date==r['post_time']and word in html.unescape(r['content'])
        posts.append([K,tid,id,date,line,note,sha(data[line]),f'https://github.com/lzjluzijie/beichao/blob/{BC}/content/beichao/{tid}.md#L{line}'])
    assert '2016-12-13' in posts[2][3] and '2016-12-17'in posts[4][3]and '2016-12-19'in posts[6][3]
    insert='价值'
    assert s[499][66:71]=='白银的白银'
    offset=sum(map(len,t.splitlines(keepends=True)[:498]))+68
    test=t[:offset]+insert+t[offset:]
    assert test[:offset]+test[offset+2:]==t
    assert test.splitlines()[498]==y[20].replace('一人或两人 。','两人。')
    trial=[['编号','080选本行','插入前位','拟入字','草稿行','草稿首位','性质','原行SHA256','试校行SHA256','试校全稿SHA256','复原全稿SHA256'],
           [K,499,69,insert,20,73,'同条前稿作证，仅作试校',sha(s[499]),sha(test.splitlines()[498]),sha(test),sha(t)]]
    return {'treaty-299.csv':rows,'treaty-posts-299.csv':posts,'treaty-trial-299.csv':trial}

if __name__=='__main__':
    for name,res in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name).open(encoding='utf-8-sig',newline='')as f:
            assert list(csv.reader(f))==[list(map(str,r))for r in res]
    print('2460-25六章、六条合约及题头、六个发文号七处定位、单处试校与还原通过。'if len(sys.argv)==6 else '2460-25正文及附录、两帖七处行证和试校回退通过。未附压缩包，未另验发文号。')
