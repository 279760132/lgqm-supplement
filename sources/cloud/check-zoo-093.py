"""核验2599第九节37个正文段和原帖发言边界。"""
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

N = 'd8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa'
W = 'a4f7b3385a6ddd115abd1633f8e205a67c60076f'
title='灭绝濒危动物的引进和保护同人'


def norm(t):
    return re.sub(r'[\W_]+','',unicodedata.normalize('NFKC',t).casefold())


def fetch(repo,ref,path):
    return subprocess.check_output(['git','-C',repo,'show',ref+':'+path]).decode().splitlines()


def check(original,north,private=None):
    w=fetch(original,W,'data/wikitext/'+title+'.txt')
    n=fetch(north,N,'content/beichao/762399.md')
    assert [w[i-1] for i in (309,321,395)]==['==七==','==九==','==十==']
    assert n[2111].startswith('duyiqun0203 于 2018-7-25') and n[2145].startswith('duyiqun0203 于 2018-7-30')
    assert [i for i in range(2125,2146) if n[i-1].strip()]==list(range(2126,2146,2))
    assert all(n[i-1]=='---------' for i in (2126,2132,2138,2144))
    assert n[2127].startswith('朱新城 于') and n[2133].startswith('bart 于') and n[2139].startswith('duyiqun0203 于')
    assert '繁育中心' in n[2129] and '勤奋' in n[2135] and '休息几天' in n[2141]
    assert '1637年的月' in n[1897] and '1637年的月' in w[272]
    raw=n[2149]
    clean,count=re.subn(r'\[([^][]+)\]\([^)]+\)',r'\1',raw)
    assert count==11 and raw[1555:].startswith('而在动物方面')
    assert len(norm(re.sub(r'\[([^][]+)\]\([^)]+\)',r'\1',raw[:1555])))==805
    assert '一天一百只' in w[324] and raw[1613:1618]=='一次一百只'
    assert raw[1639:1645]=='最后一次涨价' and raw[1997:2001]=='因为鉴于'
    assert '初步定为' in n[2317] and '初步' not in w[328]
    assert n[2319][283:286]=='几千元' and w[330][271:274]=='几百元'
    assert all(x in n[2319] for x in ('何鸣','军队','军马','养老院'))
    assert all('警察还是军队' in t and '每月划一笔经费' in t for t in (w[368],n[2387]))
    assert all('军警犬和军马' in t for t in (w[468],n[2601]))
    ids=[2148,2150,2150,*range(2316,2324,2),*range(2354,2404,2),*range(2470,2480,2)]
    base={}; different=[]
    for i,j in zip(range(307,381,2),ids,strict=True):
        text=norm(n[j-1])
        if i==307:
            text=norm(n[j-1].split('编辑',1)[1])
        elif i==309:
            text=norm(clean)[:805]
        elif i==311:
            text=norm(clean)[805:]
        if i==309:
            assert text not in norm(''.join(w[320:394]))
            base[i]=text
        else:
            base[i]=norm(w[(i+16 if i==307 else i+14)-1])
            if base[i]!=text:
                different.append(i)
    assert different==[307,311,315,317] and len(base)==37
    if private:
        data=(Path(private)/'cloud/011/2599/02 整理正文.txt').read_bytes()
        assert hashlib.sha256(data).hexdigest()=='bbb792073cb1891994137dc621ffa5385f31394eea8a3200553aaab198c7a59e'
        a=data.decode().splitlines()
        assert all(norm(a[i-1])==z for i,z in base.items())
        assert a[304]=='九' and a[380]=='十' and '1637年的月' in a[256]
    print('2599 第九节37个正文段，32段两源归一相同、1段北朝补入、4段异文')


if __name__=='__main__':
    if not __debug__ or len(sys.argv)not in (3,4):
        raise SystemExit('python3 check-zoo-093.py 原书库 北朝备份 [私存库]')
    check(*sys.argv[1:])
