#!/usr/bin/env python3
"""
翻译服务API服务器
提供HTTP API接口用于网页文本翻译
"""

import json
import sys
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

# 添加脚本目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translate import translate_text, load_config, LANGUAGE_CODES


class TranslateHandler(BaseHTTPRequestHandler):
    """翻译API请求处理器"""
    
    def log_message(self, format, *args):
        """自定义日志输出"""
        print(f"[{self.log_date_time_string()}] {args[0]}")
    
    def _set_headers(self, status=200, content_type='application/json'):
        """设置HTTP响应头"""
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def _send_json(self, data, status=200):
        """发送JSON响应"""
        self._set_headers(status)
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
    
    def do_OPTIONS(self):
        """处理CORS预检请求"""
        self._set_headers()
    
    def do_GET(self):
        """处理GET请求"""
        parsed = urlparse(self.path)
        path = parsed.path
        params = parse_qs(parsed.query)
        
        # 健康检查
        if path == '/health':
            self._send_json({'status': 'ok', 'service': 'translate-api'})
            return
        
        # 获取支持的语言列表
        if path == '/languages':
            self._send_json({
                'languages': [
                    {'code': code, 'name': name} 
                    for code, name in LANGUAGE_CODES.items()
                ]
            })
            return
        
        # 翻译接口 (GET方式)
        if path == '/translate':
            text = params.get('text', [''])[0]
            source = params.get('source', ['auto'])[0]
            target = params.get('target', ['zh'])[0]
            provider = params.get('provider', [None])[0]
            
            if not text:
                self._send_json({'success': False, 'error': 'Missing text parameter'}, 400)
                return
            
            result = translate_text(text, source, target, provider)
            self._send_json(result)
            return
        
        # 404
        self._send_json({'success': False, 'error': 'Not found'}, 404)
    
    def do_POST(self):
        """处理POST请求"""
        parsed = urlparse(self.path)
        path = parsed.path
        
        # 读取请求体
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length > 0:
            body = self.rfile.read(content_length).decode('utf-8')
            try:
                data = json.loads(body)
            except json.JSONDecodeError:
                self._send_json({'success': False, 'error': 'Invalid JSON'}, 400)
                return
        else:
            data = {}
        
        # 翻译接口 (POST方式)
        if path == '/translate':
            text = data.get('text', '')
            source = data.get('source', 'auto')
            target = data.get('target', 'zh')
            provider = data.get('provider')
            
            if not text:
                self._send_json({'success': False, 'error': 'Missing text field'}, 400)
                return
            
            result = translate_text(text, source, target, provider)
            self._send_json(result)
            return
        
        # 批量翻译
        if path == '/translate/batch':
            texts = data.get('texts', [])
            source = data.get('source', 'auto')
            target = data.get('target', 'zh')
            provider = data.get('provider')
            
            if not texts or not isinstance(texts, list):
                self._send_json({'success': False, 'error': 'Missing or invalid texts field'}, 400)
                return
            
            results = []
            for text in texts:
                result = translate_text(text, source, target, provider)
                results.append(result)
            
            self._send_json({
                'success': True,
                'results': results
            })
            return
        
        # 404
        self._send_json({'success': False, 'error': 'Not found'}, 404)


def run_server(port=5000):
    """启动翻译API服务器"""
    server_address = ('', port)
    httpd = HTTPServer(server_address, TranslateHandler)
    print(f"翻译API服务器启动在 http://localhost:{port}")
    print(f"API端点:")
    print(f"  GET  /health          - 健康检查")
    print(f"  GET  /languages       - 支持的语言列表")
    print(f"  GET  /translate       - 翻译 (参数: text, source, target, provider)")
    print(f"  POST /translate       - 翻译 (JSON body)")
    print(f"  POST /translate/batch - 批量翻译")
    print(f"\n按 Ctrl+C 停止服务器")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='翻译API服务器')
    parser.add_argument('--port', '-p', type=int, default=5000, help='服务器端口 (默认: 5000)')
    parser.add_argument('--host', '-H', default='0.0.0.0', help='服务器主机 (默认: 0.0.0.0)')
    
    args = parser.parse_args()
    
    run_server(args.port)
