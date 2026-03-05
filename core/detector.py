"""
重复检测引擎 - 整合哈希和特征检测重复/相似图片
"""

import os
from pathlib import Path
from typing import List, Dict, Tuple, Set
from collections import defaultdict
import numpy as np
from tqdm import tqdm
import concurrent.futures
from dataclasses import dataclass

from .hasher import ImageHasher
from .feature import FeatureExtractor


@dataclass
class DuplicateGroup:
    """重复图片组"""
    images: List[Dict]  # 包含路径、相似度等信息的字典列表
    best_image: Dict    # 最佳图片（最高分辨率/质量）
    similarity_score: float  # 组内相似度


class DuplicateDetector:
    """重复图片检测器"""
    
    def __init__(self, 
                 hash_threshold: int = 10,
                 feature_threshold: float = 0.85,
                 use_features: bool = True,
                 num_workers: int = 4):
        """
        初始化检测器
        
        Args:
            hash_threshold: 哈希汉明距离阈值（小于此值视为相似）
            feature_threshold: 特征相似度阈值（大于此值视为相似）
            use_features: 是否使用深度学习特征
            num_workers: 并行处理线程数
        """
        self.hash_threshold = hash_threshold
        self.feature_threshold = feature_threshold
        self.use_features = use_features
        self.num_workers = num_workers
        
        self.hasher = ImageHasher(hash_size=16)
        if use_features:
            self.extractor = FeatureExtractor()
    
    def scan_directory(self, 
                       directory: str, 
                       extensions: Set[str] = None,
                       recursive: bool = True) -> List[Path]:
        """
        扫描目录获取所有图片文件
        
        Args:
            directory: 目标目录
            extensions: 图片扩展名集合
            recursive: 是否递归扫描
            
        Returns:
            图片路径列表
        """
        if extensions is None:
            extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp', '.tiff', '.tif'}
        
        directory = Path(directory)
        images = []
        
        if recursive:
            pattern = '**/*'
        else:
            pattern = '*'
        
        for ext in extensions:
            images.extend(directory.glob(f"{pattern}{ext}"))
            images.extend(directory.glob(f"{pattern}{ext.upper()}"))
        
        return sorted(set(images))
    
    def compute_hashes_parallel(self, image_paths: List[Path]) -> List[Dict]:
        """
        并行计算所有图片的哈希值
        
        Args:
            image_paths: 图片路径列表
            
        Returns:
            包含哈希信息的字典列表
        """
        results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.num_workers) as executor:
            future_to_path = {
                executor.submit(self.hasher.compute_combined_hash, path): path 
                for path in image_paths
            }
            
            for future in tqdm(concurrent.futures.as_completed(future_to_path), 
                              total=len(image_paths), 
                              desc="计算哈希"):
                result = future.result()
                if result and result['phash'] is not None:
                    results.append(result)
        
        return results
    
    def find_hash_duplicates(self, hash_results: List[Dict]) -> List[List[Dict]]:
        """
        基于哈希值查找重复图片
        
        Args:
            hash_results: 哈希结果列表
            
        Returns:
            重复图片组列表
        """
        groups = []
        used = set()
        
        for i, img1 in enumerate(tqdm(hash_results, desc="哈希比对")):
            if i in used:
                continue
            
            group = [img1]
            used.add(i)
            
            for j, img2 in enumerate(hash_results[i+1:], start=i+1):
                if j in used:
                    continue
                
                # 计算平均汉明距离
                distances = [
                    self.hasher.hamming_distance(img1['phash'], img2['phash']),
                    self.hasher.hamming_distance(img1['dhash'], img2['dhash']),
                    self.hasher.hamming_distance(img1['whash'], img2['whash'])
                ]
                avg_distance = sum(distances) / len(distances)
                
                if avg_distance <= self.hash_threshold:
                    group.append(img2)
                    used.add(j)
            
            if len(group) > 1:
                groups.append(group)
        
        return groups
    
    def refine_with_features(self, hash_groups: List[List[Dict]]) -> List[DuplicateGroup]:
        """
        使用深度学习特征精化重复检测结果
        
        Args:
            hash_groups: 哈希检测出的候选组
            
        Returns:
            精化后的重复组列表
        """
        if not self.use_features:
            return [
                DuplicateGroup(
                    images=g,
                    best_image=self._select_best_image(g),
                    similarity_score=0.95
                ) for g in hash_groups
            ]
        
        refined_groups = []
        
        for group in tqdm(hash_groups, desc="特征精化"):
            # 提取组内所有图片的特征
            paths = [g['path'] for g in group]
            features = []
            
            for path in paths:
                feat = self.extractor.extract(path)
                features.append(feat)
            
            # 基于特征相似度重新分组
            feature_groups = self._cluster_by_features(group, features)
            refined_groups.extend(feature_groups)
        
        return refined_groups
    
    def _cluster_by_features(self, 
                             image_group: List[Dict], 
                             features: List[np.ndarray]) -> List[DuplicateGroup]:
        """
        基于特征相似度进行聚类
        """
        n = len(image_group)
        if n < 2:
            return []
        
        # 计算相似度矩阵
        similarity_matrix = np.zeros((n, n))
        for i in range(n):
            for j in range(i+1, n):
                if features[i] is not None and features[j] is not None:
                    sim = self.extractor.cosine_similarity(features[i], features[j])
                    similarity_matrix[i][j] = sim
                    similarity_matrix[j][i] = sim
        
        # 使用并查集合并相似图片
        parent = list(range(n))
        
        def find(x):
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]
        
        def union(x, y):
            px, py = find(x), find(y)
            if px != py:
                parent[px] = py
        
        # 合并相似度高于阈值的图片
        for i in range(n):
            for j in range(i+1, n):
                if similarity_matrix[i][j] >= self.feature_threshold:
                    union(i, j)
        
        # 收集分组结果
        clusters = defaultdict(list)
        for i in range(n):
            clusters[find(i)].append(i)
        
        # 构建 DuplicateGroup
        result = []
        for indices in clusters.values():
            if len(indices) > 1:
                group_images = [image_group[i] for i in indices]
                avg_sim = np.mean([
                    similarity_matrix[i][j] 
                    for i in indices for j in indices if i < j
                ]) if len(indices) > 1 else 1.0
                
                result.append(DuplicateGroup(
                    images=group_images,
                    best_image=self._select_best_image(group_images),
                    similarity_score=float(avg_sim)
                ))
        
        return result
    
    def _select_best_image(self, images: List[Dict]) -> Dict:
        """
        从重复组中选择最佳图片（分辨率最高、文件大小最大）
        """
        def score(img):
            try:
                stat = Path(img['path']).stat()
                return stat.st_size
            except:
                return 0
        
        return max(images, key=score)
    
    def detect(self, 
               directory: str,
               extensions: Set[str] = None,
               recursive: bool = True) -> List[DuplicateGroup]:
        """
        执行完整的重复检测流程
        
        Args:
            directory: 目标目录
            extensions: 图片扩展名集合
            recursive: 是否递归扫描
            
        Returns:
            检测到的重复组列表
        """
        # 1. 扫描目录
        print(f"📁 扫描目录: {directory}")
        image_paths = self.scan_directory(directory, extensions, recursive)
        print(f"🖼️  找到 {len(image_paths)} 张图片")
        
        if len(image_paths) < 2:
            print("图片数量不足，无法检测重复")
            return []
        
        # 2. 计算哈希
        print("\n🔐 计算图片哈希...")
        hash_results = self.compute_hashes_parallel(image_paths)
        print(f"✅ 成功计算 {len(hash_results)} 张图片的哈希")
        
        # 3. 基于哈希查找候选重复组
        print("\n🔍 基于哈希查找重复...")
        hash_groups = self.find_hash_duplicates(hash_results)
        print(f"📊 哈希检测发现 {len(hash_groups)} 个候选组")
        
        if not hash_groups:
            return []
        
        # 4. 使用特征精化
        print("\n🧠 使用 AI 特征精化结果...")
        final_groups = self.refine_with_features(hash_groups)
        print(f"✅ 最终检测到 {len(final_groups)} 组重复图片")
        
        return final_groups
    
    def generate_report(self, groups: List[DuplicateGroup]) -> str:
        """
        生成检测报告
        """
        if not groups:
            return "未检测到重复图片"
        
        lines = ["=" * 60]
        lines.append("📋 重复图片检测报告")
        lines.append("=" * 60)
        lines.append(f"总计: {len(groups)} 组重复图片\n")
        
        total_duplicates = 0
        for i, group in enumerate(groups, 1):
            lines.append(f"\n【第 {i} 组】相似度: {group.similarity_score:.2%}")
            lines.append(f"  推荐保留: {group.best_image['path']}")
            lines.append("  重复文件:")
            
            for img in group.images:
                path = img['path']
                size_mb = Path(path).stat().st_size / (1024 * 1024)
                marker = " ✅ 推荐" if img == group.best_image else ""
                lines.append(f"    - {path} ({size_mb:.2f} MB){marker}")
                total_duplicates += 1
        
        lines.append(f"\n{'=' * 60}")
        lines.append(f"可释放空间: 约 {total_duplicates - len(groups)} 张重复图片")
        
        return "\n".join(lines)
