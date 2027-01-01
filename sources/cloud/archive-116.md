# 第116批 · 旧资料集的许可与适用范围

[北朝21734原10至48行](https://github.com/lzjluzijie/beichao/blob/d8efbfb93aa4b130e1cdd1b8a41b89b97275bbaa/content/beichao/21734.md#L10-L48)固定发文415540。haonan3344在第48行链接旧 Google Code 资料集《台湾攻略》，注明署名和非商业条件。沿该链接核到[归档项目说明](https://storage.googleapis.com/google-code-archive/v2/code.google.com/lingaoqiming/project.json)，其中版权声明写明原则上采用 CC BY-NC-SA 3.0，允许非商业使用，保持署名、相同方式共享，另得授权除外。说明还提及整理前与论坛原作者联系，未列授予本项目其他作品的许可。此条件限资料集适用内容，不能推及引用的外部资料、同一论坛、同署其他作品或其他书库。

## 三份原件

[旧 SVN 归档](https://storage.googleapis.com/google-code-archive-source/v2/code.google.com/lingaoqiming/source-archive.zip)共916,936,085字节，中央目录4,025条，排除 .svn 后剩912条，其中743个文件。将去扩展名的文件名与[原十四辑506个题名](../remaining-leads-14.md)归一比对，未见全题相同。仅抽取三个与临高设定直接相关的 DOCX，核对编制署名、文档类型和内容。均作资料来源记录，不分配小说号。

| 名称 | 编制 | 文件性质 | 原 DOCX SHA-256 |
|---|---|---|---|
| 台湾攻略 | haonan3344 | 整体计划提案 | `926294d71f8b3d536004afa7d6367c59937ddfd18fed1af31b52bd952b087894` |
| 人物记 | knower | 人物档案 | `4c5cbb0ceb2b799f064088fe77ff951c85c6451a6819e7abc7ceed41a04ebca9` |
| 大事记 | knower | 纪年资料 | `26b3e9457854329ac3eddf2ac4ff9b71fd08dc3698886bc3b87788a96a4dff89` |

以[115批92项](scope-115.csv)逐部合并242个分件，验证选本 SHA-256。涵盖112批88项、114批增收三项及115批2479-03。对 DOCX 主文档提取段落文本，按 NFKC 和大小写折叠后保留字母、数字含汉字，比较连续15个及以上归一字。仅2700《符老七，工号 9527》自第1,720位与《人物记》第7,006位相同15字，为并列职务，未取得同作许可本。没有新增可公开全文。未核的其他档案内容不下结论。

## 复核

[离线程序](check-archive-116.py)用法为 `python3 -B check-archive-116.py 补遗库 归档目录 [私存库]`。归档目录使用上列项目说明 project.json 和原 source-archive.zip，或用四个原始 HTTP 206 区段代替整包。区段以零为起点、含起不含止，文件名为 `range-起-止`。中央目录及三件各取一段，依次为 915887509–916936085、127450735–128201537、898380965–898487925、900319737–900393527。程序核对尾段、条目、解压大小、CRC 与 SHA-256，无需执行档内任何程序。
