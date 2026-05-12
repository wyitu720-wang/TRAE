---
name: web-scraper
description: "网页内容提取器。输入URL，自动提取标题、正文、图片、链接等信息。支持多种网站格式，可导出为Markdown/JSON/HTML。"
license: MIT
---

# 网页内容提取器

## 功能概述

从任意网页提取结构化内容：
- 📄 提取标题、正文、作者、发布时间
- 🖼️ 提取所有图片链接
- 🔗 提取所有超链接
- 📊 导出为 Markdown / JSON / HTML

## 使用方法

### 命令行

```bash
# 基础用法 - 提取网页内容
python scripts/scraper.py "https://example.com/article"

# 指定输出格式
python scripts/scraper.py "https://example.com/article" --format markdown

# 保存到文件
python scripts/scraper.py "https://example.com/article" --output article.md

# 提取特定元素
python scripts/scraper.py "https://example.com/article" --extract title,content,images

# 批量提取（从文件读取URL列表）
python scripts/scraper.py --file urls.txt --output-dir ./extracted/
```

### Python API

```python
from scripts.scraper import WebScraper

scraper = WebScraper()
result = scraper.extract("https://example.com/article")

print(result.title)        # 文章标题
print(result.content)      # 正文内容
print(result.images)       # 图片列表
print(result.links)        # 链接列表
print(result.to_markdown()) # 转换为Markdown
```

## 配置选项

编辑 `config.json`：

```json
{
  "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
  "timeout": 30,
  "retry_times": 3,
  "proxy": null,
  "extract_options": {
    "remove_ads": true,
    "remove_scripts": true,
    "min_content_length": 100
  }
}
```

## 输出示例

### Markdown 格式

```markdown
# 文章标题

> 作者: 张三 | 发布时间: 2024-01-15

这是正文内容...

## 图片

![图片1](https://example.com/image1.jpg)

## 相关链接

- [链接1](https://example.com/link1)
- [链接2](https://example.com/link2)
```

### JSON 格式

```json
{
  "url": "https://example.com/article",
  "title": "文章标题",
  "author": "张三",
  "publish_date": "2024-01-15",
  "content": "正文内容...",
  "images": ["https://example.com/image1.jpg"],
  "links": [
    {"text": "链接1", "url": "https://example.com/link1"}
  ]
}
```

## 支持的网站类型

- ✅ 新闻网站（CNN、BBC、新浪、网易等）
- ✅ 博客平台（WordPress、Medium、知乎专栏等）
- ✅ 技术文档（GitHub、Stack Overflow等）
- ✅ 电商平台（商品信息提取）

## 依赖

```bash
pip install requests beautifulsoup4 lxml readability-lxml
```
