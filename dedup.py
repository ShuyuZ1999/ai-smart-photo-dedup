#!/usr/bin/env python3
"""
AI 智能清理重复照片 - 主程序

使用方法:
    python dedup.py [目录路径] [选项]

示例:
    python dedup.py ~/Pictures
    python dedup.py ~/Pictures --auto-delete --threshold 0.85
"""

import argparse
import sys
import os
from pathlib import Path
from typing import Set

from core.detector import DuplicateDetector
from core.utils import delete_to_trash, format_size, confirm_deletion


def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description='AI 智能清理重复照片 - 自动检测并清理重复/相似图片',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python dedup.py ~/Pictures                    # 扫描 Pictures 目录
  python dedup.py ~/Pictures --auto-delete      # 自动删除重复照片
  python dedup.py ~/Pictures --threshold 0.85   # 设置相似度阈值
  python dedup.py ~/Pictures --dry-run          # 仅预览，不执行删除
        """
    )
    
    parser.add_argument(
        'directory',
        help='要扫描的图片目录路径'
    )
    
    parser.add_argument(
        '--threshold', '-t',
        type=float,
        default=0.90,
        help='相似度阈值 (0.0-1.0, 默认: 0.9)。值越高要求越严格'
    )
    
    parser.add_argument(
        '--auto-delete', '-a',
        action='store_true',
        help='自动删除重复照片（移动到回收站，不询问）'
    )
    
    parser.add_argument(
        '--dry-run', '-d',
        action='store_true',
        help='仅扫描并显示结果，不执行任何删除操作'
    )
    
    parser.add_argument(
        '--recursive', '-r',
        action='store_true',
        default=True,
        help='递归扫描子目录 (默认: True)'
    )
    
    parser.add_argument(
        '--format', '-f',
        type=str,
        default='jpg,jpeg,png,gif,webp,bmp,tiff',
        help='指定图片格式，逗号分隔 (默认: jpg,jpeg,png,gif,webp,bmp,tiff)'
    )
    
    parser.add_argument(
        '--workers', '-w',
        type=int,
        default=4,
        help='并行处理线程数 (默认: 4)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='输出检测报告到文件'
    )
    
    parser.add_argument(
        '--no-features',
        action='store_true',
        help='禁用深度学习特征提取（仅使用哈希，速度更快但精度较低）'
    )
    
    return parser.parse_args()


def main():
    """主函数"""
    args = parse_arguments()
    
    # 验证目录
    directory = Path(args.directory).expanduser().resolve()
    if not directory.exists():
        print(f"❌ 错误: 目录不存在: {directory}")
        sys.exit(1)
    
    if not directory.is_dir():
        print(f"❌ 错误: 不是有效目录: {directory}")
        sys.exit(1)
    
    # 验证阈值
    if not 0.0 <= args.threshold <= 1.0:
        print("❌ 错误: 阈值必须在 0.0 到 1.0 之间")
        sys.exit(1)
    
    # 解析图片格式
    extensions = {f'.{ext.strip().lower()}' for ext in args.format.split(',')}
    
    print("=" * 60)
    print("🤖 AI 智能清理重复照片")
    print("=" * 60)
    print(f"📁 目标目录: {directory}")
    print(f"🔍 相似度阈值: {args.threshold:.0%}")
    print(f"🖼️  图片格式: {', '.join(ext.lstrip('.') for ext in extensions)}")
    print(f"⚡ 并行线程: {args.workers}")
    print(f"🧠 AI 特征提取: {'禁用' if args.no_features else '启用'}")
    print(f"🗑️  删除模式: {'自动删除' if args.auto_delete else '手动确认' if not args.dry_run else '仅预览'}")
    print("=" * 60)
    print()
    
    # 初始化检测器
    # 将相似度阈值转换为哈希距离阈值
    hash_threshold = int((1 - args.threshold) * 256)
    
    detector = DuplicateDetector(
        hash_threshold=max(5, hash_threshold),
        feature_threshold=args.threshold,
        use_features=not args.no_features,
        num_workers=args.workers
    )
    
    # 执行检测
    try:
        groups = detector.detect(
            directory=str(directory),
            extensions=extensions,
            recursive=args.recursive
        )
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断操作")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 检测过程中出错: {e}")
        sys.exit(1)
    
    # 生成报告
    report = detector.generate_report(groups)
    print("\n" + report)
    
    # 保存报告到文件
    if args.output:
        try:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\n📝 报告已保存到: {args.output}")
        except Exception as e:
            print(f"\n⚠️ 保存报告失败: {e}")
    
    # 如果没有重复，直接退出
    if not groups:
        print("\n✨ 未发现重复图片，目录很干净！")
        sys.exit(0)
    
    # 计算可释放空间
    files_to_delete = []
    total_save_size = 0
    
    for group in groups:
        for img in group.images:
            if img != group.best_image:
                files_to_delete.append(img['path'])
                try:
                    total_save_size += Path(img['path']).stat().st_size
                except:
                    pass
    
    print(f"\n💾 删除后可释放空间: {format_size(total_save_size)}")
    
    # 执行删除
    if args.dry_run:
        print("\n🔍 干运行模式 - 未执行任何删除操作")
        print("   使用 --auto-delete 自动删除，或手动删除上述文件")
    elif args.auto_delete:
        print("\n🗑️  正在删除重复文件到回收站...")
        success_count = 0
        for file_path in files_to_delete:
            if delete_to_trash(file_path):
                success_count += 1
                print(f"  ✅ 已删除: {file_path}")
            else:
                print(f"  ❌ 删除失败: {file_path}")
        print(f"\n✅ 成功删除 {success_count}/{len(files_to_delete)} 个文件")
        print(f"💾 已释放空间: {format_size(total_save_size)}")
    else:
        # 交互式确认
        print("\n💡 提示: 使用 --auto-delete 参数可自动删除上述文件")
        print("   或使用 --dry-run 参数仅预览不删除")
        
        if confirm_deletion(files_to_delete):
            print("\n🗑️  正在删除...")
            success_count = 0
            for file_path in files_to_delete:
                if delete_to_trash(file_path):
                    success_count += 1
            print(f"✅ 已删除 {success_count} 个文件")
        else:
            print("\n❌ 已取消删除操作")
    
    print("\n✨ 完成！")


if __name__ == '__main__':
    main()
