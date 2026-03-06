"""
报告生成器
"""

import json
import csv
from pathlib import Path
from typing import List, Dict
from datetime import datetime


class ReportGenerator:
    """重复照片检测报告生成器"""
    
    def generate_html(self, duplicates: List[List[Dict]], output_path: str):
        """生成 HTML 报告"""
        html_template = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI 重复照片检测报告</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f5f5;
            padding: 20px;
            line-height: 1.6;
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
        }
        .header h1 { font-size: 28px; margin-bottom: 10px; }
        .stats { 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .stat-card h3 { color: #666; font-size: 14px; margin-bottom: 8px; }
        .stat-card .value { font-size: 32px; font-weight: bold; color: #333; }
        .group {
            background: white;
            border-radius: 8px;
            margin-bottom: 20px;
            overflow: hidden;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .group-header {
            background: #f8f9fa;
            padding: 15px 20px;
            border-bottom: 1px solid #e9ecef;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .group-header h3 { color: #333; font-size: 16px; }
        .badge {
            background: #dc3545;
            color: white;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
        }
        .group-content { padding: 20px; }
        .photo-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 15px;
        }
        .photo-item {
            border: 2px solid #e9ecef;
            border-radius: 8px;
            overflow: hidden;
            transition: border-color 0.2s;
        }
        .photo-item:hover { border-color: #667eea; }
        .photo-item img {
            width: 100%;
            height: 150px;
            object-fit: cover;
        }
        .photo-info {
            padding: 10px;
            font-size: 12px;
            color: #666;
        }
        .photo-info .path {
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .footer {
            text-align: center;
            padding: 30px;
            color: #999;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🖼️ AI 重复照片检测报告</h1>
            <p>生成时间: {timestamp}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <h3>重复组数</h3>
                <div class="value">{total_groups}</div>
            </div>
            <div class="stat-card">
                <h3>重复文件数</h3>
                <div class="value">{total_duplicates}</div>
            </div>
            <div class="stat-card">
                <h3>预估可释放空间</h3>
                <div class="value">{freed_space} MB</div>
            </div>
        </div>
        
        {groups_html}
        
        <div class="footer">
            <p>由 AI 智能清理重复照片工具生成</p>
        </div>
    </div>
</body>
</html>'''
        
        # 计算统计信息
        total_groups = len(duplicates)
        total_duplicates = sum(len(g) for g in duplicates)
        total_size = sum(
            item.get('size', 0) 
            for group in duplicates 
            for item in group
        ) / 1024 / 1024
        
        # 生成组 HTML
        groups_html = ''
        for i, group in enumerate(duplicates, 1):
            group_size = sum(item.get('size', 0) for item in group) / 1024 / 1024
            
            photos_html = ''
            for item in group:
                photos_html += f'''
                <div class="photo-item">
                    <div class="photo-info">
                        <div class="path">{item['path']}</div>
                        <div>{item.get('size', 0) / 1024 / 1024:.2f} MB</div>
                    </div>
                </div>'''
            
            groups_html += f'''
            <div class="group">
                <div class="group-header">
                    <h3>📁 重复组 #{i}</h3>
                    <span class="badge">{len(group)} 张照片 · {group_size:.2f} MB</span>
                </div>
                <div class="group-content">
                    <div class="photo-grid">
                        {photos_html}
                    </div>
                </div>
            </div>'''
        
        # 填充模板
        html = html_template.format(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_groups=total_groups,
            total_duplicates=total_duplicates,
            freed_space=f"{total_size:.1f}",
            groups_html=groups_html
        )
        
        Path(output_path).write_text(html, encoding='utf-8')
    
    def generate_json(self, duplicates: List[List[Dict]], output_path: str):
        """生成 JSON 报告"""
        data = {
            'generated_at': datetime.now().isoformat(),
            'total_groups': len(duplicates),
            'duplicates': duplicates
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def generate_csv(self, duplicates: List[List[Dict]], output_path: str):
        """生成 CSV 报告"""
        with open(output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Group', 'File Path', 'Size (Bytes)', 'Size (MB)'])
            
            for i, group in enumerate(duplicates, 1):
                for item in group:
                    writer.writerow([
                        i,
                        item['path'],
                        item.get('size', 0),
                        f"{item.get('size', 0) / 1024 / 1024:.2f}"
                    ])
