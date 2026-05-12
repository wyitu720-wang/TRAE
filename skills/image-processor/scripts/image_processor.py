#!/usr/bin/env python3
"""
图片批量处理工具
支持压缩、格式转换、调整尺寸、添加水印、重命名、滤镜等
"""

import argparse
import sys
import os
import glob
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
except ImportError:
    print("请先安装依赖: pip install Pillow")
    sys.exit(1)


class ImageProcessor:
    """图片处理器"""
    
    SUPPORTED_FORMATS = ['.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.tiff']
    
    def __init__(self):
        self.processed_count = 0
        self.error_count = 0
    
    def get_images(self, path, recursive=False):
        """获取图片文件列表"""
        path = Path(path)
        
        if path.is_file():
            if path.suffix.lower() in self.SUPPORTED_FORMATS:
                return [path]
            return []
        
        images = []
        pattern = '**/*' if recursive else '*'
        
        for ext in self.SUPPORTED_FORMATS:
            images.extend(path.glob(f"{pattern}{ext}"))
            images.extend(path.glob(f"{pattern}{ext.upper()}"))
        
        return sorted(images)
    
    def compress(self, input_path, output=None, quality=80, max_size=None, recursive=False):
        """压缩图片"""
        images = self.get_images(input_path, recursive)
        
        if not images:
            print("未找到图片文件")
            return
        
        output = output or input_path
        os.makedirs(output, exist_ok=True)
        
        for img_path in images:
            try:
                img = Image.open(img_path)
                
                # 转换RGBA为RGB（如果保存为JPG）
                if img.mode == 'RGBA' and str(img_path).lower().endswith(('.jpg', '.jpeg')):
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[3])
                    img = background
                
                # 保存压缩后的图片
                output_file = Path(output) / img_path.name
                img.save(output_file, quality=quality, optimize=True)
                
                original_size = img_path.stat().st_size
                compressed_size = output_file.stat().st_size
                ratio = (1 - compressed_size / original_size) * 100
                
                print(f"✅ {img_path.name}: {original_size/1024:.1f}KB → {compressed_size/1024:.1f}KB ({ratio:.1f}%)")
                self.processed_count += 1
                
            except Exception as e:
                print(f"❌ {img_path.name}: {str(e)}")
                self.error_count += 1
        
        self._print_summary()
    
    def convert(self, input_path, output=None, format='webp', quality=85, background='white', recursive=False):
        """格式转换"""
        images = self.get_images(input_path, recursive)
        
        if not images:
            print("未找到图片文件")
            return
        
        output = output or input_path
        os.makedirs(output, exist_ok=True)
        
        for img_path in images:
            try:
                img = Image.open(img_path)
                
                # 处理透明通道
                if img.mode == 'RGBA' and format.lower() in ['jpg', 'jpeg', 'bmp']:
                    bg_color = self._parse_color(background)
                    bg = Image.new('RGB', img.size, bg_color)
                    bg.paste(img, mask=img.split()[3])
                    img = bg
                
                # 新文件名
                new_name = img_path.stem + '.' + format.lower()
                output_file = Path(output) / new_name
                
                save_options = {'quality': quality}
                if format.lower() == 'png':
                    save_options['optimize'] = True
                
                img.save(output_file, **save_options)
                
                print(f"✅ {img_path.name} → {new_name}")
                self.processed_count += 1
                
            except Exception as e:
                print(f"❌ {img_path.name}: {str(e)}")
                self.error_count += 1
        
        self._print_summary()
    
    def resize(self, input_path, output=None, width=None, height=None, scale=None, 
               thumbnail=None, keep_aspect=True, recursive=False):
        """调整尺寸"""
        images = self.get_images(input_path, recursive)
        
        if not images:
            print("未找到图片文件")
            return
        
        output = output or input_path
        os.makedirs(output, exist_ok=True)
        
        for img_path in images:
            try:
                img = Image.open(img_path)
                original_size = img.size
                
                if scale:
                    new_size = (int(original_size[0] * scale / 100), 
                               int(original_size[1] * scale / 100))
                elif thumbnail:
                    tw, th = map(int, thumbnail.split('x'))
                    img.thumbnail((tw, th))
                    new_size = img.size
                elif width or height:
                    if width and height:
                        new_size = (width, height)
                    elif width:
                        ratio = width / original_size[0]
                        new_size = (width, int(original_size[1] * ratio))
                    else:
                        ratio = height / original_size[1]
                        new_size = (int(original_size[0] * ratio), height)
                else:
                    print(f"⚠️ 请指定宽度、高度、缩放比例或缩略图尺寸")
                    continue
                
                if not thumbnail:
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
                
                output_file = Path(output) / img_path.name
                img.save(output_file)
                
                print(f"✅ {img_path.name}: {original_size} → {new_size}")
                self.processed_count += 1
                
            except Exception as e:
                print(f"❌ {img_path.name}: {str(e)}")
                self.error_count += 1
        
        self._print_summary()
    
    def watermark(self, input_path, output=None, text=None, image=None, 
                  position='bottom-right', font_size=24, color='white', opacity=0.7, recursive=False):
        """添加水印"""
        images = self.get_images(input_path, recursive)
        
        if not images:
            print("未找到图片文件")
            return
        
        output = output or input_path
        os.makedirs(output, exist_ok=True)
        
        for img_path in images:
            try:
                img = Image.open(img_path).convert('RGBA')
                
                # 创建水印层
                watermark_layer = Image.new('RGBA', img.size, (0, 0, 0, 0))
                draw = ImageDraw.Draw(watermark_layer)
                
                if text:
                    # 文字水印
                    try:
                        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
                    except:
                        font = ImageFont.load_default()
                    
                    bbox = draw.textbbox((0, 0), text, font=font)
                    text_width = bbox[2] - bbox[0]
                    text_height = bbox[3] - bbox[1]
                    
                    # 计算位置
                    x, y = self._calculate_position(img.size, (text_width, text_height), position)
                    
                    # 绘制文字
                    fill_color = self._parse_color(color) + (int(255 * opacity),)
                    draw.text((x, y), text, font=font, fill=fill_color)
                
                # 合并水印
                result = Image.alpha_composite(img, watermark_layer)
                
                # 转换回原模式
                if img_path.suffix.lower() in ['.jpg', '.jpeg']:
                    result = result.convert('RGB')
                
                output_file = Path(output) / img_path.name
                result.save(output_file)
                
                print(f"✅ {img_path.name}")
                self.processed_count += 1
                
            except Exception as e:
                print(f"❌ {img_path.name}: {str(e)}")
                self.error_count += 1
        
        self._print_summary()
    
    def rename(self, input_path, prefix='', suffix='', start=1, format=None, recursive=False):
        """批量重命名"""
        images = self.get_images(input_path, recursive)
        
        if not images:
            print("未找到图片文件")
            return
        
        for i, img_path in enumerate(images, start):
            if format:
                # 使用格式模板
                now = datetime.now()
                new_name = format.format(
                    num=i,
                    date=now.strftime('%Y%m%d'),
                    time=now.strftime('%H%M%S'),
                    original=img_path.stem
                )
            else:
                new_name = f"{prefix}{i:04d}{suffix}{img_path.suffix}"
            
            new_path = img_path.parent / new_name
            
            # 避免重名
            counter = 1
            while new_path.exists():
                stem = Path(new_name).stem
                new_name = f"{stem}_{counter}{img_path.suffix}"
                new_path = img_path.parent / new_name
                counter += 1
            
            img_path.rename(new_path)
            print(f"✅ {img_path.name} → {new_name}")
            self.processed_count += 1
        
        self._print_summary()
    
    def apply_filter(self, input_path, output=None, filter_name='grayscale', radius=1, recursive=False):
        """应用滤镜"""
        images = self.get_images(input_path, recursive)
        
        if not images:
            print("未找到图片文件")
            return
        
        output = output or input_path
        os.makedirs(output, exist_ok=True)
        
        filters = {
            'grayscale': lambda img: img.convert('L').convert('RGB'),
            'blur': lambda img: img.filter(ImageFilter.GaussianBlur(radius)),
            'sharpen': lambda img: img.filter(ImageFilter.SHARPEN),
            'edge': lambda img: img.filter(ImageFilter.FIND_EDGES),
            'emboss': lambda img: img.filter(ImageFilter.EMBOSS),
            'invert': lambda img: Image.eval(img, lambda x: 255 - x),
            'sepia': self._sepia,
        }
        
        if filter_name not in filters:
            print(f"不支持的滤镜: {filter_name}")
            print(f"支持的滤镜: {', '.join(filters.keys())}")
            return
        
        for img_path in images:
            try:
                img = Image.open(img_path)
                img = filters[filter_name](img)
                
                output_file = Path(output) / img_path.name
                img.save(output_file)
                
                print(f"✅ {img_path.name}")
                self.processed_count += 1
                
            except Exception as e:
                print(f"❌ {img_path.name}: {str(e)}")
                self.error_count += 1
        
        self._print_summary()
    
    def _calculate_position(self, img_size, element_size, position):
        """计算元素位置"""
        iw, ih = img_size
        ew, eh = element_size
        padding = 20
        
        positions = {
            'top-left': (padding, padding),
            'top-center': ((iw - ew) // 2, padding),
            'top-right': (iw - ew - padding, padding),
            'center-left': (padding, (ih - eh) // 2),
            'center': ((iw - ew) // 2, (ih - eh) // 2),
            'center-right': (iw - ew - padding, (ih - eh) // 2),
            'bottom-left': (padding, ih - eh - padding),
            'bottom-center': ((iw - ew) // 2, ih - eh - padding),
            'bottom-right': (iw - ew - padding, ih - eh - padding),
        }
        
        return positions.get(position, positions['bottom-right'])
    
    def _parse_color(self, color_str):
        """解析颜色"""
        colors = {
            'white': (255, 255, 255),
            'black': (0, 0, 0),
            'red': (255, 0, 0),
            'green': (0, 255, 0),
            'blue': (0, 0, 255),
            'gray': (128, 128, 128),
        }
        
        if color_str.lower() in colors:
            return colors[color_str.lower()]
        
        # 尝试解析十六进制颜色
        if color_str.startswith('#'):
            hex_color = color_str[1:]
            return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        
        return (255, 255, 255)
    
    def _sepia(self, img):
        """复古滤镜"""
        img = img.convert('RGB')
        pixels = img.load()
        
        for y in range(img.height):
            for x in range(img.width):
                r, g, b = pixels[x, y]
                tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                pixels[x, y] = (min(tr, 255), min(tg, 255), min(tb, 255))
        
        return img
    
    def _print_summary(self):
        """打印处理摘要"""
        print(f"\n处理完成: {self.processed_count} 个文件")
        if self.error_count:
            print(f"失败: {self.error_count} 个文件")


def main():
    parser = argparse.ArgumentParser(description='图片批量处理工具')
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 压缩命令
    compress_parser = subparsers.add_parser('compress', help='压缩图片')
    compress_parser.add_argument('input', help='输入路径')
    compress_parser.add_argument('--quality', type=int, default=80)
    compress_parser.add_argument('--max-size', help='最大文件大小')
    compress_parser.add_argument('-r', '--recursive', action='store_true')
    compress_parser.add_argument('-o', '--output')
    
    # 转换命令
    convert_parser = subparsers.add_parser('convert', help='格式转换')
    convert_parser.add_argument('input', help='输入路径')
    convert_parser.add_argument('--format', required=True, choices=['jpg', 'png', 'webp', 'gif', 'bmp'])
    convert_parser.add_argument('--quality', type=int, default=85)
    convert_parser.add_argument('--background', default='white')
    convert_parser.add_argument('-r', '--recursive', action='store_true')
    convert_parser.add_argument('-o', '--output')
    
    # 调整尺寸命令
    resize_parser = subparsers.add_parser('resize', help='调整尺寸')
    resize_parser.add_argument('input', help='输入路径')
    resize_parser.add_argument('--width', type=int)
    resize_parser.add_argument('--height', type=int)
    resize_parser.add_argument('--scale', type=int, help='缩放百分比')
    resize_parser.add_argument('--thumbnail', help='缩略图尺寸，如 200x200')
    resize_parser.add_argument('-r', '--recursive', action='store_true')
    resize_parser.add_argument('-o', '--output')
    
    # 水印命令
    watermark_parser = subparsers.add_parser('watermark', help='添加水印')
    watermark_parser.add_argument('input', help='输入路径')
    watermark_parser.add_argument('--text', help='水印文字')
    watermark_parser.add_argument('--image', help='水印图片')
    watermark_parser.add_argument('--position', default='bottom-right')
    watermark_parser.add_argument('--font-size', type=int, default=24)
    watermark_parser.add_argument('--color', default='white')
    watermark_parser.add_argument('--opacity', type=float, default=0.7)
    watermark_parser.add_argument('-r', '--recursive', action='store_true')
    watermark_parser.add_argument('-o', '--output')
    
    # 重命名命令
    rename_parser = subparsers.add_parser('rename', help='批量重命名')
    rename_parser.add_argument('input', help='输入路径')
    rename_parser.add_argument('--prefix', default='')
    rename_parser.add_argument('--suffix', default='')
    rename_parser.add_argument('--start', type=int, default=1)
    rename_parser.add_argument('--format', help='命名格式')
    rename_parser.add_argument('-r', '--recursive', action='store_true')
    
    # 滤镜命令
    filter_parser = subparsers.add_parser('filter', help='应用滤镜')
    filter_parser.add_argument('input', help='输入路径')
    filter_parser.add_argument('--filter', dest='filter_name', required=True,
                               choices=['grayscale', 'blur', 'sharpen', 'edge', 'emboss', 'invert', 'sepia'])
    filter_parser.add_argument('--radius', type=int, default=1)
    filter_parser.add_argument('-r', '--recursive', action='store_true')
    filter_parser.add_argument('-o', '--output')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    processor = ImageProcessor()
    
    if args.command == 'compress':
        processor.compress(args.input, args.output, args.quality, args.max_size, args.recursive)
    elif args.command == 'convert':
        processor.convert(args.input, args.output, args.format, args.quality, args.background, args.recursive)
    elif args.command == 'resize':
        processor.resize(args.input, args.output, args.width, args.height, args.scale, args.thumbnail, True, args.recursive)
    elif args.command == 'watermark':
        processor.watermark(args.input, args.output, args.text, args.image,
                           args.position, args.font_size, args.color, args.opacity, args.recursive)
    elif args.command == 'rename':
        processor.rename(args.input, args.prefix, args.suffix, args.start, args.format, args.recursive)
    elif args.command == 'filter':
        processor.apply_filter(args.input, args.output, args.filter_name, args.radius, args.recursive)


if __name__ == '__main__':
    main()
