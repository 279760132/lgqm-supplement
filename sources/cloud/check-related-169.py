"""依次传授权存档根目录、三份原页（目录3、193、443）。省略原页只验本地对照和既存回执。"""
import csv,hashlib,html,re,sys
from pathlib import Path
from urllib.parse import quote,unquote
if not __debug__:
    raise SystemExit('需要启用断言')
DATA=[
 (3,'2014','髡事指录','20221203221622','31453',1409,268387,'63c8360ecdb61084f5802a85ac3bd50adc6094d7c5e277954a1d0ad52d4318e5'),
 (193,'2131','临高绅士向同人','20190814003959','11596',745,98738,'01c9737fc8299b0c7ff65ec2dbbac329130ed1c242fac46f57a6d1deb18b5e4a'),
 (443,'2360','平氏还乡团·追加前传东南亚参谋贸易篇','20190814011304','11643',717,106628,'18b65125e81f3a9e44dfcbf4484dea8b652f0da866d04aa432a6c83dcd8fc344')]
def sha(s):
    return hashlib.sha256(s if isinstance(s,bytes) else s.encode()).hexdigest()
def flat(s):
    return ''.join(s.split())
def verify(v,*pages):
    assert len(pages) in (0,3)
    receipt=[['同人目录序','编号','题名','修订号','快照时间UTC','HTML行数','HTML字节','HTML_SHA256','存页地址']]
    compare=[['目录序','编号','原序或分件','HTML起行','HTML止行','项目位置','核对口径','非空白字符','对照SHA256','核验结果']]
    symbols=[['编号','HTML行','项目行','位','存页及存本码位','整理稿码位']]
    clean={}
    for j,(n,k,title,stamp,rev,num,size,digest) in enumerate(DATA):
        site='https://lgqm.huijiwiki.com' if n==3 else 'http://lgqm.huijiwiki.com:80'
        url='https://web.archive.org/web/'+stamp+'/'+site+'/wiki/'+quote(title)
        receipt.append([n,k,title,rev,stamp,num,size,digest,url])
        if not pages:continue
        raw=pages[j].read_bytes()
        assert len(raw)==size and sha(raw)==digest
        s=raw.decode()
        lines=['']+s.splitlines()
        assert len(lines)==num+1 and re.search(r'wgRevisionId["\s]*:(\d+)',s)[1]==rev
        c=clean[n]=[html.unescape(re.sub('<[^>]*>','',line)).strip() for line in lines]
        if n==3:
            assert '澳洲秘戏' not in unquote(html.unescape(s)) and '澳洲秘戏' not in flat(''.join(c))
            assert [i for i,l in enumerate(c) if '秘戏' in l]==[489,1177,1178]
            assert [i for i in range(971,975) if lines[i].startswith('<h3')]==[971,974]
            assert not c[973] and not re.search('<!--|<img|href=|display:|<script',''.join(lines[971:975]))
        if n==193:
            assert c[460]=='zkdjmax' and '未完结' in c[483] and '部分转正' in c[483]
            for token,loc in [('删节',[451,470,531]),('节选',[452,471,544])]:
                assert all(token in c[i] for i in loc)
            assert [re.search(r'tid=(\d+)',lines[i])[1] for i in range(468,472)]==['107304','108125','109433','111799']
            assert 'tieba.baidu.com/p/2210407470' in lines[477]
        if n==443:
            assert '平成球圣' in c[444] and '已转正' in c[447] and 'tid=33411' in lines[448]
            assert '未完结' in c[449] and '1593451391' not in unquote(s)
            assert set(re.findall('tid=([0-9]+)',s))=={'33411'}
    folder,=v.glob('library/*/原卷与补遗/2014 *')
    index=['']+(folder/'目录.md').read_text(encoding='utf-8-sig').splitlines()
    assert not any(re.match(r'^\|\s*89\s*\|',x) for x in index)
    for orig,seq,row,toc,level,i,j in [(87,86,98,443,'10.9',968,969),(88,87,99,444,'10.10',971,972),(90,88,100,445,'10.11',974,975),(91,89,101,446,'10.12',977,983),(126,124,136,489,'11.18',1177,1178)]:
        path,=(folder/'正文').glob(f'{seq:04} *.txt')
        assert index[row].startswith(f'| {orig} | [') and f'/{seq:04}%20' in index[row]
        text=path.read_text(encoding='utf-8-sig').strip()
        if pages:
            c=clean[3]
            assert c[toc]==level+' '+c[i] and c[i]==path.stem[5:]
            body=''.join(c[i+1:j+1])
            assert flat(body)==flat(text)
            if seq!=89:assert body==text
        unit='仅正文去空白' if seq==89 else '仅正文去首尾空白'
        hashed=flat(text) if seq==89 else text
        compare.append([3,'2014',orig,i,j,f'私存件{seq:04}，目录第{row}行',unit,len(flat(text)),sha(hashed),'两侧已有件' if orig!=126 else '已收原126，非89'])
    a=(v/'cloud/036/2131/00 存本.txt').read_bytes().decode()
    b=(v/'cloud/036/2131/02 整理正文.txt').read_bytes().decode()
    assert sha(a)=='3cdc7fc6e4efc596c9015b0235ce3299bdd5a5c5642c73a69308717525398a1c'
    assert sha(b)=='dd97f6ff04a98fb425e212b9129d71052eb1e86de6b668c9d9d23104097e3bdc'
    assert len(a)==len(b)
    for i,(x,y) in enumerate(zip(a.splitlines(),b.splitlines(),strict=True),1):
        assert len(x)==len(y)
        for j,(p,q) in enumerate(zip(x,y),1):
            if p!=q:
                assert i==33 and p=='"' and q in '“”'
                symbols.append(['2131',512,33,j,'U+0022',f'U+{ord(q):04X}'])
    assert [r[3] for r in symbols[1:]]==[158,176,276,377,392,398,501]
    path=next(x for x in v.glob('library/*/未完或缺文/2360 */02 正文.txt') if sha(x.read_bytes())=='cd5b3865666ab3f80a7e9357edd3a0411920fd7e2ba3cf413fc15c3499981933')
    h=path.read_bytes().decode()
    assert sha(h)=='cd5b3865666ab3f80a7e9357edd3a0411920fd7e2ba3cf413fc15c3499981933'
    for n,k,text,ranges in [(193,'2131',a,[(492,506,1,27),(509,519,29,47),(522,528,49,59),(531,541,61,79),(544,550,81,91)]),
                            (443,'2360',h,[(465,480,1,27),(485,500,29,55),(505,525,57,93),(530,543,95,115)])]:
        if pages:
            c=clean[n]
            assert '\n\n'.join(x for x in c[ranges[0][0]:ranges[-1][1]+1] if x)+'\n'==text
        source='036存本' if n==193 else '2360选本'
        for seq,(lo,hi,i,j) in enumerate(ranges,1):
            local=text.splitlines()[i-1:j]
            assert all(local[::2]) and not any(local[1::2])
            block='\n'.join(local)+'\n'
            if pages:assert [x for x in c[lo:hi+1] if x]==local[::2]
            note='逐行一致'
            if n==193 and seq in (4,5):note+='，仍为'+('删节' if seq==4 else '节选')
            if n==443 and seq==1:note+='，无贴吧1593451391版本凭据'
            compare.append([n,k,seq,lo,hi,f'{source}{i}至{j}行','含题，段间双LF，末尾单LF',len(flat(block)),sha(block),note])
    return {'related':receipt,'related-parts':compare,'related-quotes':symbols}
if __name__=='__main__':
    for name,table in verify(*map(Path,sys.argv[1:])).items():
        with Path(__file__).with_name(name+'-169.csv').open(encoding='utf-8-sig',newline='') as f:
            assert list(csv.reader(f))==[list(map(str,row))for row in table]
        print(name,len(table)-1)
    print('原页、选本和对照通过' if len(sys.argv)==5 else '本地选本与记录通过，未重验原页')
