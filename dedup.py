#!/usr/bin/env python3
"""
AI 智能清理重复照片 - 主程序入口
"""

import os
import sys
import json
import click
from pathlib import Path
from datetime import datetime

from core.detector import DuplicateDetector
from core.cleaner import PhotoCleaner
from utils.report import ReportGenerator


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """AI 智能清理重复照片工具"""
    pass


@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--threshold', '-t', default=0.9, help='相似度阈值 (0-1)')
@click.option('--recursive', '-r', is_flag=True, help='递归扫描子目录')
@click.option('--output', '-o', default='dedup_report.html', help='报告输出路径')
@click.option('--format', 'fmt', type=click.Choice(['html', 'json', 'csv']), default='html')
def scan(path, threshold, recursive, output, fmt):
    """扫描目录中的重复照片"""
    click.echo(f"🔍 正在扫描: {path}")
    
    detector = DuplicateDetector(similarity_threshold=threshold)
    duplicates = detector.scan_directory(path, recursive=recursive)
    
    click.echo(f"✅ 扫描完成！发现 {len(duplicates)} 组重复照片")
    
    # 生成报告
    generator = ReportGenerator()
    if fmt == 'html':
        generator.generate_html(duplicates, output)
    elif fmt == 'json':
        generator.generate_json(duplicates, output)
    else:
        generator.generate_csv(duplicates, output)
    
    click.echo(f"📊 报告已保存: {output}")


@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--dry-run', is_flag=True, help='预览模式，不实际删除')
@click.option('--keep-best', is_flag=True, help='自动保留每组中质量最佳的照片')
@click.option('--backup', type=click.Path(), help='备份目录路径')
@click.option('--threshold', '-t', default=0.9, help='相似度阈值')
def clean(path, dry_run, keep_best, backup, threshold):
    """清理重复照片"""
    if dry_run:
        click.echo("🛡️  预览模式 - 不会实际删除任何文件")
    
    detector = DuplicateDetector(similarity_threshold=threshold)
    duplicates = detector.scan_directory(path, recursive=True)
    
    if not duplicates:
        click.echo("✨ 未发现重复照片！")
        return
    
    cleaner = PhotoCleaner(backup_dir=backup)
    
    if keep_best:
        # 自动模式：保留每组最佳照片
        stats = cleaner.auto_clean(duplicates, dry_run=dry_run)
    else:
        # 交互模式：询问用户
        stats = cleaner.interactive_clean(duplicates, dry_run=dry_run)
    
    click.echo(f"\n📈 清理统计:")
    click.echo(f"   扫描文件数: {stats['scanned']}")
    click.echo(f"   重复组数: {stats['groups']}")
    click.echo(f"   释放空间: {stats['freed_space'] / 1024 / 1024:.2f} MB")
    click.echo(f"   删除文件数: {stats['deleted']}")


@cli.command()
@click.argument('path', type=click.Path(exists=True))
def analyze(path):
    """分析照片库统计信息"""
    detector = DuplicateDetector()
    stats = detector.analyze_directory(path)
    
    click.echo("📊 照片库分析报告")
    click.echo("=" * 40)
    click.echo(f"总文件数: {stats['total_files']}")
    click.echo(f"总大小: {stats['total_size'] / 1024 / 1024 / 1024:.2f} GB")
    click.echo(f"格式分布:")
    for fmt, count in stats['formats'].items():
        click.echo(f"  - {fmt}: {count}")


if __name__ == '__main__':
    cli()
