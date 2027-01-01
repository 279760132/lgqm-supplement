# 2370 落洛的萧《广州女学堂》七楼原发核对

[百度贴吧 5092175280 历史快照](https://web.archive.org/web/20201020033617/https://tieba.baidu.com/p/5092175280)留存于 2020 年 10 月 20 日。作者于 2017 年 4 月 27 日 20:14 至 20:21 连发八楼。逐一核对页面发文编号、楼号、署名、时间及两处内容。下列楼号按页面所记原楼计，不以快照显示次序代替。

- [第 1 楼](https://web.archive.org/web/20201020033617/https://tieba.baidu.com/p/5092175280#post_content_106651787163)首段明记完结，次段另谈外一篇。两段与 027 稿附录一致，不并入故事。
- [第 2 至 8 楼](school-113.csv)共 62 段，3,932 个非空白字符。逐楼提取发文内容，段落以空行分隔，拼合与 027 存本完全一致。027 校读正文只有第 63 行套引“三百六十行”改用内单引。此次按原发界重新分七件，不增写章节题名，不改正文。
- [第 8 楼 106651959596](https://web.archive.org/web/20201020033617/https://tieba.baidu.com/p/5092175280#post_content_106651959596)第 6 段即 027 稿第 97 行。页面展示内容、发文数据字段与[旧页第 155 行](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/广州女学堂.txt#L155)均保留句首三星。不能据争执内容推定原词，仍为完篇待校。
- [第 17 楼 106719844533](https://web.archive.org/web/20201020033617/https://tieba.baidu.com/p/5092175280#post_content_106719844533)是读者申请收进 Wiki，不能据此确认作者许可。项目排重沿用[090 核查](pending-project-090.csv)，S0442 为另一作品。

## 推荐题录

[第 18、19、21、22、23 楼的 21 条推荐](school-links-113.csv)均有项目题名可对照。第 18 楼第二条《教育部广州圈地行动》可据[2374 旧页第 7 至 8 行](https://github.com/lzjluzijie/lgqm/blob/a4f7b3385a6ddd115abd1633f8e205a67c60076f/data/wikitext/广州特别市第一实验小学.txt#L7-L8)对上原子光谱、[北朝 670441](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/670441.md#L4-L14)和《广州特别市第一实验小学》。另作 S0763 的[北朝 715159](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/715159.md#L4-L10)署警视厅一课，日期晚于推荐。其余仅作线索对照，不据此确认同版、增稿或改变开工结论。

[本次查询的 20 个历史地址](snapshots-113.csv)中，互联网档案馆可用性接口仅对 2370 返回快照。其余地址的空结果只适用于所列地址及此次查询。

## 复验

[作者八楼核验](check-school-113.py)运行 `python3 -B check-school-113.py 授权存档根目录 --page 历史快照或作者八楼JSON --result 新分件目录`。仅传授权存档时验证 027 稿和分件指纹。作者原发 HTML 取内容区首尾去空白后的片段，保留 br 标签，核对快照内嵌数据字段。正文分件间的空行归前件，最后一件以单个 LF 结尾。七件依序直接拼合，与 027 稿 SHA-256 同为 `d827078010f48f7eab269bd4efd907f843045a18c918a5b3beb363af5a64c184`。

[推荐题录核验](check-school-links-113.py)运行 `python3 -B check-school-links-113.py 历史快照HTML 补遗库 原书库`，只核对存档中的推荐题名、原列地址和指定提交。原页面中的其他用户资料和评论不随稿存入。
