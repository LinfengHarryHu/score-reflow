# 扫描谱温和背景清理

v0.2.0 适用于原稿仍有足够细节，但灰底或缓慢变化的纸面阴影影响阅读的扫描谱。需要 Pillow、NumPy；不用云服务或新增大型依赖。它不是去污修复或 OMR。

## 输入和运行

单张已审核的原生图片（L 灰度或 RGB，无透明通道）：

```sh
python scripts/clean_scan.py image page.png new-cleanup-directory
```

已有 image 类型裁片方案（格式见 `helper-plan.md`），可一次处理全部系统：

```sh
python scripts/clean_scan.py plan reviewed-plan.json new-cleanup-directory
python scripts/layout_score.py build new-cleanup-directory/original-plan.json original-layout
python scripts/layout_score.py build new-cleanup-directory/cleaned-plan.json cleaned-layout
```

只读输入，输出目录必须尚不存在。PDF/矢量类型方案会被拒绝：需要先确认 PDF 的实际可见组成，再提取/合成位图和审核裁片，不让清理脚本隐式栅格化或丢掉覆盖层。

不规则裁片带有人工补白时，在各 system 记录中提供可选的 `cleanup_mask_path`，指向同尺寸的二值 PNG（白色/1 为真实扫描区域，黑色/0 为补白区域），路径相对输入方案。背景估计只采样真实区域；补白像素保持原值。不要把保护墨迹掩膜当作这个区域掩膜。缺少区域掩膜的普通矩形图像按全部像素处理。

图片模式输出原灰度图、清理图、保护掩膜、差异对照及参数报告。方案模式另输出两份可供布局的方案、逐系统检查图及指纹。布局验证报告携带 `processing` 字段，说明是否应用了清理。

## 参数与原理

默认参数为 `--strength 1 --protect 180 --tile 128 --radius 1`。

- `strength`：0–1，0 为不处理。减小它可缓和亮度变化。
- `protect`：0–254，原图灰度不大于此值的像素保持原值。增大可保护更多浅墨迹，也会留下更多灰底。
- `tile`：16–2048 个原生像素，估计纸张亮度的局部区域尺寸。按扫描分辨率、阴影尺度调整；不要把示例的 128 当作所有谱的标准。
- `radius`：0–4 个原生像素，保护区域向邻近像素扩展。默认 1 像素保护部分墨迹边缘。

每个区域的第 85 百分位灰度用于估计纸面；对估计值插值、平滑后做亮度归一化。输出只允许变亮，保护区域逐像素复制原灰度值。图像尺寸和几何坐标不变，不进行锐化、二值化、连通域去噪、纠斜或补画。原图里的深色污点也可能被保留，这是本版本的明确取舍。

## 验收

1. 清理前的裁片先对照原稿。检查细符干、八度线、踏板、指法和灰色文字，尤其是系统交错处。
2. 检查清理报告的输入指纹、尺寸、保护像素变化数（应为 0），查看真实差异图。差异高亮表示发生变化，不自动意味着错误。
3. 原稿中高于保护阈值的浅色笔画可能变亮或消失，必须在原生分辨率检查。**深色掩膜相同只证明这一灰度范围的图形相同，不证明音乐内容全都相同。**
4. 清理版与原图版使用同一裁片几何和布局尺寸，避免比较时混入字号或页面比例差异。
5. 重新打开最终 PDF，检查页数、系统顺序、边距和图像像素；300 DPI 渲染测谱高。看全部页面和高风险区域的独立细节图。
6. 实体打印和 iPad 试读未进行时注明。轻微污点保留可以接受；不要为了白得更彻底而自动增大去噪强度。

若阴影特别重，或浅色标记和背景无法可靠区分，交付原图版并解释清理版的问题。停止使用当前清理结果不影响继续完成放大排版。

## 后续工具参考

[ScanTailor Advanced](https://github.com/ScanTailor-Advanced/scantailor-advanced) 可用于比较背景均衡、纠斜和去弯曲的效果；[unpaper](https://github.com/unpaper/unpaper) 提供扫描页批处理；[OpenCV](https://docs.opencv.org/4.x/d7/d4d/tutorial_py_thresholding.html) 提供可编程图像处理。v0.2 不捆绑、不调用这些软件，也未复制它们的代码。未来接入应单独记录工具版本、授权和乐谱验证结果。

本版已用 Kistner 1850 年《爱之梦》第三首扫描版做整曲验收，见仓库 `examples/liebestraum-scan/`。示例采用已审核的坐标和掩膜，不是通用自动裁切的承诺。
