# 根据已审阅裁切方案生成 PDF

环境：Python，PyMuPDF (`fitz`)、Pillow。用当前环境可用的 Python，不在技能里写死某个用户的解释器目录。

```text
python scripts/layout_score.py inspect input.pdf inspection.json
python scripts/layout_score.py build plan.json new-output-directory
```

`inspect` 记录源文件指纹、页尺寸、实际显示图像、矢量长横线候选。它**不会**把候选数量宣布为系统数。

`build` 只执行已经确定的裁切和布局，不会认谱、不验证裁切边缘、不会自动缩小宽度超限的系统、不改变指定每页行数、不执行打印。已有输出会被拒绝，应选择新目录。系统超过页面宽高时，会给出数值错误，先根据用户目标调整方案。

## 方案格式

```json
{
  "version": 1,
  "source_pdf": "../original.pdf",
  "title": "Piano score - portrait practice edition",
  "paper": "Letter",
  "margins_mm": [8, 14, 8, 17],
  "systems_per_page": 4,
  "gap_mm": 16,
  "target_staff_mm": 6.3,
  "expected_system_count": 2,
  "systems": [
    {"id": 1, "source_page": 1, "source_system": 1,
     "kind": "pdf", "clip_pt": [26, 68, 562, 290], "staff_height_native": 17},
    {"id": 2, "source_page": 1, "source_system": 2,
     "kind": "pdf", "clip_pt": [26, 305, 562, 413], "staff_height_native": 17}
  ],
  "decorations": [
    {"page": 1, "source_page": 1,
     "clip_pt": [214, 805, 381, 820], "rect_pt": [222.5, 750, 389.5, 765]}
  ]
}
```

坐标只是格式示例，不适用于任意新谱。`source_page` / `source_system` / `page` 为 **1 起算**；`id` 必须按源顺序连续 1..N。`expected_system_count` 必须来自独立源检查，而非为了让脚本通过直接等于当前列表长度。

`paper` 支持 `Letter` 或 `A4`，均为纵向。边距依次为左、上、右、下。每页按输入顺序固定数量分组，最后一页可以不足指定数。标题可包含在第一个系统源裁切中；`decorations` 用于单独放置原版权行等非音乐元素，不能覆盖音乐或页码。

`kind=pdf`：坐标单位是原 PDF pt，`staff_height_native` 也是 pt。矢量源保持矢量；原 PDF 内若本身是位图，原图仍作为原页面内容保留，不会变成矢量。旋转页须先妥善处理并验证，脚本拒绝静默猜测旋转坐标。

`kind=image`：用于已人工检查的原生系统裁切 PNG：

```json
{"id": 1, "source_page": 1, "source_system": 1,
 "kind": "image", "image_path": "crops/system_01.png", "staff_height_native": 54.75}
```

此时 `staff_height_native` 单位是**原生像素**。裁切图须为 L 灰度或 RGB，无透明通道，脚本不进行锐化或重采样，直接以无损 PNG 嵌入。路径相对 `plan.json`。源 PDF 仍用于指纹和源页对应校验；系统 PNG 与源图的裁切/墨迹保留关系由制订方案的代理另行核验，脚本不替代该步骤。

用于清理的不规则裁片可额外提供 `cleanup_mask_path`：与图像同尺寸的二值扫描区域掩膜（白色保留区域、黑色人工补白）。布局器忽略此字段；清理器用它排除补白对纸面估计的干扰，并保持补白不变。

统一字体大小的原谱可以给所有系统相同的 `staff_height_native`（经实测的代表值），从而得到一致缩放；不能把小号提示谱表误当作全系统基准。

## 输出及验证边界

输出 `score.pdf`、`preview_p1.png`、全部 300 DPI 单页 PNG、`contact_sheet.png`、`verification.json`。

v0.2 的 `clean_scan.py plan` 能从已审核的 image 方案产生原图/清理两套方案。布局几何不变，`processing` 元数据会写入验证报告；清理模式的 PDF 元数据明确标记背景已处理，不宣称原像素不变。详见 [scan-cleanup.md](scan-cleanup.md)。

助手检查源图/裁切后才应执行 build；生成后仍要独立检测最终谱高和系统数，视觉检查所有页面，再写简洁交付报告。`verification.json` 的 `nominal_staff_mm` 是输入计划推算的目标值，**不是成品独立实测值**；`placed_system_count` 是放置数量，**不是音乐内容完整性证明**。脚本明确列出尚需检查的事项，防止将布局生成误报为全部验收通过。
