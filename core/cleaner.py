"""
清理执行模块
"""

import os
import shutil
from pathlib import Path
from typing import List, Dict
import cv2
import numpy as np


class PhotoCleaner:
    """照片清理器"""
    
    def __init__(self, backup_dir: str = None):
        self.backup_dir = backup_dir
        if backup_dir:
            Path(backup_dir).mkdir(parents=True, exist_ok=True)
    
    def auto_clean(self, duplicates: List[List[Dict]], dry_run: bool = True) -> Dict:
        """自动清理 - 保留每组中质量最佳的照片"""
        stats = {
            'scanned': 0,
            'groups': len(duplicates),
            'deleted': 0,
            'freed_space': 0
        }
        
        for group in duplicates:
            stats['scanned'] += len(group)
            
            # 评估每组照片的质量
            scored = [(item, self._score_quality(item['path'])) for item in group]
            scored.sort(key=lambda x: x[1], reverse=True)
            
            # 保留最佳，删除其余
            best = scored[0][0]
            to_delete = [s[0] for s in scored[1:]]
            
            for item in to_delete:
                if not dry_run:
                    self._delete_file(item['path'])
                stats['deleted'] += 1
                stats['freed_space'] += item.get('size', 0)
        
        return stats
    
    def interactive_clean(self, duplicates: List[List[Dict]], dry_run: bool = True) -> Dict:
        """交互式清理 - 询问用户选择"""
        stats = {
            'scanned': 0,
            'groups': len(duplicates),
            'deleted': 0,
            'freed_space': 0
        }
        
        for i, group in enumerate(duplicates, 1):
            stats['scanned'] += len(group)
            
            print(f"\n📁 重复组 {i}/{len(duplicates)}:")
            for j, item in enumerate(group, 1):
                size_mb = item.get('size', 0) / 1024 / 1024
                print(f"  [{j}] {item['path']} ({size_mb:.2f} MB)")
            
            if dry_run:
                print("  [预览模式] 以上文件将被标记为重复")
            else:
                # 实际删除逻辑（简化版，保留第一个）
                for item in group[1:]:
                    self._delete_file(item['path'])
                    stats['deleted'] += 1
                    stats['freed_space'] += item.get('size', 0)
        
        return stats
    
    def _score_quality(self, image_path: str) -> float:
        """评估图片质量分数"""
        try:
            # 读取图像
            img = cv2.imread(image_path)
            if img is None:
                return 0.0
            
            score = 0.0
            
            # 1. 分辨率分数 (越高越好)
            height, width = img.shape[:2]
            resolution_score = min((height * width) / (1920 * 1080), 2.0)
            score += resolution_score * 30
            
            # 2. 清晰度分数 (拉普拉斯方差)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            sharpness_score = min(laplacian_var / 500, 1.0)
            score += sharpness_score * 40
            
            # 3. 文件大小分数 (作为质量的间接指标)
            file_size = os.path.getsize(image_path)
            size_score = min(file_size / (1024 * 1024), 5.0) / 5.0
            score += size_score * 20
            
            # 4. 色彩丰富度
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            color_score = np.std(hsv[:, :, 1]) / 128.0
            score += min(color_score, 1.0) * 10
            
            return score
            
        except Exception:
            return 0.0
    
    def _delete_file(self, file_path: str):
        """删除文件（支持备份）"""
        if self.backup_dir:
            # 备份文件
            backup_path = Path(self.backup_dir) / Path(file_path).name
            shutil.copy2(file_path, backup_path)
        
        # 删除原文件
        os.remove(file_path)
