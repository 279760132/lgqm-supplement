"""No manuscript output. Read-only verification, with optional metadata rebuild."""
import argparse,csv,pathlib,hashlib,subprocess,gzip,json,html,re,io
Path=pathlib.Path
h=lambda x:hashlib.sha256(x).hexdigest()
def compact(x):return ''.join(x.split())
r='d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa';f='content/beichao/724328.md'
D=Path(__file__).resolve().parent
heads=[1984,2042,2122,2178,2222,2282,2326,2428,2722,3022,3218,3440,3708,3756,3772,3850,4022,4182,4276,4426,4584]
starts=[2049,2101,2181,2231,2269,2323,2363,2429,2675,2965,3157,3357,3617,3665,3677,3751,3907,4059,4105,4255,4365,4603]
def read(z):
    with z.open(encoding='utf-8-sig')as fh:return list(csv.DictReader(fh))
def verify(v,p,b,threads,make=False):
    path=v/'library/临高启明同人底稿续校/续补/N0004 写一个同人 宣传向 平民元老向/04 主线待补.txt'
    old=path.read_bytes();assert h(old)=='b5840da6153cf1a578a5b01bf31b47d45fe19e95a69d0f51787d0118f84d117a'
    old=[b'']+old.splitlines(keepends=True)
    n=[b'']+subprocess.check_output(['git','-C',b,'show',r+':'+f]).splitlines(keepends=True)
    hdr=[i for i,z in enumerate(n)if ' 于 'in z.decode()and' 发表了：'in z.decode()]
    with gzip.open(threads,'rb')as archive:
        doc=next(z for line in archive if b'724328'in line and str((z:=json.loads(line))['tid'])=='724328')
    records=dict(zip(hdr,doc['posts'],strict=True))
    src=[['原章','题录','发文PID','发文日期','北朝起','北朝止','旧主线起','旧主线止','去空白字数','发文HTML原件SHA256','北朝范围SHA256','旧主线范围SHA256','正文三证去空白SHA256','旧主线分章SHA256','发文位置']]
    chk=[['原章','PID','旧主线行','北朝行','起偏移0','止偏移不含','事项','原行SHA256','原位SHA256']]
    for i,hdr0 in enumerate(heads):
        num=32+i-int(i>=14);a=hdr0+4;b1=hdr[hdr.index(hdr0)+1]-4
        x=starts[i];y=starts[i+1]-2;rec=records[hdr0];pid=rec['pid']
        assert n[hdr0].decode().strip()=='表情生动泰瑞尔 于 '+rec['post_time']+' 发表了：'
        raw=rec['content'];encoded=raw.split('<br>')
        if num==47:
            assert '5004565113' in encoded[3]and b'5004565113' in n[4028]
            encoded.pop(3)
        md=list(range(a,b1+1))
        if num==47:md.remove(4028)
        first=compact(html.unescape(re.sub('<[^>]+>','',re.sub(r'<i class="pstatus">.*?</i>','','<br>'.join(encoded)))))
        second=compact(b''.join(n[t]for t in md).decode())
        third=compact(b''.join(old[x:y+1]).decode())
        assert first==second==third
        title=old[x].decode().strip()if hdr0!=3772 else'四十五 带坏续（接前帖）'
        chapter=h(b''.join(old[3665 if num==45 else x:(3749 if num==45 else y)+1]))
        src.append([num,title,pid,rec['post_time'],hdr0,b1,x,y,len(third),h(raw.encode()),h(b''.join(n[hdr0:b1+1])),h(b''.join(old[x:y+1])),h(third.encode()),chapter,f'https://github.com/lzjluzijie/beichao/blob/{r}/{f}#L{hdr0}-L{b1}'])
        for j in range(x,y+1):
            txt=old[j].decode().rstrip('\n')
            markers=[(q.start(),q.end(),'原帖占位，未补')for q in re.finditer('[xX]{2,}',txt)]
            if j==4451:markers.append((0,len(txt),'涉及歌曲引用，整行仅定位'))
            for start,end,why in markers:
                needle=compact(b''.join(old[x:j]).decode()+txt[:start]);off=len(needle);pos=0
                for ll in md:
                    pos+=len(compact(n[ll].decode()))
                    if pos>off:break
                chk.append([num,pid,j,ll,start,end,why,h(old[j]),h(txt[start:end].encode())])
    assert len(src)==22 and len(chk)==27
    assert chk[-1][2:4]==[4451,4674]
    for name,data in [('boundaries-263.csv',src),('positions-263.csv',chk)]:
        stream=io.StringIO();csv.writer(stream,lineterminator='\n').writerows(data);target=D/name;v0=stream.getvalue().encode('utf-8-sig')
        if make:target.write_bytes(v0)
        assert target.read_bytes()==v0
    c=p/'sources/cloud'
    src262=read(c/'return-sources-262.csv')
    span=src262[0]['来源'].split('#')[0]+'#L'+src262[0]['发文头']+'-L'+src262[-1]['正文末行']
    assert span.endswith('724328.md#L1768-L1980')
    for name in ['catalog','ready','review-262','release-additions-262','witnesses-262','text/index']:
        row,=[r for r in read(c/(name+'.csv')) if r['编号']=='N0004-29']
        assert span in row.values(),name
    for name in ['ready/262.md','text/N0004-29/README.md']:
        assert span in (c/name).read_text()
    for name in ['review-262','release-additions-262','witnesses-262']:
        assert (c/(name+'.csv')).read_bytes()==(v/'cloud/262'/(name+'.csv')).read_bytes()
    items={r['编号']:r for r in read(p/'sources/cloud/catalog.csv')}
    assert '5004565113'in items['2508']['复核说明'] and items['2508']['署名']=='hhh无影'
    assert any('5004565113'in ' '.join(row.values()) and row['编号']=='2508' for row in read(p/'sources/cloud/origins-167.csv'))
    print('核验通过，20章21帖，25处连续占位和1行涉歌定位。47原题声明关联2508。')
if __name__=='__main__':
    pa=argparse.ArgumentParser()
    for arg in ('private','public','beichao','threads'):pa.add_argument(arg,type=Path)
    pa.add_argument('--make',action='store_true')
    a=pa.parse_args();verify(a.private,a.public,a.beichao,a.threads,a.make)
