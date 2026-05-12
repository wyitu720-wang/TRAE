---
name: translate
description: "网页文本选取翻译工具。可以在任何网页上选取文本进行翻译，支持自动语言检测和多种翻译服务。适用于阅读外文网页、翻译文档内容等场景。"
license: MIT
---

# 网页文本选取翻译技能

## 功能概述

这是一个浏览器扩展风格的翻译技能，允许您：
- 在任何网页上选取文本进行翻译
- 自动检测源语言
- 支持多种翻译服务（LibreTranslate、Google、DeepL等）
- 显示翻译结果在浮动面板中

## 使用方法

### 方式1：使用浏览器工具选取翻译

```javascript
// 在浏览器中选取文本后调用
const selectedText = await browser_getSelectedText();
const translation = await translateText(selectedText, { target: 'zh' });
console.log(translation);
```

### 方式2：直接翻译指定文本

```bash
# 使用命令行翻译
python scripts/translate.py "Hello World" --target zh

# 从文件翻译
python scripts/translate.py --file input.txt --target zh --output result.txt
```

### 方式3：启动翻译服务器

```bash
# 启动本地翻译API服务
python scripts/translate_server.py --port 5000
```

## 配置选项

编辑 `config.json` 配置翻译服务：

```json
{
  "default_provider": "libretranslate",
  "default_target": "zh",
  "providers": {
    "libretranslate": {
      "url": "https://libretranslate.de/translate",
      "api_key": null
    },
    "google": {
      "api_key": "your-google-api-key"
    },
    "deepl": {
      "api_key": "your-deepl-api-key"
    }
  }
}
```

## 支持的翻译服务

| 服务 | 特点 | 需要API Key |
|------|------|-------------|
| LibreTranslate | 开源免费 | 否 |
| Google Translate | 准确度高 | 是 |
| DeepL | 翻译自然 | 是 |
| Baidu | 中文优化 | 是 |

## 支持的语言代码

- `zh` - 中文
- `en` - 英文
- `ja` - 日语
- `ko` - 韩语
- `fr` - 法语
- `de` - 德语
- `es` - 西班牙语
- `ru` - 俄语
- `auto` - 自动检测

## 依赖

```bash
pip install requests
```
