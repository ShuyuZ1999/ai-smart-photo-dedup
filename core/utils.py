"""
工具函数模块
"""

import os
from pathlib import Path
from typing import List, Union
from send2trash import send2trash


def delete_to_trash(file_path: Union[str, Path]) -> bool:
    """
    安全删除文件到回收站
    
    Args:
        file_path: 文件路径
        
    Returns:
        是否成功删除
    """
    try:
        send2trash(str(file_path))
        return True
    except Exception as e:
        print(f"删除失败 {file_path}: {e}")
        return False


def get_file_size(file_path: Union[str, Path]) -> int:
    """
    获取文件大小（字节）
    """
    try:
        return Path(file_path).stat().st_size
    except:
        return 0


def format_size(size_bytes: int) -> str:
    """
    格式化文件大小显示
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def confirm_deletion(files: List[str]) -> bool:
    """
    交互式确认删除
    
    Args:
        files: 要删除的文件列表
        
    Returns:
        用户是否确认
    """
    print(f"\n⚠️  即将删除 {len(files)} 个文件到回收站:")
    for f in files[:5]:
        print(f"  - {f}")
    if len(files) > 5:
        print(f"  ... 还有 {len(files) - 5} 个文件")
    
    while True:
        choice = input("\n确认删除? [y/N]: ").strip().lower()
        if choice in ('y', 'yes'):
            return True
        elif choice in ('n', 'no', ''):
            return False
        print("请输入 y 或 n")
