"""
核心模块 - 重复检测引擎
"""

import os
import hashlib
from pathlib import Path
from typing import List, Dict, Tuple
from collections import defaultdict
import numpy as np
from PIL import Image
import cv2

from .hasher import ImageHasher
from .feature import FeatureExtractor


class DuplicateDetector:
    """重复照片检测器"""
    
    def __init__(self, similarity_threshold: float = 0.9, use_features: bool = True):
        self.threshold = similarity_threshold
        self.use_features = use_features
        self.hasher = ImageHasher()
        self.extractor = FeatureExtractor() if use_features else None
        
    def scan_directory(self, path: str, recursive: bool = True) -> List[List[Dict]]:
        """扫描目录查找重复照片"""
        image_files = self._collect_images(path, recursive)
        
        if not image_files:
            return []
        
        # 计算哈希值
        hash_dict = defaultdict(list)
        for img_path in image_files:
            try:
                img_hash = self.hasher.phash(img_path)
                hash_dict[img_hash].append(img_path)
            except Exception as e:
                print(f"处理失败 {img_path}: {e}")
                continue
        
        # 使用特征提取进行精细比较
        duplicates = []
        for hash_val, paths in hash_dict.items():
            if len(paths) > 1:
                groups = self._refine_groups(paths)
                duplicates.extend(groups)
        
        return duplicates
    
    def _collect_images(self, path: str, recursive: bool) -> List[str]:
        """收集所有图片文件"""
        extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff'}
        path_obj = Path(path)
        
        if recursive:
            files = path_obj.rglob('*')
        else:
            files = path_obj.iterdir()
        
        return [str(f) for f in files if f.suffix.lower() in extensions]
    
    def _refine_groups(self, paths: List[str]) -> List[List[Dict]]:
        """使用特征提取细化分组"""
        if not self.use_features or len(paths) <= 1:
            return [[{'path': p, 'size': os.path.getsize(p)} for p in paths]]
        
        # 提取特征
        features = {}
        for path in paths:
            try:
                features[path] = self.extractor.extract(path)
            except Exception:
                continue
        
        # 基于特征相似度聚类
        from sklearn.cluster import DBSCAN
        
        paths_list = list(features.keys())
        if len(paths_list) <= 1:
            return [[{'path': p, 'size': os.path.getsize(p)} for p in paths]]
        
        feature_matrix = np.array([features[p] for p in paths_list])
        
        # 计算相似度矩阵
        similarities = np.dot(feature_matrix, feature_matrix.T)
        norms = np.linalg.norm(feature_matrix, axis=1)
        similarities = similarities / np.outer(norms, norms)
        
        # 转换为距离矩阵进行聚类
        distances = 1 - similarities
        clustering = DBSCAN(eps=1-self.threshold, min_samples=2, metric='precomputed')
        labels = clustering.fit_predict(distances)
        
        # 组织分组结果
        groups = defaultdict(list)
        for i, label in enumerate(labels):
            if label >= 0:  # 忽略噪声点
                groups[label].append({
                    'path': paths_list[i],
                    'size': os.path.getsize(paths_list[i]),
                    'feature': features[paths_list[i]]
                })
        
        return list(groups.values())
    
    def analyze_directory(self, path: str) -> Dict:
        """分析目录统计信息"""
        image_files = self._collect_images(path, recursive=True)
        
        total_size = sum(os.path.getsize(f) for f in image_files)
        formats = defaultdict(int)
        
        for f in image_files:
            ext = Path(f).suffix.lower()
            formats[ext] += 1
        
        return {
            'total_files': len(image_files),
            'total_size': total_size,
            'formats': dict(formats)
        }
