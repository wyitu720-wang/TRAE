---
name: task-scheduler
description: "定时任务调度器。支持定时执行脚本、定时提醒、定时备份等操作。可设置cron表达式或简单时间规则。"
license: MIT
---

# 定时任务调度器

## 功能概述

灵活的定时任务管理：
- ⏰ **定时执行** - 按时间执行脚本/命令
- 🔄 **周期任务** - 每分钟/每小时/每天执行
- 📅 **Cron表达式** - 支持标准cron语法
- 📝 **任务队列** - 管理多个定时任务
- 📊 **执行日志** - 记录任务执行历史
- 🔔 **提醒功能** - 定时发送提醒

## 使用方法

### 命令行

```bash
# 添加定时任务
python scripts/scheduler.py add "python backup.py" --cron "0 2 * * *"  # 每天凌晨2点

# 添加简单定时任务
python scripts/scheduler.py add "echo 'Hello'" --every 1hour
python scripts/scheduler.py add "python script.py" --every 30min
python scripts/scheduler.py add "backup.sh" --at "09:00"

# 列出所有任务
python scripts/scheduler.py list

# 删除任务
python scripts/scheduler.py remove <task_id>

# 启动调度器
python scripts/scheduler.py start

# 添加提醒
python scripts/scheduler.py remind "开会时间到了" --at "14:30"
```

### Python API

```python
from scripts.scheduler import TaskScheduler

scheduler = TaskScheduler()

# 添加定时任务
scheduler.add_task("backup.py", cron="0 2 * * *")
scheduler.add_task("cleanup.py", every="1day")
scheduler.add_task("check.py", every="30min")

# 添加一次性任务
scheduler.add_task("script.py", at="2024-01-15 10:00")

# 添加提醒
scheduler.add_reminder("开会", at="14:30")

# 启动调度器
scheduler.start()
```

## Cron 表达式说明

```
┌───────────── 分钟 (0-59)
│ ┌───────────── 小时 (0-23)
│ │ ┌───────────── 日 (1-31)
│ │ │ ┌───────────── 月 (1-12)
│ │ │ │ ┌───────────── 星期 (0-6, 0=周日)
│ │ │ │ │
* * * * *
```

### 常用示例

| 表达式 | 含义 |
|--------|------|
| `* * * * *` | 每分钟 |
| `0 * * * *` | 每小时整点 |
| `0 9 * * *` | 每天上午9点 |
| `0 9 * * 1-5` | 工作日上午9点 |
| `0 0 1 * *` | 每月1号零点 |
| `*/15 * * * *` | 每15分钟 |
| `0 9-17 * * *` | 每天9点到17点整点 |

## 任务类型

### 1. 周期任务

```bash
# 每30分钟执行
python scripts/scheduler.py add "check.py" --every 30min

# 每小时执行
python scripts/scheduler.py add "sync.py" --every 1hour

# 每天执行
python scripts/scheduler.py add "backup.py" --every 1day
```

### 2. 定点任务

```bash
# 指定时间执行
python scripts/scheduler.py add "report.py" --at "09:00"
python scripts/scheduler.py add "script.py" --at "2024-01-15 14:30"
```

### 3. Cron任务

```bash
# 使用cron表达式
python scripts/scheduler.py add "cleanup.py" --cron "0 2 * * *"
python scripts/scheduler.py add "weekly.py" --cron "0 9 * * 1"  # 每周一9点
```

### 4. 提醒任务

```bash
# 添加提醒
python scripts/scheduler.py remind "喝水时间" --every 1hour
python scripts/scheduler.py remind "下班了" --at "18:00"
```

## 任务管理

```bash
# 查看所有任务
python scripts/scheduler.py list

# 查看任务详情
python scripts/scheduler.py show <task_id>

# 暂停任务
python scripts/scheduler.py pause <task_id>

# 恢复任务
python scripts/scheduler.py resume <task_id>

# 删除任务
python scripts/scheduler.py remove <task_id>

# 查看执行日志
python scripts/scheduler.py logs
```

## 配置文件

编辑 `config.json`：

```json
{
  "timezone": "Asia/Shanghai",
  "log_file": "./logs/scheduler.log",
  "max_log_size": "10MB",
  "notification": {
    "enabled": true,
    "method": "desktop",
    "sound": true
  }
}
```

## 依赖

```bash
pip install schedule python-crontab
```

## 注意事项

- 调度器需要持续运行才能执行任务
- 建议使用系统服务（systemd/launchd）管理调度器
- 复杂任务建议使用系统自带的 cron
