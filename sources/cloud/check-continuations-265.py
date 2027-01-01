"""查据：私存根、补遗根，另可传 --draft 265私件目录、--archives 面首存页 商山洛水存页。只读，不联网。"""
import argparse,csv,hashlib,io,json,re,subprocess
from pathlib import Path
if not __debug__:raise SystemExit('请启用断言')
BASE='c30d16e29e36ecaa0dd8def3e14d705c54358eca'
HERE=Path(__file__).resolve().parent
M,R,S='S0005','S0052','S0515'
A='1fbc66282a4e05185b89ea25232a3021bb3bf06ef5e2b7de6136b3bb5382892a'
B='afbba14252012ecf924e90fd9cd979e0d790d07654056d9bacd255fa7fcfff14'
IDS=[('532635998',18,'2025-11-4 17:43:12','后续预告，非章题'),
     ('532636023',21,'2025-11-4 19:39:43','第三章已改句，39字'),
     ('532636104',27,'2025-11-5 11:11:01','后续构思，非已发生情节')]
IMGID='v2-fe62f5a32fb8b13f81d9c252e4efafc6_1440w.jpg'
def sha(b):return hashlib.sha256(b if isinstance(b,bytes)else b.encode()).hexdigest()
def parse(b):return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def read(f):return parse(f.read_bytes())
def one(items):
    x,=items
    return x
def pages(first,second):
    from lxml import html
    def parsepage(f,fp,title):
        b=f.read_bytes();assert sha(b)==fp
        root=html.fromstring(b.decode());assert title==root.get_element_by_id('thread_subject').text_content().strip()
        page={}
        for z in root.xpath('//div[starts-with(@id,"post_")]'):
            pid=z.get('id').split('_')[-1]
            if not pid.isdigit():continue
            nodes=z.xpath(f'.//td[@id="postmessage_{pid}"]')
            if not nodes:continue
            text=one(nodes);author=z.xpath('.//div[@class="authi"]/a')[0].text_content().strip()
            stamp=z.xpath(f'.//em[@id="authorposton{pid}"]')[0].text_content().strip().removeprefix('发表于 ')
            assert pid not in page
            page[pid]=(len(page)+1,author,stamp,text)
        assert len(page)==30
        return page
    m=parsepage(first,A,'【原创】面首（26年4月6日更新至第42章）')
    r=parsepage(second,B,'【原创】商山洛水（3.23续写十七章）')
    seq,owner,stamp,msg=m['532625399']
    assert (seq,owner,stamp)==(12,'lop717211','2025-7-18 19:49:30')
    img=one(msg.xpath('.//img'))
    assert img.get('alt')=='' and not img.get('title')
    assert img.get('src')=='https://web.archive.org/web/20260519043539im_/https://pica.zhimg.com/'+IMGID
    assert r['532635947'][:3]==(15,'zmr1628','2025-11-4 15:37:20')
    assert r['532635992'][:3]==(16,'Explo~sion','2025-11-4 17:25:52')
    assert [p for p,t in r.items()if t[1]=='Explo~sion'and t[0]>17]==['532635998','532635999','532636023','532636098','532636104','532636130']
    result={}
    for pid,no,when,why in IDS:
        n,who,date,z=r[pid]
        assert (n,who,date)==(no,'Explo~sion',when)
        for e in z.xpath('.//div[@class="quote"]|.//blockquote|.//i[@class="pstatus"]'):e.drop_tree()
        text=z.text_content().strip()
        assert '<' not in text and 'http'not in text and '\n'not in text
        result[pid]=(text+'\n').encode()
    return result
def image_info():
    return [['编号','发文号','旧楼','章序','存文图位','原图床','原文件名','图注','存页SHA256'],[M,'532625399','12','2','118','pica.zhimg.com',IMGID,'无替代文字及标题',A]]
def verify(v,p,d=None,archives=None):
    d=d or v/'cloud/265'
    def get(f):return parse(subprocess.check_output(['git','-C',str(p),'show',BASE+':'+f]))
    cats,jobs=({r['编号']:r for r in get(f)}for f in ['sources/cloud/catalog.csv','production/list.csv'])
    inventory={}
    for k,batch,n,kind in [(M,200,6,'D'),(R,206,4,'C'),(S,142,38,'D')]:
        folder=v/f'cloud/{batch}/{k}';data=(folder/'02 整理正文.txt').read_bytes()
        assert cats[k]['分类']==kind and jobs[k]['可开始制作']=='否'
        assert sha(data)==cats[k]['存本SHA256'] and sha(data)[:12]==jobs[k]['版本指纹']
        chapters=[r for r in get(f'sources/cloud/chapters-{batch}.csv')if r['编号']==k]
        parts=sorted((folder/'分章').glob('*.txt'))
        assert len(chapters)==len(parts)==n and b''.join(f.read_bytes()for f in parts)==data
        assert [r['SHA256']for r in chapters]==[sha(f.read_bytes())for f in parts]
        inventory[k]=(folder,chapters,['']+data.decode().splitlines())
    f,chap,body=inventory[R]
    assert '已授权@zmr1628进行续写'in (f/'附录/001.txt').read_text()
    assert '2025-11-4 19:38 编辑'in (f/'附录/004.txt').read_text()
    assert chap[2]['来源'].endswith('#pid532635992')and chap[2]['起行']=='39'
    source=chap[2]['来源'].split('#')[0]
    extra=pages(*archives) if archives else None
    records=[['编号','旧楼','发文号','署名','原发时间','证据范围','非空白字符','净文SHA256','首页SHA256','来源']]
    for pid,no,when,note in IDS:
        b=(d/f'S0052/补记/{pid}.txt').read_bytes();s=b.decode().rstrip('\n')
        if extra:assert b==extra[pid]
        if no==18:assert '预告' in s and '南洋步枪'in s and '仿制'in s
        if no==21:
            assert s.startswith('已改为“')and s.endswith('”')and len(s[4:-1])==39
            assert s[4:-1]==body[40][109:148] and '李自成是最'in s
            assert sum(t.count(s[4:-1])for t in body)==1
        if no==27:assert s.startswith('我打算')and '战术' in s and '关外' in s
        records.append([R,no,pid,'Explo~sion',when,note,len(''.join(s.split())),sha(b),B,source+'#pid'+pid])
    f,chap,body=inventory[M]
    source=chap[0]['来源'];assert source.endswith('#pid532624043')
    table=['']+(f/'附录/001.txt').read_text().splitlines()
    assert len(table)==39 and '2026-4-6 23:35 编辑'in table[1]
    loc=[['编号','章次','作者更新表行','旧帖楼号','发文号','当前证据','来源']]
    mapped={int(r['章序']):r for r in get('sources/cloud/posts-200.csv')if r['编号']==M}
    def ordinal(n):
        digits='零一二三四五六七八九'
        if n<10:return digits[n]
        return (digits[n//10]if n>=20 else'')+'十'+(digits[n%10]if n%10 else'')
    for n in range(1,43):
        if n==1:line='';floor=1
        elif n==33 or n>=40:line='';floor=''
        else:
            line=n if n<33 else n-1
            floor=int(re.fullmatch(r'(\d+)楼更新第'+ordinal(n)+'章',table[line])[1])
        if n<=6:
            assert mapped[n]['旧页楼层']==str(floor)
            role='已存正文';pid=mapped[n]['发文号']
        else:
            pid=''
            role='题头进度，未列楼号'if n>=40 else '更新表跳号，查140至149楼间'if n==33 else '与相邻章同指42楼，须核段界'if n in (12,13)else'更新表所指，未取正文'
        loc.append([M,n,line,floor,pid,role,mapped.get(n,{}).get('来源',source)])
    assert [r[3]for r in loc[1:]if r[1]in [7,12,13,32,34,39]]==[31,42,42,140,149,192]
    entries=[r for r in get('sources/cloud/locations-013.csv')if r['编号']==M and r['类型']=='分章或分帖']
    assert len(entries)==93 and [int(r['位置'].split('cid=')[1]) for r in entries]==list(range(754,843))+[1211,1244,1245,1246]
    assert all(ordinal(n+69) in r['目录题名']for n,r in enumerate(entries[-3:]))
    with (d/'S0005/图位.csv').open(encoding='utf-8-sig',newline='')as stream:assert list(csv.reader(stream))==image_info()
    orig=(f/'原帖/532625399.txt').read_bytes();assert sha(orig)==mapped[2]['存文SHA256']
    raw=['']+orig.decode().splitlines();part=['']+(f/'分章/002.txt').read_text().splitlines()
    assert raw[118]=='〔原帖插图位置〕'and raw[115]==part[56]==body[70]and raw[121]==part[57]==body[71]
    assert (f/'原帖/532625399.html').read_text().splitlines()[59].startswith('<img alt="插图位置">')
    f,chap,body=inventory[S];page=f/'原页.json'
    assert sha(page.read_bytes())=='9b27776b16f6ee05fe7388748ec5dfdd7e03450e946c2dc8aa676579ed18f981'
    obj=json.loads(page.read_text());nodes=obj['节点'];assert str(obj['版本'])=='31953'
    ann=['']+(f/'附录/002.txt').read_text().splitlines()
    assert nodes['340']==['quote',ann[18]] and ann[18].startswith('第二部分')
    floors=[['编号','原章','章题','目录源行','目录所示楼号','旧页题行','原文首行','原文末行','合稿首行','合稿末行','分件SHA256','来源']]
    slots=[['编号','章次','楼号','旧页行','合稿行','首位','标记或异写','处置','行SHA256']]
    seen=[]
    for n in range(16,38):
        r=chap[n];title=r['分件名'];e=n+325
        assert nodes[str(e)]==['quote',ann[n+3]]
        heading,floor=ann[n+3].rsplit('——',1);assert heading==title
        line=one(int(q)for q,t in nodes.items()if t==['h2',title]);start=int(r['起行']);end=int(r['止行'])
        for i in range(start,end+1):
            src=line+1+i-start
            assert nodes[str(src)]==['p',body[i]]
            for m in re.finditer(r'\*+|‘|扬古[力利]',body[i]):
                if m[0]=="‘"and body[i].count("‘")==body[i].count("’"):continue
                marker=m[0];note='原星待核'if marker[0]=='*'else '单开引另列试校'if marker=='‘'else '同音异写，照存'
                slots.append([S,n,floor,src,i,m.start()+1,marker,note,sha(body[i])])
            seen.append(i)
        floors.append([S,n,title,e,floor,line,line+1,src,start,end,r['SHA256'],r['来源']])
    assert [i for i in range(202,785)if body[i]]==seen
    assert sum(len(''.join(body[i].split()))for i in seen)==88504
    assert [(r[4],r[5])for r in slots[1:]if r[6].startswith('*')]==[(217,351),(267,21),(462,82),(462,88)]
    assert [(r[4],r[5])for r in slots[1:]if r[6]=='‘']==[(277,362)]
    assert body[277].count('’')==0 and body[277].count('罔顾')==5 and body[277][361]=='‘'
    trial=body[277][:361]+body[277][362:]
    assert trial[:361]+'‘'+trial[361:]==body[277]
    assert body[699][52:55]=='扬古力'and body[699][190:193]=='扬古利'
    assert body[784].endswith('扣下了扳机。')and floors[-1][4]=='453楼'and floors[-1][7]==1232
    print('第二部分逐段核合',len(seen),'行，277行去单引内存试校',sha(trial))
    return {'river-notes':records,'floor-index':loc,'cavalry-ii':floors,'cavalry-ii-map':slots}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('private',type=Path);ap.add_argument('public',type=Path)
    ap.add_argument('--draft',type=Path)
    ap.add_argument('--archives',type=Path,nargs=2,metavar=('MIANSHOU','SHANGSHAN'))
    args=ap.parse_args()
    for name,t in verify(args.private,args.public,args.draft,args.archives).items():
        with (HERE/(name+'-265.csv')).open(encoding='utf-8-sig',newline='')as f:assert list(csv.reader(f))==[list(map(str,row))for row in t]
        print(name,len(t)-1)
    print('48分件合卷、四表和作者补记通过。'+('旧页两份已核。'if args.archives else'未传原始网页，仅核存证。'))
