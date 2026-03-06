"""
图像哈希模块 - 感知哈希实现
"""

import cv2
import numpy as np
from PIL import Image


class ImageHasher:
    """图像哈希计算器"""
    
    def phash(self, image_path: str, hash_size: int = 8) -> str:
        """
        计算感知哈希 (pHash)
        
        Args:
            image_path: 图片路径
            hash_size: 哈希大小
            
        Returns:
            十六进制哈希字符串
        """
        # 读取图像
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError(f"无法读取图像: {image_path}")
        
        # 调整大小
        img = cv2.resize(img, (32, 32))
        
        # DCT 变换
        dct = cv2.dct(np.float32(img))
        
        # 取低频部分
        dct_low = dct[:hash_size, :hash_size]
        
        # 计算均值（排除直流分量）
        avg = (dct_low.sum() - dct_low[0, 0]) / (hash_size * hash_size - 1)
        
        # 生成哈希
        diff = dct_low > avg
        
        # 转换为十六进制字符串
        hash_str = ''
        for i in range(hash_size):
            for j in range(hash_size):
                hash_str += '1' if diff[i, j] else '0'
        
        return hex(int(hash_str, 2))[2:].zfill(hash_size * hash_size // 4)
    
    def dhash(self, image_path: str, hash_size: int = 8) -> str:
        """
        计算差值哈希 (dHash)
        
        Args:
            image_path: 图片路径
            hash_size: 哈希大小
            
        Returns:
            十六进制哈希字符串
        """
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise ValueError(f"无法读取图像: {image_path}")
        
        # 调整大小 (hash_size+1, hash_size)
        img = cv2.resize(img, (hash_size + 1, hash_size))
        
        # 计算差值
        diff = img[:, 1:] > img[:, :-1]
        
        # 转换为十六进制
        hash_str = ''
        for row in diff:
            for val in row:
                hash_str += '1' if val else '0'
        
        return hex(int(hash_str, 2))[2:].zfill(hash_size * hash_size // 4)
    
    def hamming_distance(self, hash1: str, hash2: str) -> int:
        """计算两个哈希的汉明距离"""
        if len(hash1) != len(hash2):
            raise ValueError("哈希长度不匹配")
        
        h1 = int(hash1, 16)
        h2 = int(hash2, 16)
        
        xor = h1 ^ h2
        distance = 0
        while xor:
            distance += xor & 1
            xor >>= 1
        
        return distance
