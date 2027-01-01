# 2178《元老院的黑历史》第七十八、八十四题图版校记

[003 稿分题表](folio-103.csv)把两题都保留在母集中。本次查到 *The Regimental Standard* 对应的两篇原典和三幅英文图版，核实图说、脚注指向，另列两处[可逆试校](panels-112.csv)。改编关系依据内容和图注判断。未查明中间译本及改编使用范围，不移植英文缺段，不另列制作号，不发布图版。

## 第七十八题

[旧页 947 至 988 行](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/元老院的黑历史.txt#L947-L988)对应 003 稿 391 至 427 行。英文见 [The Emperor Protects](https://web.archive.org/web/20160529002739/https://regimental-standard.com/2016/05/25/the-emperor-protects/)，2016 年 5 月 25 日，页 348。

- [标注图](https://web.archive.org/web/20160529002739im_/https://regimentalstandard.files.wordpress.com/2016/05/flak-annotated.jpg?w=760)为 760 × 760 像素。题签和胸甲均有 224。左上为下颌系带与头部防护，右上为肩部防护，左下为背部防护较弱的讽刺理由，右下为不护手臂以便活动。依次对应旧 955、957、959、961 行及 003 稿 397、399、401、403 行。四条标注的意义在中文稿中均已保留，旧 953 行所指中文图片文件本身仍未取得。
- 英文第 4 段的研究标为三星，末段第三注为“Study fictional.”。中文 405 行改为一星，427 行有对应单星注，原字止于“该研究并不存”。依原注所言研究虚构，试校为“该研究并不存在”。原文单用“存”也能表义，增一字只供校读。
- 第 7 至 11 段五项保养要求对应 411 至 419 行，包括末条 40 度。第 13 段末四星和第 14 段第四注相应，中文 425 行四星沿用该注号，[075 表](note-keys-075.csv)所列无中文对应注的情况属实。保留标记，不能用 427 行的研究注重复配给，也没有根据用四个汉字填空。

## 第八十四题

[旧页 1061 至 1155 行](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/元老院的黑历史.txt#L1061-L1155)对应 003 稿 459 至 523 行。英文见 [Inspirational Quotes: An Officer’s Guide](https://web.archive.org/web/20160809172943/https://regimental-standard.com/2016/07/07/inspirational-quotes-an-officers-guide/)，2016 年 7 月 7 日，页 504。

- 旧 1068 行、003 稿 465 行题头“舞用短句”疑脱首字。英文题目与第 4 段均指鼓舞士气的言辞。中文 463 行有“提升士气”，471 行有“鼓舞人心”，据此试校“鼓舞用短句”。保留紧接的“军官指南”及 467 行的双星警告格式。
- [第四图](https://web.archive.org/web/20160809172943im_/https://regimentalstandard.files.wordpress.com/2016/07/group-1-copy-31.png?w=760)图中文字谈合力制敌，末尾三星连到英文第 16 段。中文 497、499 行作单星。[第五图](https://web.archive.org/web/20160809172943im_/https://regimentalstandard.files.wordpress.com/2016/07/group-1-copy-41.png?w=760)谈集中火力和重型装备支援，末尾四星连到第 18 段。中文 503、505 行改写为重骑兵情境及双星。这两处星号均有对应注。
- 英文第 19 段列另一种敌情，第 20 段才是叛徒。中文 507 行直接进入叛徒项。第六幅英文图版请求返回 HTTP 403，已停止访问。原典内部的一项差异不能证明缺了独立的第八十五题，原编号和边界不动。

## 复验

[只读脚本](check-panels-112.py)运行方式为 `python3 -B check-panels-112.py 授权存档根目录 --html 护甲页 军官指南页 --images 护甲图 第四图 第五图`。页文件按上链历史快照的完整 HTML 校核，从单篇正文区依次取非空段落、列表项和标题项，去标签并还原字符实体，段内空白合并为单空格，以 LF 连接，不加末尾换行，按 UTF-8 计算 SHA-256。图像按原文件字节复验，图中文字为人工目核。两个可选参数组若省略，仅验中文稿、试校可逆性及表格。

两题按各题起止行保留段间空行，末尾加一个 LF。原件 488、1,021 个非空白字符，试校件 489、1,022 个。均不另计新增正文。
