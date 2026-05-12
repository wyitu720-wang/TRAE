#!/usr/bin/env python3
"""
网页内容提取器
从任意网页提取标题、正文、图片、链接等结构化内容
"""

import argparse
import json
import sys
import os
import re
from datetime import datetime
from urllib.parse import urljoin, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
    from readability import Document
except ImportError:
    print("请先安装依赖: pip install requests beautifulsoup4 lxml readability-lxml")
    sys.exit(1)


class WebScraper:
    """网页内容提取器"""
    
    DEFAULT_CONFIG = {
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "timeout": 30,
        "retry_times": 3,
        "proxy": None,
        "extract_options": {
            "remove_ads": True,
            "remove_scripts": True,
            "min_content_length": 100
        }
    }
    
    def __init__(self, config=None):
        self.config = {**self.DEFAULT_CONFIG, **(config or {})}
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.config['user_agent'],
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8'
        })
    
    def fetch(self, url):
        """获取网页内容"""
        for attempt in range(self.config['retry_times']):
            try:
                response = self.session.get(
                    url, 
                    timeout=self.config['timeout'],
                    proxies={'http': self.config['proxy'], 'https': self.config['proxy']} if self.config['proxy'] else None
                )
                response.raise_for_status()
                response.encoding = response.apparent_encoding or 'utf-8'
                return response.text
            except requests.exceptions.RequestException as e:
                if attempt == self.config['retry_times'] - 1:
                    raise Exception(f"获取网页失败: {str(e)}")
        return None
    
    def extract(self, url):
        """提取网页内容"""
        html = self.fetch(url)
        if not html:
            return None
        
        # 使用 readability 提取正文
        doc = Document(html)
        
        # 使用 BeautifulSoup 解析
        soup = BeautifulSoup(html, 'lxml')
        
        result = ExtractedContent(url=url)
        
        # 提取标题
        result.title = self._extract_title(soup, doc)
        
        # 提取正文
        result.content = self._extract_content(soup, doc)
        
        # 提取作者
        result.author = self._extract_author(soup)
        
        # 提取发布时间
        result.publish_date = self._extract_date(soup)
        
        # 提取图片
        result.images = self._extract_images(soup, url)
        
        # 提取链接
        result.links = self._extract_links(soup, url)
        
        # 提取描述
        result.description = self._extract_description(soup)
        
        return result
    
    def _extract_title(self, soup, doc):
        """提取标题"""
        # 优先级: og:title > title > h1
        og_title = soup.find('meta', property='og:title')
        if og_title and og_title.get('content'):
            return og_title['content'].strip()
        
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text().strip()
        
        h1 = soup.find('h1')
        if h1:
            return h1.get_text().strip()
        
        return doc.title()
    
    def _extract_content(self, soup, doc):
        """提取正文"""
        # 使用 readability 提取的正文
        content_html = doc.summary()
        content_soup = BeautifulSoup(content_html, 'lxml')
        
        # 移除脚本和样式
        for tag in content_soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
            tag.decompose()
        
        # 获取纯文本
        text = content_soup.get_text(separator='\n')
        
        # 清理多余空白
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        return '\n\n'.join(lines)
    
    def _extract_author(self, soup):
        """提取作者"""
        # 尝试多种方式
        selectors = [
            ('meta', {'name': 'author'}),
            ('meta', {'property': 'article:author'}),
            ('span', {'class': re.compile(r'author', re.I)}),
            ('a', {'class': re.compile(r'author', re.I)}),
        ]
        
        for tag, attrs in selectors:
            element = soup.find(tag, attrs)
            if element:
                if tag == 'meta':
                    return element.get('content', '').strip()
                return element.get_text().strip()
        
        return None
    
    def _extract_date(self, soup):
        """提取发布时间"""
        selectors = [
            ('meta', {'property': 'article:published_time'}),
            ('meta', {'name': 'publishdate'}),
            ('meta', {'name': 'pubdate'}),
            ('time', {'datetime': True}),
        ]
        
        for tag, attrs in selectors:
            element = soup.find(tag, attrs)
            if element:
                if tag == 'meta':
                    return element.get('content', '').strip()
                if tag == 'time':
                    return element.get('datetime', '').strip()
        
        return None
    
    def _extract_images(self, soup, base_url):
        """提取图片"""
        images = []
        seen = set()
        
        for img in soup.find_all('img'):
            src = img.get('src') or img.get('data-src')
            if src:
                full_url = urljoin(base_url, src)
                if full_url not in seen:
                    seen.add(full_url)
                    alt = img.get('alt', '')
                    images.append({
                        'url': full_url,
                        'alt': alt
                    })
        
        return images
    
    def _extract_links(self, soup, base_url):
        """提取链接"""
        links = []
        seen = set()
        
        for a in soup.find_all('a', href=True):
            href = a['href']
            if href and not href.startswith(('#', 'javascript:', 'mailto:')):
                full_url = urljoin(base_url, href)
                if full_url not in seen:
                    seen.add(full_url)
                    text = a.get_text().strip()
                    links.append({
                        'text': text,
                        'url': full_url
                    })
        
        return links[:50]  # 限制数量
    
    def _extract_description(self, soup):
        """提取描述"""
        desc = soup.find('meta', property='og:description') or soup.find('meta', name='description')
        if desc:
            return desc.get('content', '').strip()
        return None


class ExtractedContent:
    """提取的内容"""
    
    def __init__(self, url):
        self.url = url
        self.title = None
        self.content = None
        self.author = None
        self.publish_date = None
        self.images = []
        self.links = []
        self.description = None
    
    def to_dict(self):
        """转换为字典"""
        return {
            'url': self.url,
            'title': self.title,
            'author': self.author,
            'publish_date': self.publish_date,
            'description': self.description,
            'content': self.content,
            'images': self.images,
            'links': self.links,
            'extracted_at': datetime.now().isoformat()
        }
    
    def to_json(self, indent=2):
        """转换为JSON"""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)
    
    def to_markdown(self):
        """转换为Markdown"""
        lines = []
        
        # 标题
        if self.title:
            lines.append(f"# {self.title}\n")
        
        # 元信息
        meta = []
        if self.author:
            meta.append(f"作者: {self.author}")
        if self.publish_date:
            meta.append(f"发布时间: {self.publish_date}")
        if meta:
            lines.append(f"> {' | '.join(meta)}\n")
        
        # 描述
        if self.description:
            lines.append(f"\n**摘要**: {self.description}\n")
        
        # 正文
        if self.content:
            lines.append(f"\n## 正文\n\n{self.content}\n")
        
        # 图片
        if self.images:
            lines.append(f"\n## 图片 ({len(self.images)}张)\n")
            for i, img in enumerate(self.images[:10], 1):
                alt = img.get('alt', f'图片{i}')
                lines.append(f"\n![{alt}]({img['url']})")
        
        # 链接
        if self.links:
            lines.append(f"\n## 相关链接 ({len(self.links)}个)\n")
            for link in self.links[:20]:
                lines.append(f"- [{link['text'] or '链接'}]({link['url']})")
        
        return '\n'.join(lines)
    
    def to_html(self):
        """转换为HTML"""
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{self.title or '提取的内容'}</title>
    <style>
        body {{ font-family: -apple-system, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
        h1 {{ border-bottom: 2px solid #333; padding-bottom: 10px; }}
        .meta {{ color: #666; font-size: 14px; margin-bottom: 20px; }}
        .content {{ line-height: 1.8; }}
        img {{ max-width: 100%; height: auto; }}
        a {{ color: #0366d6; }}
    </style>
</head>
<body>
    <h1>{self.title or '无标题'}</h1>
    <div class="meta">
        {f'作者: {self.author}' if self.author else ''}
        {f' | 发布时间: {self.publish_date}' if self.publish_date else ''}
    </div>
    <div class="content">
        {self.content.replace(chr(10), '<br>') if self.content else ''}
    </div>
</body>
</html>"""
        return html


def main():
    parser = argparse.ArgumentParser(description='网页内容提取器')
    parser.add_argument('url', nargs='?', help='要提取的网页URL')
    parser.add_argument('--file', '-f', help='从文件读取URL列表')
    parser.add_argument('--format', '-F', choices=['json', 'markdown', 'html'], default='markdown', help='输出格式')
    parser.add_argument('--output', '-o', help='输出文件路径')
    parser.add_argument('--output-dir', '-d', help='批量输出目录')
    parser.add_argument('--extract', '-e', default='all', help='提取元素: title,content,images,links')
    
    args = parser.parse_args()
    
    scraper = WebScraper()
    
    # 批量处理
    if args.file:
        if not os.path.exists(args.file):
            print(f"错误: 文件不存在: {args.file}", file=sys.stderr)
            sys.exit(1)
        
        output_dir = args.output_dir or './extracted'
        os.makedirs(output_dir, exist_ok=True)
        
        with open(args.file, 'r') as f:
            urls = [line.strip() for line in f if line.strip()]
        
        for url in urls:
            try:
                print(f"正在提取: {url}")
                result = scraper.extract(url)
                if result:
                    filename = urlparse(url).netloc.replace('.', '_') + '.md'
                    output_path = os.path.join(output_dir, filename)
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(result.to_markdown())
                    print(f"  -> 已保存: {output_path}")
            except Exception as e:
                print(f"  -> 错误: {str(e)}")
        
        return
    
    # 单个URL处理
    if not args.url:
        print("错误: 请提供URL或使用 --file 参数", file=sys.stderr)
        sys.exit(1)
    
    try:
        result = scraper.extract(args.url)
        
        if args.format == 'json':
            output = result.to_json()
        elif args.format == 'html':
            output = result.to_html()
        else:
            output = result.to_markdown()
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(output)
            print(f"已保存到: {args.output}")
        else:
            print(output)
            
    except Exception as e:
        print(f"提取失败: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
