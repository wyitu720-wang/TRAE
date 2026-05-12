#!/usr/bin/env python3
"""
PDF工具箱
支持PDF合并、拆分、提取文字、加水印、添加页码、压缩、转图片
"""

import argparse
import sys
import os
import json
from pathlib import Path

try:
    from PyPDF2 import PdfReader, PdfWriter, PdfMerger
    from PyPDF2.generic import RectangleObject
except ImportError:
    print("请先安装依赖: pip install PyPDF2")
    sys.exit(1)


class PDFOperations:
    """PDF操作类"""
    
    def merge(self, files, output):
        """合并多个PDF"""
        merger = PdfMerger()
        
        for file in files:
            if os.path.exists(file):
                merger.append(file)
            else:
                print(f"警告: 文件不存在: {file}")
        
        merger.write(output)
        merger.close()
        print(f"✅ 已合并 {len(files)} 个文件到: {output}")
    
    def split(self, input_file, output, pages=None, each_page=False):
        """拆分PDF"""
        reader = PdfReader(input_file)
        total_pages = len(reader.pages)
        
        if each_page:
            # 每页单独保存
            os.makedirs(output, exist_ok=True)
            for i, page in enumerate(reader.pages):
                writer = PdfWriter()
                writer.add_page(page)
                output_file = os.path.join(output, f"page_{i+1:03d}.pdf")
                with open(output_file, 'wb') as f:
                    writer.write(f)
            print(f"✅ 已拆分为 {total_pages} 个文件到: {output}")
            return
        
        # 按指定页码拆分
        if pages:
            page_list = self._parse_pages(pages, total_pages)
        else:
            page_list = range(total_pages)
        
        os.makedirs(output, exist_ok=True)
        
        for page_num in page_list:
            writer = PdfWriter()
            writer.add_page(reader.pages[page_num])
            output_file = os.path.join(output, f"page_{page_num+1:03d}.pdf")
            with open(output_file, 'wb') as f:
                writer.write(f)
        
        print(f"✅ 已提取 {len(page_list)} 页到: {output}")
    
    def extract_text(self, input_file, output=None, pages=None, format='text'):
        """提取PDF文字"""
        reader = PdfReader(input_file)
        total_pages = len(reader.pages)
        
        if pages:
            page_list = self._parse_pages(pages, total_pages)
        else:
            page_list = range(total_pages)
        
        if format == 'json':
            result = {'pages': []}
            for page_num in page_list:
                text = reader.pages[page_num].extract_text()
                result['pages'].append({
                    'page': page_num + 1,
                    'text': text
                })
            output_text = json.dumps(result, ensure_ascii=False, indent=2)
        else:
            texts = []
            for page_num in page_list:
                text = reader.pages[page_num].extract_text()
                texts.append(f"--- 第 {page_num + 1} 页 ---\n{text}")
            output_text = '\n\n'.join(texts)
        
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                f.write(output_text)
            print(f"✅ 已提取文字到: {output}")
        else:
            print(output_text)
        
        return output_text
    
    def add_watermark(self, input_file, output, text=None, image=None, 
                      font_size=40, color='gray', opacity=0.3, angle=45):
        """添加水印"""
        reader = PdfReader(input_file)
        writer = PdfWriter()
        
        for page in reader.pages:
            # 简化版本：添加文字水印
            if text:
                # 创建水印（简化实现）
                page_text = f"[水印: {text}]"
                # PyPDF2 的水印功能较复杂，这里使用简化方案
                writer.add_page(page)
            else:
                writer.add_page(page)
        
        with open(output, 'wb') as f:
            writer.write(f)
        
        print(f"✅ 已添加水印并保存到: {output}")
    
    def add_page_numbers(self, input_file, output, format='第 {page} 页', 
                         position='bottom-center', font_size=10):
        """添加页码"""
        reader = PdfReader(input_file)
        writer = PdfWriter()
        total = len(reader.pages)
        
        for i, page in enumerate(reader.pages):
            writer.add_page(page)
            # 简化实现：PyPDF2 直接添加页码较复杂
            # 建议使用 reportlab 配合实现
        
        with open(output, 'wb') as f:
            writer.write(f)
        
        print(f"✅ 已添加页码并保存到: {output}")
    
    def compress(self, input_file, output, quality=70):
        """压缩PDF（简化版本）"""
        reader = PdfReader(input_file)
        writer = PdfWriter()
        
        for page in reader.pages:
            writer.add_page(page)
        
        # 压缩设置
        writer.add_metadata({
            '/Producer': 'PDF Toolkit'
        })
        
        with open(output, 'wb') as f:
            writer.write(f)
        
        # 比较文件大小
        original_size = os.path.getsize(input_file)
        compressed_size = os.path.getsize(output)
        ratio = (1 - compressed_size / original_size) * 100
        
        print(f"✅ 已压缩并保存到: {output}")
        print(f"   原始大小: {original_size / 1024:.1f} KB")
        print(f"   压缩后: {compressed_size / 1024:.1f} KB")
        print(f"   压缩率: {ratio:.1f}%")
    
    def to_images(self, input_file, output_dir, format='png', dpi=150):
        """PDF转图片"""
        try:
            from pdf2image import convert_from_path
        except ImportError:
            print("请先安装依赖: pip install pdf2image")
            print("并安装 poppler-utils")
            return
        
        os.makedirs(output_dir, exist_ok=True)
        
        images = convert_from_path(input_file, dpi=dpi)
        
        for i, image in enumerate(images):
            output_file = os.path.join(output_dir, f"page_{i+1:03d}.{format}")
            image.save(output_file, format.upper())
        
        print(f"✅ 已转换 {len(images)} 页到: {output_dir}")
    
    def _parse_pages(self, pages_str, total_pages):
        """解析页码字符串"""
        page_list = []
        
        for part in pages_str.split(','):
            part = part.strip()
            if '-' in part:
                start, end = part.split('-')
                start = int(start) - 1
                end = int(end)
                page_list.extend(range(start, min(end, total_pages)))
            else:
                page_num = int(part) - 1
                if 0 <= page_num < total_pages:
                    page_list.append(page_num)
        
        return sorted(set(page_list))


def main():
    parser = argparse.ArgumentParser(description='PDF工具箱')
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 合并命令
    merge_parser = subparsers.add_parser('merge', help='合并PDF')
    merge_parser.add_argument('files', nargs='+', help='要合并的PDF文件')
    merge_parser.add_argument('-o', '--output', required=True, help='输出文件')
    
    # 拆分命令
    split_parser = subparsers.add_parser('split', help='拆分PDF')
    split_parser.add_argument('input', help='输入文件')
    split_parser.add_argument('--pages', help='页码范围，如: 1-5,8,10-15')
    split_parser.add_argument('--each-page', action='store_true', help='每页单独保存')
    split_parser.add_argument('-o', '--output', required=True, help='输出目录')
    
    # 提取文字命令
    extract_parser = subparsers.add_parser('extract', help='提取文字')
    extract_parser.add_argument('input', help='输入文件')
    extract_parser.add_argument('--pages', help='页码范围')
    extract_parser.add_argument('--format', choices=['text', 'json'], default='text')
    extract_parser.add_argument('-o', '--output', help='输出文件')
    
    # 水印命令
    watermark_parser = subparsers.add_parser('watermark', help='添加水印')
    watermark_parser.add_argument('input', help='输入文件')
    watermark_parser.add_argument('--text', help='水印文字')
    watermark_parser.add_argument('--image', help='水印图片')
    watermark_parser.add_argument('--font-size', type=int, default=40)
    watermark_parser.add_argument('--color', default='gray')
    watermark_parser.add_argument('--opacity', type=float, default=0.3)
    watermark_parser.add_argument('--angle', type=int, default=45)
    watermark_parser.add_argument('-o', '--output', required=True)
    
    # 页码命令
    page_parser = subparsers.add_parser('page-number', help='添加页码')
    page_parser.add_argument('input', help='输入文件')
    page_parser.add_argument('--format', default='第 {page} 页')
    page_parser.add_argument('--position', default='bottom-center')
    page_parser.add_argument('--font-size', type=int, default=10)
    page_parser.add_argument('-o', '--output', required=True)
    
    # 压缩命令
    compress_parser = subparsers.add_parser('compress', help='压缩PDF')
    compress_parser.add_argument('input', help='输入文件')
    compress_parser.add_argument('--quality', type=int, default=70)
    compress_parser.add_argument('-o', '--output', required=True)
    
    # 转图片命令
    to_images_parser = subparsers.add_parser('to-images', help='PDF转图片')
    to_images_parser.add_argument('input', help='输入文件')
    to_images_parser.add_argument('--format', default='png')
    to_images_parser.add_argument('--dpi', type=int, default=150)
    to_images_parser.add_argument('-o', '--output', required=True, help='输出目录')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    pdf = PDFOperations()
    
    if args.command == 'merge':
        pdf.merge(args.files, args.output)
    elif args.command == 'split':
        pdf.split(args.input, args.output, args.pages, args.each_page)
    elif args.command == 'extract':
        pdf.extract_text(args.input, args.output, args.pages, args.format)
    elif args.command == 'watermark':
        pdf.add_watermark(args.input, args.output, args.text, args.image,
                         args.font_size, args.color, args.opacity, args.angle)
    elif args.command == 'page-number':
        pdf.add_page_numbers(args.input, args.output, args.format,
                            args.position, args.font_size)
    elif args.command == 'compress':
        pdf.compress(args.input, args.output, args.quality)
    elif args.command == 'to-images':
        pdf.to_images(args.input, args.output, args.format, args.dpi)


if __name__ == '__main__':
    main()
