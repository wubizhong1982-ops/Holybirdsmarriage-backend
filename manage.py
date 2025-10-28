#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from pathlib import Path


def main():
    """Run administrative tasks."""
    # 设置 Django 使用哪个配置文件，默认值: config.settings.local，如果环境变量 DJANGO_SETTINGS_MODULE 不存在，就设置为这个值
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

    # 尝试导入 Django 的 execute_from_command_line 函数，用于执行管理命令
    try:
        from django.core.management import execute_from_command_line  # noqa: PLC0415
    except ImportError as exc:
        raise ImportError(  # noqa: TRY003
            "Couldn't import Django. Are you sure it's installed and "  # noqa: EM101
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?",
        ) from exc

    # This allows easy placement of apps within the interior
    # holy_marriage_backend directory.
    current_path = Path(__file__).parent.resolve()
    sys.path.append(str(current_path / "holy_marriage_backend"))

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
