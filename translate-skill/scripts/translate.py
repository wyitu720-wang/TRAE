#!/usr/bin/env python3
"""
网页文本翻译工具
支持多种翻译服务：LibreTranslate、Google、DeepL、Baidu
"""

import argparse
import json
import sys
import os
import requests
from urllib.parse import quote

# 默认配置
DEFAULT_CONFIG = {
    "default_provider": "libretranslate",
    "default_target": "zh",
    "default_source": "auto",
    "offline_mode": False,
    "providers": {
        "libretranslate": {
            "url": "https://libretranslate.de/translate",
            "api_key": None
        },
        "google": {
            "api_key": None
        },
        "deepl": {
            "api_key": None,
            "url": "https://api-free.deepl.com/v2/translate"
        },
        "baidu": {
            "app_id": None,
            "secret_key": None,
            "url": "https://fanyi-api.baidu.com/api/trans/vip/translate"
        }
    }
}

# 语言代码映射
LANGUAGE_CODES = {
    "auto": "自动检测",
    "zh": "中文",
    "en": "英文",
    "ja": "日语",
    "ko": "韩语",
    "fr": "法语",
    "de": "德语",
    "es": "西班牙语",
    "ru": "俄语",
    "it": "意大利语",
    "pt": "葡萄牙语",
    "ar": "阿拉伯语",
    "th": "泰语",
    "vi": "越南语"
}


def load_config():
    """加载配置文件"""
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.json')
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    return DEFAULT_CONFIG


def translate_libretranslate(text, source, target, config):
    """使用LibreTranslate翻译 - 支持多个镜像站点"""
    # LibreTranslate 公共镜像列表
    mirrors = [
        "https://libretranslate.de/translate",
        "https://translate.argosopentech.com/translate",
        "https://libretranslate.pussthecat.org/translate",
        "https://translate.terraprint.co/translate",
        "https://lt.vern.cc/translate"
    ]
    
    # 优先使用配置中的URL
    config_url = config['providers']['libretranslate'].get('url')
    if config_url:
        mirrors.insert(0, config_url)
    
    api_key = config['providers']['libretranslate'].get('api_key')
    
    payload = {
        'q': text,
        'source': source if source != 'auto' else 'auto',
        'target': target,
        'format': 'text'
    }
    
    if api_key:
        payload['api_key'] = api_key
    
    last_error = None
    for url in mirrors:
        try:
            response = requests.post(url, data=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if 'translatedText' in result:
                return {
                    'success': True,
                    'translation': result['translatedText'],
                    'detected_source': result.get('detectedLanguage', {}).get('language', source),
                    'confidence': result.get('detectedLanguage', {}).get('confidence', 0)
                }
            elif 'error' in result:
                last_error = result['error']
                continue
        except requests.exceptions.RequestException as e:
            last_error = f'Network error with {url}: {str(e)}'
            continue
        except Exception as e:
            last_error = f'Error with {url}: {str(e)}'
            continue
    
    return {'success': False, 'error': last_error or 'All LibreTranslate mirrors failed'}


def translate_google(text, source, target, config):
    """使用Google Translate翻译（需要API Key）"""
    api_key = config['providers']['google'].get('api_key')
    
    if not api_key:
        return {'success': False, 'error': 'Google Translate API key not configured'}
    
    url = 'https://translation.googleapis.com/language/translate/v2'
    
    payload = {
        'q': text,
        'target': target,
        'format': 'text',
        'key': api_key
    }
    
    if source != 'auto':
        payload['source'] = source
    
    try:
        response = requests.post(url, data=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        if 'data' in result and 'translations' in result['data']:
            translation = result['data']['translations'][0]
            return {
                'success': True,
                'translation': translation['translatedText'],
                'detected_source': translation.get('detectedSourceLanguage', source)
            }
        else:
            return {'success': False, 'error': 'Invalid response from Google Translate'}
    except Exception as e:
        return {'success': False, 'error': f'Google Translate error: {str(e)}'}


def translate_deepl(text, source, target, config):
    """使用DeepL翻译（需要API Key）"""
    api_key = config['providers']['deepl'].get('api_key')
    url = config['providers']['deepl'].get('url', 'https://api-free.deepl.com/v2/translate')
    
    if not api_key:
        return {'success': False, 'error': 'DeepL API key not configured'}
    
    # DeepL使用不同的语言代码
    target_mapping = {'zh': 'ZH', 'en': 'EN-US', 'ja': 'JA', 'ko': 'KO', 
                      'fr': 'FR', 'de': 'DE', 'es': 'ES', 'ru': 'RU'}
    source_mapping = {'auto': None, 'zh': 'ZH', 'en': 'EN', 'ja': 'JA', 
                      'ko': 'KO', 'fr': 'FR', 'de': 'DE', 'es': 'ES', 'ru': 'RU'}
    
    target_code = target_mapping.get(target, target.upper())
    source_code = source_mapping.get(source, source.upper()) if source != 'auto' else None
    
    payload = {
        'text': text,
        'target_lang': target_code,
        'auth_key': api_key
    }
    
    if source_code:
        payload['source_lang'] = source_code
    
    try:
        response = requests.post(url, data=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        
        if 'translations' in result:
            translation = result['translations'][0]
            return {
                'success': True,
                'translation': translation['text'],
                'detected_source': translation.get('detected_source_language', source)
            }
        else:
            return {'success': False, 'error': 'Invalid response from DeepL'}
    except Exception as e:
        return {'success': False, 'error': f'DeepL error: {str(e)}'}


def translate_offline(text, source, target):
    """离线翻译模式 - 返回提示信息"""
    return {
        'success': True,
        'translation': f"[离线模式] 原文:\n{text}\n\n提示: 请配置在线翻译服务或检查网络连接",
        'detected_source': source,
        'offline': True
    }


def translate_text(text, source='auto', target='zh', provider=None):
    """
    翻译文本的主函数
    
    Args:
        text: 要翻译的文本
        source: 源语言代码 (默认: auto)
        target: 目标语言代码 (默认: zh)
        provider: 翻译服务提供商 (默认: 从配置读取)
    
    Returns:
        dict: 包含翻译结果的字典
    """
    if not text or not text.strip():
        return {'success': False, 'error': 'Empty text provided'}
    
    config = load_config()
    
    # 检查离线模式
    if config.get('offline_mode', False):
        return translate_offline(text, source, target)
    
    if provider is None:
        provider = config.get('default_provider', 'libretranslate')
    
    # 根据提供商选择翻译函数
    translators = {
        'libretranslate': translate_libretranslate,
        'google': translate_google,
        'deepl': translate_deepl
    }
    
    if provider not in translators:
        return {'success': False, 'error': f'Unknown provider: {provider}'}
    
    return translators[provider](text, source, target, config)


def main():
    parser = argparse.ArgumentParser(description='网页文本翻译工具')
    parser.add_argument('text', nargs='?', help='要翻译的文本')
    parser.add_argument('--file', '-f', help='从文件读取要翻译的文本')
    parser.add_argument('--source', '-s', default='auto', help='源语言代码 (默认: auto)')
    parser.add_argument('--target', '-t', default='zh', help='目标语言代码 (默认: zh)')
    parser.add_argument('--provider', '-p', help='翻译服务提供商')
    parser.add_argument('--output', '-o', help='输出到文件')
    parser.add_argument('--list-languages', '-l', action='store_true', help='列出支持的语言')
    parser.add_argument('--json', '-j', action='store_true', help='以JSON格式输出')
    parser.add_argument('--offline', action='store_true', help='离线模式')
    
    args = parser.parse_args()
    
    # 列出支持的语言
    if args.list_languages:
        print("支持的语言代码:")
        for code, name in LANGUAGE_CODES.items():
            print(f"  {code:6} - {name}")
        return
    
    # 获取要翻译的文本
    if args.file:
        if not os.path.exists(args.file):
            print(f"错误: 文件不存在: {args.file}", file=sys.stderr)
            sys.exit(1)
        with open(args.file, 'r', encoding='utf-8') as f:
            text = f.read()
    elif args.text:
        text = args.text
    else:
        # 从标准输入读取
        text = sys.stdin.read()
    
    if not text.strip():
        print("错误: 没有提供要翻译的文本", file=sys.stderr)
        sys.exit(1)
    
    # 执行翻译
    if args.offline:
        result = translate_offline(text, args.source, args.target)
    else:
        result = translate_text(text, args.source, args.target, args.provider)
    
    # 输出结果
    if args.json:
        output = json.dumps(result, ensure_ascii=False, indent=2)
    else:
        if result['success']:
            output = result['translation']
            if result.get('detected_source') and args.source == 'auto' and not result.get('offline'):
                detected = LANGUAGE_CODES.get(result['detected_source'], result['detected_source'])
                output = f"[检测到: {detected}]\n{output}"
        else:
            output = f"翻译失败: {result['error']}"
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output)
        print(f"结果已保存到: {args.output}")
    else:
        print(output)


if __name__ == '__main__':
    main()
