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

# 添加颜色支持
def print_header(text):
    click.echo(click.style(f"\n{'='*50}", fg='cyan'))
    click.echo(click.style(f"  {text}", fg='cyan', bold=True))
    click.echo(click.style(f"{'='*50}\n", fg='cyan'))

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
    print_header("🔍 开始扫描重复照片")
    click.echo(click.style(f"📂 目标目录: ", fg='yellow') + f"{path}")
    click.echo(click.style(f"🎯 相似度阈值: ", fg='yellow') + f"{threshold}")
    click.echo()
    
    detector = DuplicateDetector(similarity_threshold=threshold)
    duplicates = detector.scan_directory(path, recursive=recursive)
    
    click.echo(click.style(f"✅ 扫描完成！", fg='green', bold=True))
    click.echo(click.style(f"📊 发现 {len(duplicates)} 组重复照片", fg='green'))
    
    # 生成报告
    generator = ReportGenerator()
    if fmt == 'html':
        generator.generate_html(duplicates, output)
    elif fmt == 'json':
        generator.generate_json(duplicates, output)
    else:
        generator.generate_csv(duplicates, output)
    
    click.echo(click.style(f"📄 报告已保存: ", fg='blue') + f"{output}")


@cli.command()
@click.argument('path', type=click.Path(exists=True))
@click.option('--dry-run', is_flag=True, help='预览模式，不实际删除')
@click.option('--keep-best', is_flag=True, help='自动保留每组中质量最佳的照片')
@click.option('--backup', type=click.Path(), help='备份目录路径')
@click.option('--threshold', '-t', default=0.9, help='相似度阈值')
def clean(path, dry_run, keep_best, backup, threshold):
    """清理重复照片"""
    if dry_run:
        print_header("🛡️  预览模式 (不会实际删除)")
    else:
        print_header("🧹 开始清理重复照片")
    
    detector = DuplicateDetector(similarity_threshold=threshold)
    duplicates = detector.scan_directory(path, recursive=True)
    
    if not duplicates:
        click.echo(click.style("✨ 未发现重复照片！", fg='green'))
        return
    
    cleaner = PhotoCleaner(backup_dir=backup)
    
    if keep_best:
        stats = cleaner.auto_clean(duplicates, dry_run=dry_run)
    else:
        stats = cleaner.interactive_clean(duplicates, dry_run=dry_run)
    
    click.echo()
    print_header("📈 清理统计")
    click.echo(click.style(f"   扫描文件数: ", fg='yellow') + f"{stats['scanned']}")
    click.echo(click.style(f"   重复组数: ", fg='yellow') + f"{stats['groups']}")
    click.echo(click.style(f"   释放空间: ", fg='green') + f"{stats['freed_space'] / 1024 / 1024:.2f} MB")
    click.echo(click.style(f"   删除文件数: ", fg='red') + f"{stats['deleted']}")


@cli.command()
@click.argument('path', type=click.Path(exists=True))
def analyze(path):
    """分析照片库统计信息"""
    print_header("📊 照片库分析")
    
    detector = DuplicateDetector()
    stats = detector.analyze_directory(path)
    
    click.echo(click.style("📁 统计信息:", fg='cyan', bold=True))
    click.echo(click.style(f"   总文件数: ", fg='yellow') + f"{stats['total_files']}")
    click.echo(click.style(f"   总大小: ", fg='yellow') + f"{stats['total_size'] / 1024 / 1024 / 1024:.2f} GB")
    click.echo()
    click.echo(click.style("🖼️  格式分布:", fg='cyan', bold=True))
    for fmt, count in stats['formats'].items():
        click.echo(click.style(f"   - {fmt}: ", fg='yellow') + f"{count} 张")


if __name__ == '__main__':
    cli()
