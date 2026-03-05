"""
图像哈希模块 - 使用感知哈希算法计算图像指纹
"""

import imagehash
from PIL import Image
from typing import Union
from pathlib import Path
import numpy as np


class ImageHasher:
    """图像哈希计算器，支持多种哈希算法"""
    
    def __init__(self, hash_size: int = 16):
        """
        初始化哈希器
        
        Args:
            hash_size: 哈希大小，越大越精确但计算量越大
        """
        self.hash_size = hash_size
    
    def compute_phash(self, image_path: Union[str, Path]) -> imagehash.ImageHash:
        """
        计算感知哈希 (pHash)
        
        Args:
            image_path: 图片路径
            
        Returns:
            ImageHash 对象
        """
        try:
            with Image.open(image_path) as img:
                # 转换为 RGB 模式（处理 RGBA、灰度等）
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                return imagehash.phash(img, hash_size=self.hash_size)
        except Exception as e:
            print(f"Error computing hash for {image_path}: {e}")
            return None
    
    def compute_dhash(self, image_path: Union[str, Path]) -> imagehash.ImageHash:
        """
        计算差值哈希 (dHash)
        
        Args:
            image_path: 图片路径
            
        Returns:
            ImageHash 对象
        """
        try:
            with Image.open(image_path) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                return imagehash.dhash(img, hash_size=self.hash_size)
        except Exception as e:
            print(f"Error computing dhash for {image_path}: {e}")
            return None
    
    def compute_whash(self, image_path: Union[str, Path]) -> imagehash.ImageHash:
        """
        计算小波哈希 (wHash)
        
        Args:
            image_path: 图片路径
            
        Returns:
            ImageHash 对象
        """
        try:
            with Image.open(image_path) as img:
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                return imagehash.whash(img, hash_size=self.hash_size)
        except Exception as e:
            print(f"Error computing whash for {image_path}: {e}")
            return None
    
    def compute_combined_hash(self, image_path: Union[str, Path]) -> dict:
        """
        计算组合哈希（pHash + dHash + wHash）
        
        Args:
            image_path: 图片路径
            
        Returns:
            包含多种哈希值的字典
        """
        return {
            'phash': self.compute_phash(image_path),
            'dhash': self.compute_dhash(image_path),
            'whash': self.compute_whash(image_path),
            'path': str(image_path)
        }
    
    @staticmethod
    def hamming_distance(hash1: imagehash.ImageHash, hash2: imagehash.ImageHash) -> int:
        """
        计算两个哈希之间的汉明距离
        
        Args:
            hash1: 第一个哈希
            hash2: 第二个哈希
            
        Returns:
            汉明距离（越小越相似）
        """
        if hash1 is None or hash2 is None:
            return float('inf')
        return hash1 - hash2
    
    @staticmethod
    def similarity_from_distance(distance: int, hash_size: int = 16) -> float:
        """
        将汉明距离转换为相似度分数
        
        Args:
            distance: 汉明距离
            hash_size: 哈希大小
            
        Returns:
            相似度分数 (0.0 - 1.0)
        """
        max_distance = hash_size * hash_size
        return max(0.0, 1.0 - (distance / max_distance))
