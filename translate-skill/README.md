# 网页文本翻译技能

一个功能强大的网页文本翻译工具，支持在任何网页上选取文本进行翻译。

## 功能特点

- ✅ **多翻译服务支持**：LibreTranslate（免费）、Google Translate、DeepL
- ✅ **自动语言检测**：自动识别源语言
- ✅ **浏览器扩展**：通过用户脚本在任何网页上使用
- ✅ **API服务器**：提供HTTP API供其他应用调用
- ✅ **命令行工具**：支持命令行直接翻译
- ✅ **离线模式**：网络不可用时提供提示

## 快速开始

### 方法1：浏览器用户脚本（推荐）

1. 安装浏览器扩展：
   - Chrome/Edge：[Tampermonkey](https://www.tampermonkey.net/)
   - Firefox：[Greasemonkey](https://addons.mozilla.org/firefox/addon/greasemonkey/)

2. 创建新脚本，将 `browser-extension/translate-userscript.js` 的内容粘贴进去

3. 保存脚本，访问任意网页即可使用

**使用方法：**
- 选中网页上的文本，点击出现的翻译图标
- 或按 `Alt + T` 快捷键翻译选中文本

### 方法2：命令行工具

```bash
# 翻译文本
python scripts/translate.py "Hello World" --target zh

# 从文件翻译
python scripts/translate.py --file input.txt --target zh

# 列出支持的语言
python scripts/translate.py --list-languages

# 使用特定翻译服务
python scripts/translate.py "Text" --provider google

# JSON格式输出
python scripts/translate.py "Text" --json
```

### 方法3：API服务器

```bash
# 启动翻译API服务器
python scripts/translate_server.py --port 5000
```

API端点：
- `GET /health` - 健康检查
- `GET /languages` - 支持的语言列表
- `GET /translate?text=xxx&target=zh` - 翻译文本
- `POST /translate` - 翻译文本 (JSON body)
- `POST /translate/batch` - 批量翻译

示例：
```bash
curl "http://localhost:5000/translate?text=Hello&target=zh"

curl -X POST http://localhost:5000/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello World", "target": "zh"}'
```

## 配置说明

编辑 `config.json` 文件：

```json
{
  "default_provider": "libretranslate",
  "default_target": "zh",
  "default_source": "auto",
  "offline_mode": false,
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

## 支持的语言

| 代码 | 语言 |
|------|------|
| auto | 自动检测 |
| zh | 中文 |
| en | 英文 |
| ja | 日语 |
| ko | 韩语 |
| fr | 法语 |
| de | 德语 |
| es | 西班牙语 |
| ru | 俄语 |

## 翻译服务对比

| 服务 | 特点 | 需要API Key | 免费额度 |
|------|------|-------------|----------|
| LibreTranslate | 开源免费 | 否 | 无限制 |
| Google Translate | 准确度高 | 是 | 每月50万字符 |
| DeepL | 翻译自然 | 是 | 每月50万字符 |

## 浏览器脚本配置

在用户脚本中修改 `CONFIG` 对象：

```javascript
const CONFIG = {
    provider: 'libretranslate',  // 翻译服务
    targetLanguage: 'zh',        // 目标语言
    shortcutKey: 'T',            // 快捷键 (Alt+T)
    showIcon: true,              // 显示翻译图标
    maxTextLength: 5000          // 最大文本长度
};
```

## 文件结构

```
translate-skill/
├── SKILL.md                    # 技能说明文档
├── README.md                   # 本文件
├── config.json                 # 配置文件
├── scripts/
│   ├── translate.py           # 命令行翻译工具
│   └── translate_server.py    # API服务器
└── browser-extension/
    └── translate-userscript.js # 浏览器用户脚本
```

## 依赖安装

```bash
pip install requests
```

## 使用示例

### Python代码中使用

```python
from scripts.translate import translate_text

# 翻译文本
result = translate_text("Hello World", source="auto", target="zh")
if result['success']:
    print(result['translation'])
else:
    print(f"错误: {result['error']}")
```

### JavaScript中使用

```javascript
// 调用本地API
fetch('http://localhost:5000/translate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        text: 'Hello World',
        source: 'auto',
        target: 'zh'
    })
})
.then(r => r.json())
.then(data => console.log(data.translation));
```

## 注意事项

1. **LibreTranslate** 是免费开源服务，可能会有速率限制
2. 如需更高稳定性，建议配置 **Google Translate** 或 **DeepL** API Key
3. 浏览器脚本需要网络连接才能翻译
4. 某些网站可能有CSP限制，导致脚本无法正常工作

## 许可证

MIT License
