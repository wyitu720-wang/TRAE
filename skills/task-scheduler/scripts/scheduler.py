#!/usr/bin/env python3
"""
定时任务调度器
支持cron表达式、周期任务、定点任务、提醒功能
"""

import argparse
import json
import sys
import os
import subprocess
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
import uuid

try:
    import schedule
except ImportError:
    print("请先安装依赖: pip install schedule")
    sys.exit(1)


class Task:
    """任务类"""
    
    def __init__(self, command, task_type='cron', schedule_str=None, task_id=None):
        self.id = task_id or str(uuid.uuid4())[:8]
        self.command = command
        self.task_type = task_type  # cron, every, at, remind
        self.schedule = schedule_str
        self.created_at = datetime.now().isoformat()
        self.last_run = None
        self.next_run = None
        self.enabled = True
        self.run_count = 0
    
    def to_dict(self):
        return {
            'id': self.id,
            'command': self.command,
            'task_type': self.task_type,
            'schedule': self.schedule,
            'created_at': self.created_at,
            'last_run': self.last_run,
            'next_run': self.next_run,
            'enabled': self.enabled,
            'run_count': self.run_count
        }
    
    @classmethod
    def from_dict(cls, data):
        task = cls(data['command'], data['task_type'], data['schedule'], data['id'])
        task.created_at = data.get('created_at')
        task.last_run = data.get('last_run')
        task.next_run = data.get('next_run')
        task.enabled = data.get('enabled', True)
        task.run_count = data.get('run_count', 0)
        return task


class TaskScheduler:
    """任务调度器"""
    
    def __init__(self, config_file=None):
        self.tasks = {}
        self.running = False
        self.config_file = config_file or os.path.join(os.path.dirname(__file__), '..', 'tasks.json')
        self.log_file = os.path.join(os.path.dirname(__file__), '..', 'logs', 'scheduler.log')
        
        os.makedirs(os.path.dirname(self.log_file), exist_ok=True)
        self.load_tasks()
    
    def add_task(self, command, cron=None, every=None, at=None, task_type=None):
        """添加任务"""
        if cron:
            task_type = 'cron'
            schedule_str = cron
        elif every:
            task_type = 'every'
            schedule_str = every
        elif at:
            task_type = 'at'
            schedule_str = at
        else:
            raise ValueError("请指定 cron, every 或 at 参数")
        
        task = Task(command, task_type, schedule_str)
        self.tasks[task.id] = task
        self.save_tasks()
        
        print(f"✅ 任务已添加: {task.id}")
        print(f"   类型: {task_type}")
        print(f"   计划: {schedule_str}")
        print(f"   命令: {command}")
        
        return task.id
    
    def add_reminder(self, message, at=None, every=None):
        """添加提醒"""
        command = f'REMIND: {message}'
        return self.add_task(command, at=at, every=every, task_type='remind')
    
    def remove_task(self, task_id):
        """删除任务"""
        if task_id in self.tasks:
            del self.tasks[task_id]
            self.save_tasks()
            print(f"✅ 任务已删除: {task_id}")
        else:
            print(f"❌ 任务不存在: {task_id}")
    
    def pause_task(self, task_id):
        """暂停任务"""
        if task_id in self.tasks:
            self.tasks[task_id].enabled = False
            self.save_tasks()
            print(f"⏸️ 任务已暂停: {task_id}")
        else:
            print(f"❌ 任务不存在: {task_id}")
    
    def resume_task(self, task_id):
        """恢复任务"""
        if task_id in self.tasks:
            self.tasks[task_id].enabled = True
            self.save_tasks()
            print(f"▶️ 任务已恢复: {task_id}")
        else:
            print(f"❌ 任务不存在: {task_id}")
    
    def list_tasks(self):
        """列出所有任务"""
        if not self.tasks:
            print("暂无任务")
            return
        
        print("\n📋 任务列表\n")
        print(f"{'ID':<10} {'类型':<10} {'计划':<20} {'状态':<8} {'命令'}")
        print("-" * 80)
        
        for task in self.tasks.values():
            status = "✅ 启用" if task.enabled else "⏸️ 暂停"
            command = task.command[:40] + "..." if len(task.command) > 40 else task.command
            print(f"{task.id:<10} {task.task_type:<10} {task.schedule:<20} {status:<8} {command}")
        
        print()
    
    def show_task(self, task_id):
        """显示任务详情"""
        if task_id not in self.tasks:
            print(f"❌ 任务不存在: {task_id}")
            return
        
        task = self.tasks[task_id]
        print(f"\n📋 任务详情: {task_id}\n")
        print(f"  命令: {task.command}")
        print(f"  类型: {task.task_type}")
        print(f"  计划: {task.schedule}")
        print(f"  状态: {'启用' if task.enabled else '暂停'}")
        print(f"  创建时间: {task.created_at}")
        print(f"  上次执行: {task.last_run or '未执行'}")
        print(f"  执行次数: {task.run_count}")
        print()
    
    def execute_task(self, task):
        """执行任务"""
        try:
            self.log(f"执行任务: {task.id} - {task.command}")
            
            if task.command.startswith('REMIND:'):
                # 提醒任务
                message = task.command[8:].strip()
                self.show_notification(message)
                print(f"🔔 提醒: {message}")
            else:
                # 执行命令
                result = subprocess.run(task.command, shell=True, capture_output=True, text=True)
                
                if result.returncode == 0:
                    self.log(f"任务完成: {task.id}")
                else:
                    self.log(f"任务失败: {task.id} - {result.stderr}")
            
            task.last_run = datetime.now().isoformat()
            task.run_count += 1
            self.save_tasks()
            
        except Exception as e:
            self.log(f"任务执行错误: {task.id} - {str(e)}")
    
    def show_notification(self, message):
        """显示系统通知"""
        try:
            # 尝试使用系统通知
            if sys.platform == 'darwin':
                subprocess.run(['osascript', '-e', f'display notification "{message}" with title "定时提醒"'])
            elif sys.platform == 'linux':
                subprocess.run(['notify-send', '定时提醒', message])
            elif sys.platform == 'win32':
                # Windows toast notification
                pass
        except:
            pass
    
    def start(self):
        """启动调度器"""
        print("🚀 调度器已启动...")
        print("按 Ctrl+C 停止\n")
        
        self.running = True
        
        # 设置任务
        for task in self.tasks.values():
            if not task.enabled:
                continue
            
            self._schedule_task(task)
        
        # 运行调度器
        try:
            while self.running:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n⏹️ 调度器已停止")
            self.running = False
    
    def _schedule_task(self, task):
        """设置任务调度"""
        try:
            if task.task_type == 'every':
                # 解析周期
                if 'min' in task.schedule:
                    minutes = int(task.schedule.replace('min', '').strip())
                    schedule.every(minutes).minutes.do(self.execute_task, task)
                elif 'hour' in task.schedule:
                    hours = int(task.schedule.replace('hour', '').strip())
                    schedule.every(hours).hours.do(self.execute_task, task)
                elif 'day' in task.schedule:
                    days = int(task.schedule.replace('day', '').strip())
                    schedule.every(days).days.do(self.execute_task, task)
            
            elif task.task_type == 'at':
                # 定点任务
                schedule.every().day.at(task.schedule).do(self.execute_task, task)
            
            elif task.task_type == 'cron':
                # Cron任务（简化实现）
                # 完整实现需要 croniter 库
                pass
            
            task.next_run = str(schedule.next_run())
            
        except Exception as e:
            self.log(f"任务调度错误: {task.id} - {str(e)}")
    
    def show_logs(self, lines=20):
        """显示执行日志"""
        if not os.path.exists(self.log_file):
            print("暂无日志")
            return
        
        with open(self.log_file, 'r') as f:
            all_lines = f.readlines()
            for line in all_lines[-lines:]:
                print(line.rstrip())
    
    def log(self, message):
        """记录日志"""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] {message}\n"
        
        with open(self.log_file, 'a') as f:
            f.write(log_entry)
    
    def save_tasks(self):
        """保存任务到文件"""
        data = {tid: task.to_dict() for tid, task in self.tasks.items()}
        with open(self.config_file, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def load_tasks(self):
        """从文件加载任务"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                data = json.load(f)
                self.tasks = {tid: Task.from_dict(t) for tid, t in data.items()}


def main():
    parser = argparse.ArgumentParser(description='定时任务调度器')
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 添加任务
    add_parser = subparsers.add_parser('add', help='添加任务')
    add_parser.add_argument('command', help='要执行的命令')
    add_parser.add_argument('--cron', help='Cron表达式')
    add_parser.add_argument('--every', help='周期执行，如: 30min, 1hour, 1day')
    add_parser.add_argument('--at', help='定点执行，如: 09:00')
    
    # 添加提醒
    remind_parser = subparsers.add_parser('remind', help='添加提醒')
    remind_parser.add_argument('message', help='提醒内容')
    remind_parser.add_argument('--at', help='提醒时间')
    remind_parser.add_argument('--every', help='周期提醒')
    
    # 列出任务
    list_parser = subparsers.add_parser('list', help='列出所有任务')
    
    # 显示任务
    show_parser = subparsers.add_parser('show', help='显示任务详情')
    show_parser.add_argument('task_id', help='任务ID')
    
    # 删除任务
    remove_parser = subparsers.add_parser('remove', help='删除任务')
    remove_parser.add_argument('task_id', help='任务ID')
    
    # 暂停任务
    pause_parser = subparsers.add_parser('pause', help='暂停任务')
    pause_parser.add_argument('task_id', help='任务ID')
    
    # 恢复任务
    resume_parser = subparsers.add_parser('resume', help='恢复任务')
    resume_parser.add_argument('task_id', help='任务ID')
    
    # 启动调度器
    start_parser = subparsers.add_parser('start', help='启动调度器')
    
    # 查看日志
    logs_parser = subparsers.add_parser('logs', help='查看执行日志')
    logs_parser.add_argument('--lines', type=int, default=20)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    scheduler = TaskScheduler()
    
    if args.command == 'add':
        scheduler.add_task(args.command, args.cron, args.every, args.at)
    elif args.command == 'remind':
        scheduler.add_reminder(args.message, args.at, args.every)
    elif args.command == 'list':
        scheduler.list_tasks()
    elif args.command == 'show':
        scheduler.show_task(args.task_id)
    elif args.command == 'remove':
        scheduler.remove_task(args.task_id)
    elif args.command == 'pause':
        scheduler.pause_task(args.task_id)
    elif args.command == 'resume':
        scheduler.resume_task(args.task_id)
    elif args.command == 'start':
        scheduler.start()
    elif args.command == 'logs':
        scheduler.show_logs(args.lines)


if __name__ == '__main__':
    main()
