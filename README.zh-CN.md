# Score Reflow — 让乐谱更适合阅读和练习

[English](README.md) · [下载爱之梦清理版](examples/liebestraum-scan/cleaned.pdf) · [下载阿拉贝斯克重排版](examples/arabesque/reflow/arabesque-3bars.pdf) · [安装和使用](#安装和使用)

这个 skill 帮助 AI 助手检查乐谱、选择合适的排版方式、生成竖版打印稿，再检查内容和版面。目标是适度放大、增加留白，让日常练习更舒服。

**v0.2.0 新增：老扫描谱的可选背景清理。** 本地运行，改善灰底和缓慢变化的纸面阴影，同时保留未经清理的灰度版本。清理改变背景像素，不重新打谱、不补画音符。

## 先看实际效果

| 看谱时遇到的问题 | 具体示例 | 相同 Letter 页面比例下的变化 |
| --- | --- | --- |
| 音符小，每行小节密集 | 阿拉贝斯克：从可信乐谱源码重排 | 谱高 5.29 → 7.50 mm；1 → 3 页 |
| 旧扫描稿灰底明显，音符偏小 | 爱之梦：完整谱行裁片，可选背景清理 | 谱高 5.13 → 7.47 mm；6 → 8 页 |

只想试读，可以直接下载上面的成品 PDF，无须安装。想处理自己的谱子，再安装技能并把文件交给助手。处理脚本在本机运行；助手如何接收和处理附件，仍取决于你所用平台的设置。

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

当前版本不是“任意扫描 PDF 一键改成每行三小节”的工具。图像聚类可以辅助定位，不能独立保证新换行处的连音线、谱号、临时升降号和反复记号正确。

## 安装和使用

已验证环境：**Windows、Python 3.12**。获取仓库，在助手使用的 Python 环境安装依赖：

```sh
git clone https://github.com/LinfengHarryHu/score-reflow.git
cd score-reflow
python -m pip install -r requirements.txt
```

将整个 [`skills/score-reflow/`](skills/score-reflow/) 文件夹复制到助手的 skills 目录，保留名称 `score-reflow`。Codex 默认个人目录为 `~/.codex/skills/score-reflow/`，Windows 通常是 `C:\Users\<你的用户名>\.codex\skills\score-reflow\`。目标文件夹内应直接包含 `SKILL.md`、`scripts/` 和 `references/`。升级已有版本前先备份。

普通 PDF 裁片和扫描清理**不需要 LilyPond**。只有从可信源码重新生成排版时，才需要对应排版器。这是供 AI 助手调用的技能及命令行脚本，不是独立桌面软件或 iPad 应用。

附上乐谱，然后提出实际目标，例如：

> 用 $score-reflow 把这份谱改成 Letter 竖版，每页四行，保持原谱内容，给我前后对比。

有原始源码时，可以明确允许源码重排，并指定每行小节数。复现本例需要 LilyPond 2.26.0；命令和检测记录见 [示例说明](examples/arabesque/README.md)。已在 Windows、Python 3.12 上复现，其他平台尚未验证。

旧谱可以这样请求：

> 用 $score-reflow 减轻这份老扫描谱的灰底，再排成 Letter 竖版。另存未经清理的版本，检查附点、符干、连音线和踏板记号，给我三组对比。

清理模块使用已有的 Pillow / NumPy，无须云服务或新增大型依赖。运行方式和参数见 [扫描清理说明](skills/score-reflow/references/scan-cleanup.md)。

## 复现旧谱示例

在仓库根目录执行，输出目录必须尚不存在：

```sh
python examples/liebestraum-scan/build_example.py output/liebestraum-v02
python examples/liebestraum-scan/verify_example.py output/liebestraum-v02
python -m unittest discover -s tests -v
```

这会从原稿和审核过的掩膜重新生成灰度、清理两套版式。新的验证记录将视觉验收标记为待检查；须查看完整页面和细节图，再确认成品。裁片坐标只适用于这个具体谱本，不能直接套用其他曲子。详细信息见 [爱之梦示例](examples/liebestraum-scan/README.md)。

## 验收结果

| 项目 | 阿拉贝斯克源码重排 | 爱之梦扫描清理与重排 |
| --- | --- | --- |
| 内容计数 | 33 个书面小节、11 个新系统 | 原稿 30 个系统按顺序保留 |
| 成品页数 | 3 页 | 两种模式各 8 页 |
| 300 DPI 渲染实测谱高 | 7.49–7.54 mm | 7.40–7.60 mm，中位数 7.47 mm |
| 保留内容的证据 | 音乐定义一致，基线与重排 MIDI 一致 | 原稿到裁片映射、PDF 嵌入图像一致，8,571,773 个保护像素未变 |
| 视觉检查 | 全部页面及新换行处的标记 | 全部页面和符干、附点、踏板、浅色标记细节 |

MIDI 一致不能证明所有视觉标记都完整；深色像素一致也不能证明浅灰标记全部保留。两条路线都需要视觉验收。参见 [源码重排记录](examples/arabesque/README.md) 和 [扫描处理记录](examples/liebestraum-scan/acceptance.json)。

## 打印和 iPad 阅读

示例采用 **US Letter、竖版、每张一页、实际大小 / 100%**。选择“适合页面”可能再次缩小音符。其他纸型或平板页面比例应单独生成并检查。

PDF 可以在 iPad 的 PDF 阅读器中打开，但本例尚未完成纸张试印及 iPad 实机测试。较小屏幕上的毫米尺寸与纸面不同；音符变大也意味着更多页面和翻页次数。

## 授权与后续方向

**每行三小节只是这个示例的选择。** 每行四小节、三四小节混排，以及结合乐句和翻页位置自动决定换行，都列入后续优化；当前版本不宣称已经有通用的自动转换器。

代码和原创文档采用 [MIT](LICENSE)。两份示例分别记录 [Mutopia / Bas Wassink 版](examples/arabesque/LICENSE-SCORE.md) 和 [Kistner [1850] / Juilliard 扫描版](examples/liebestraum-scan/LICENSE-SCORE.md) 的 Public Domain 依据；乐谱及其衍生谱面不改为 MIT 授权。见 [第三方说明](THIRD_PARTY_NOTICES.md)。版本 **0.2.0**，开发记录见 [progress.md](progress.md)。
