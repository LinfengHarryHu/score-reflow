# Score Reflow — 让乐谱更适合阅读和练习

[English](README.md) · [下载示例成品](examples/arabesque/reflow/arabesque-3bars.pdf)

这个 skill 帮助 AI 助手检查乐谱、选择合适的排版方式、生成竖版打印稿，再检查内容和版面。目标是适度放大、增加留白，让日常练习更舒服。

**v0.2.0 新增：老扫描谱的可选背景清理。** 本地运行，改善灰底和缓慢变化的纸面阴影，同时保留未经清理的灰度版本。清理改变背景像素，不重新打谱、不补画音符。

## 老扫描谱：原稿 / 仅重排 / 清理后重排

![相同 Letter 页面比例的三组对照](examples/liebestraum-scan/comparison-zh.png)

《爱之梦》第三首使用 Kistner [1850] 初版，扫描来自 Juilliard / IMSLP #13549，具体版本标记 Public Domain。6 页变 8 页，前 7 页每页 4 行，末页 2 行；30 个系统保留。按 Letter 整页适配比较，谱高约从 5.13 mm 增至 7.47 mm，增加约 45%。清理版和仅重排版采用相同的版式尺寸。

[清理后 PDF](examples/liebestraum-scan/cleaned.pdf) · [仅重排 PDF](examples/liebestraum-scan/reflow-only.pdf) · [复现和验收](examples/liebestraum-scan/README.md) · [版本与出处](examples/liebestraum-scan/LICENSE-SCORE.md)

较深墨迹及其邻域原样保留，浅色标记另行视觉检查。深色污点可能保留；本版本不做强力去污、弯曲校正或缺损修补。裁片坐标和掩膜经过人工审核，不是“任意扫描稿一键无损处理”。

## 前后对比

![同一 Letter 物理比例下的前后对比](examples/arabesque/comparison.png)

示例是布格缪勒《阿拉伯风格曲》Op.100 No.2，使用 Mutopia 明确标为 Public Domain 的 Bas Wassink 版本。原版按 Letter 整页适配后，谱高约 **5.29 mm**；重排后约 **7.50 mm，增加 41.8%**。原版 A4 原尺寸的谱高为 5.62 mm。

| 项目 | 原版 | 重排后 |
| --- | --- | --- |
| 每行小节数 | 6–7 | 3 |
| 页数 | 1 | 3，Letter 竖版 |
| 每页系统数 | 5 | 4 / 4 / 3 |
| 书面小节总数 | 33 | 33 |

一个钢琴“系统”包含左右手两组五线谱。这里的谱高是单组五线谱第一至第五条线之间的距离。

[原 PDF](examples/arabesque/original.pdf) · [新 PDF](examples/arabesque/reflow/arabesque-3bars.pdf) · [全部页面缩略图](examples/arabesque/contact_sheet.png) · [授权与出处](examples/arabesque/LICENSE-SCORE.md)

## 三种方式

- **只有 PDF**：裁取完整系统后等比放置，保留原矢量字形或位图内容。减少每页行数能改善纵向间距，但不一定能突破整行太宽的限制。
- **旧扫描谱且需要清理**：温和校正纸面亮度，保留原图对照，检查浅色标记后再重排。不宣称全部像素与原稿一致。
- **有可信的原始乐谱文件，并且用户允许重新排版**：保持音乐定义，调整字号、换行和分页，由排版器重新生成谱面。新的字形和跨行连线不再是原 PDF 像素。《阿拉贝斯克》示例使用这条路线，没有 OCR / OMR。

首版不是“任意扫描 PDF 一键改成每行三小节”的工具。图像聚类可以辅助定位，不能独立保证新换行处的连音线、谱号、临时升降号和反复记号正确。

## 安装和使用

将 `skills/score-reflow/` 复制到助手的 skills 目录，文件夹保留名称 `score-reflow`。Codex 默认个人目录为 `~/.codex/skills/score-reflow/`。在助手使用的 Python 环境安装依赖：

```sh
python -m pip install -r requirements.txt
```

附上乐谱，然后提出实际目标，例如：

> 用 $score-reflow 把这份谱改成 Letter 竖版，每页四行，保持原谱内容，给我前后对比。

有原始源码时，可以明确允许源码重排，并指定每行小节数。复现本例需要 LilyPond 2.26.0；命令和检测记录见 [示例说明](examples/arabesque/README.md)。已在 Windows、Python 3.12 上复现，其他平台尚未验证。

旧谱可以这样请求：

> 用 $score-reflow 减轻这份老扫描谱的灰底，再排成 Letter 竖版。另存未经清理的版本，检查附点、符干、连音线和踏板记号，给我三组对比。

清理模块使用已有的 Pillow / NumPy，无须云服务或新增大型依赖。运行方式和参数见 [扫描清理说明](skills/score-reflow/references/scan-cleanup.md)。

## 验收与后续方向

音乐定义逐字一致；同版本排版器生成的基线和重排 MIDI 字节一致；最终 PDF 独立检测为 33 小节、11 行、3 页，300 DPI 实测谱高 7.49–7.54 mm。所有页面已视觉检查，但尚未实体试印。建议 Letter、竖版、每张一页、实际大小 / 100% 打印。

**每行三小节只是这个示例的选择。** 每行四小节、三四小节混排，以及结合乐句和翻页位置自动决定换行，都列入后续优化；首版不宣称已经有通用的自动转换器。

代码和原创文档采用 [MIT](LICENSE)；乐谱及衍生谱面保留具体原版 Public Domain 的依据，见 [第三方说明](THIRD_PARTY_NOTICES.md)。版本 **0.2.0**，开发记录见 [progress.md](progress.md)。
