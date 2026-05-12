---
name: image-processor
description: "图片批量处理工具。支持批量压缩、格式转换、调整尺寸、添加水印、重命名等操作。适用于图片整理、网站优化等场景。"
license: MIT
---

# 图片批量处理工具

## 功能概述

批量处理图片：
- 🗜️ **压缩图片** - 减小文件体积
- 🔄 **格式转换** - PNG/JPG/WEBP/GIF 互转
- 📐 **调整尺寸** - 批量缩放、裁剪
- 💧 **添加水印** - 文字/图片水印
- ✂️ **裁剪图片** - 按比例或像素裁剪
- 📝 **批量重命名** - 按规则重命名
- 🎨 **滤镜效果** - 灰度、模糊、锐化等

## 使用方法

### 命令行

```bash
# 压缩图片
python scripts/image_processor.py compress ./images/ --quality 80 -o ./compressed/

# 格式转换
python scripts/image_processor.py convert ./images/ --format webp -o ./webp/

# 调整尺寸
python scripts/image_processor.py resize ./images/ --width 800 --height 600 -o ./resized/

# 添加水印
python scripts/image_processor.py watermark ./images/ --text "Copyright" -o ./watermarked/

# 批量重命名
python scripts/image_processor.py rename ./images/ --prefix "photo_" --start 1

# 应用滤镜
python scripts/image_processor.py filter ./images/ --filter grayscale -o ./gray/
```

### Python API

```python
from scripts.image_processor import ImageProcessor

processor = ImageProcessor()

# 批量压缩
processor.compress('./images/', quality=80, output='./compressed/')

# 批量转换格式
processor.convert('./images/', format='webp', output='./webp/')

# 批量调整尺寸
processor.resize('./images/', width=800, height=600, output='./resized/')

# 添加水印
processor.watermark('./images/', text='Copyright', output='./watermarked/')
```

## 功能详解

### 1. 压缩图片

```bash
# 基础压缩
python scripts/image_processor.py compress ./images/ --quality 80

# 递归处理子目录
python scripts/image_processor.py compress ./images/ --recursive

# 指定最大文件大小
python scripts/image_processor.py compress ./images/ --max-size 100KB
```

### 2. 格式转换

```bash
# PNG转JPG
python scripts/image_processor.py convert ./images/ --format jpg

# 转换为WebP（更小体积）
python scripts/image_processor.py convert ./images/ --format webp --quality 85

# 指定透明背景颜色（PNG转JPG时）
python scripts/image_processor.py convert ./images/ --format jpg --background white
```

### 3. 调整尺寸

```bash
# 指定宽高
python scripts/image_processor.py resize ./images/ --width 800 --height 600

# 只指定宽度（高度自动计算）
python scripts/image_processor.py resize ./images/ --width 800

# 按比例缩放
python scripts/image_processor.py resize ./images/ --scale 50

# 生成缩略图
python scripts/image_processor.py resize ./images/ --thumbnail 200x200
```

### 4. 添加水印

```bash
# 文字水印
python scripts/image_processor.py watermark ./images/ \
  --text "© My Photo" \
  --position bottom-right \
  --font-size 24 \
  --color white \
  --opacity 0.7

# 图片水印
python scripts/image_processor.py watermark ./images/ \
  --image logo.png \
  --position center \
  --opacity 0.5
```

### 5. 批量重命名

```bash
# 添加前缀和序号
python scripts/image_processor.py rename ./images/ --prefix "vacation_" --start 1

# 使用日期时间
python scripts/image_processor.py rename ./images/ --format "{date}_{time}"

# 使用原文件名+后缀
python scripts/image_processor.py rename ./images/ --suffix "_compressed"
```

### 6. 滤镜效果

```bash
# 灰度
python scripts/image_processor.py filter ./images/ --filter grayscale

# 模糊
python scripts/image_processor.py filter ./images/ --filter blur --radius 5

# 锐化
python scripts/image_processor.py filter ./images/ --filter sharpen

# 反色
python scripts/image_processor.py filter ./images/ --filter invert
```

## 支持的格式

| 格式 | 读取 | 写入 |
|------|------|------|
| JPEG/JPG | ✅ | ✅ |
| PNG | ✅ | ✅ |
| WebP | ✅ | ✅ |
| GIF | ✅ | ✅ |
| BMP | ✅ | ✅ |
| TIFF | ✅ | ✅ |

## 依赖

```bash
pip install Pillow
```
