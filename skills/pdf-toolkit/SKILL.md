---
name: pdf-toolkit
description: "PDF工具箱。支持PDF合并、拆分、提取文字、加水印、添加页码、压缩等操作。适用于文档处理、报告生成等场景。"
license: MIT
---

# PDF 工具箱

## 功能概述

一站式PDF处理工具：
- 📄 **合并PDF** - 多个PDF合并为一个
- ✂️ **拆分PDF** - 按页码拆分PDF
- 📝 **提取文字** - 从PDF提取文本内容
- 💧 **添加水印** - 文字/图片水印
- 🔢 **添加页码** - 自动添加页码
- 🗜️ **压缩PDF** - 减小文件体积
- 🖼️ **PDF转图片** - 每页导出为图片

## 使用方法

### 命令行

```bash
# 合并PDF
python scripts/pdf_toolkit.py merge file1.pdf file2.pdf -o merged.pdf

# 拆分PDF
python scripts/pdf_toolkit.py split input.pdf --pages 1-5,8,10-15 -o output/

# 提取文字
python scripts/pdf_toolkit.py extract input.pdf -o text.txt

# 添加水印
python scripts/pdf_toolkit.py watermark input.pdf --text "机密文件" -o watermarked.pdf

# 添加页码
python scripts/pdf_toolkit.py page-number input.pdf -o numbered.pdf

# 压缩PDF
python scripts/pdf_toolkit.py compress input.pdf -o compressed.pdf

# PDF转图片
python scripts/pdf_toolkit.py to-images input.pdf -o images/ --format png
```

### Python API

```python
from scripts.pdf_toolkit import PDFOperations

pdf = PDFOperations()

# 合并PDF
pdf.merge(['file1.pdf', 'file2.pdf'], 'merged.pdf')

# 拆分PDF
pdf.split('input.pdf', 'output/', pages='1-5,8,10-15')

# 提取文字
text = pdf.extract_text('input.pdf')

# 添加水印
pdf.add_watermark('input.pdf', 'output.pdf', text='机密文件')

# 添加页码
pdf.add_page_numbers('input.pdf', 'output.pdf')
```

## 功能详解

### 1. 合并PDF

```bash
# 合并多个文件
python scripts/pdf_toolkit.py merge a.pdf b.pdf c.pdf -o merged.pdf

# 合并目录下所有PDF
python scripts/pdf_toolkit.py merge ./pdfs/*.pdf -o all.pdf
```

### 2. 拆分PDF

```bash
# 按页码拆分
python scripts/pdf_toolkit.py split input.pdf --pages 1-5,8,10 -o split/

# 每页单独保存
python scripts/pdf_toolkit.py split input.pdf --each-page -o pages/

# 提取特定页面
python scripts/pdf_toolkit.py split input.pdf --pages 3-7 -o extract.pdf
```

### 3. 提取文字

```bash
# 提取全部文字
python scripts/pdf_toolkit.py extract input.pdf -o text.txt

# 提取特定页面
python scripts/pdf_toolkit.py extract input.pdf --pages 1-10 -o text.txt

# 输出JSON格式（含页码信息）
python scripts/pdf_toolkit.py extract input.pdf --format json -o text.json
```

### 4. 添加水印

```bash
# 文字水印
python scripts/pdf_toolkit.py watermark input.pdf --text "机密文件" -o output.pdf

# 自定义样式
python scripts/pdf_toolkit.py watermark input.pdf \
  --text "CONFIDENTIAL" \
  --font-size 60 \
  --color red \
  --opacity 0.3 \
  --angle 45 \
  -o output.pdf

# 图片水印
python scripts/pdf_toolkit.py watermark input.pdf --image logo.png -o output.pdf
```

### 5. 添加页码

```bash
# 基础页码
python scripts/pdf_toolkit.py page-number input.pdf -o output.pdf

# 自定义格式
python scripts/pdf_toolkit.py page-number input.pdf \
  --format "第 {page} 页 / 共 {total} 页" \
  --position bottom-center \
  --font-size 12 \
  -o output.pdf
```

### 6. 压缩PDF

```bash
# 压缩（降低图片质量）
python scripts/pdf_toolkit.py compress input.pdf -o compressed.pdf

# 指定压缩质量
python scripts/pdf_toolkit.py compress input.pdf --quality 70 -o compressed.pdf
```

### 7. PDF转图片

```bash
# 转换为PNG
python scripts/pdf_toolkit.py to-images input.pdf -o images/

# 指定格式和分辨率
python scripts/pdf_toolkit.py to-images input.pdf -o images/ --format jpg --dpi 200
```

## 依赖

```bash
pip install PyPDF2 pdf2image pillow reportlab
```

## 注意事项

- PDF转图片需要安装 poppler-utils
- Ubuntu: `apt install poppler-utils`
- macOS: `brew install poppler`
- Windows: 下载 poppler 并添加到 PATH
