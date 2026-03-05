"""
测试模块 - 重复检测器单元测试
"""

import unittest
import tempfile
import os
from pathlib import Path
from PIL import Image
import numpy as np

from core.hasher import ImageHasher
from core.feature import FeatureExtractor
from core.detector import DuplicateDetector


class TestImageHasher(unittest.TestCase):
    """测试图像哈希模块"""
    
    def setUp(self):
        self.hasher = ImageHasher(hash_size=16)
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        # 清理临时文件
        for f in Path(self.temp_dir).glob('*'):
            f.unlink()
        Path(self.temp_dir).rmdir()
    
    def create_test_image(self, name: str, size: tuple = (100, 100), color: tuple = (255, 0, 0)):
        """创建测试图片"""
        img = Image.new('RGB', size, color)
        path = Path(self.temp_dir) / name
        img.save(path)
        return path
    
    def test_phash_computation(self):
        """测试感知哈希计算"""
        img_path = self.create_test_image('test1.jpg')
        hash_val = self.hasher.compute_phash(img_path)
        self.assertIsNotNone(hash_val)
        self.assertEqual(len(str(hash_val)), 16)  # 16x16 hash = 64 bits = 16 hex chars
    
    def test_hash_similarity(self):
        """测试相似图片的哈希距离"""
        # 创建两张几乎相同的图片
        img1 = self.create_test_image('similar1.jpg', color=(100, 150, 200))
        img2 = self.create_test_image('similar2.jpg', color=(100, 150, 200))
        
        hash1 = self.hasher.compute_phash(img1)
        hash2 = self.hasher.compute_phash(img2)
        
        distance = self.hasher.hamming_distance(hash1, hash2)
        self.assertEqual(distance, 0)  # 完全相同
    
    def test_hash_dissimilarity(self):
        """测试不同图片的哈希距离"""
        img1 = self.create_test_image('diff1.jpg', color=(255, 0, 0))
        img2 = self.create_test_image('diff2.jpg', color=(0, 255, 0))
        
        hash1 = self.hasher.compute_phash(img1)
        hash2 = self.hasher.compute_phash(img2)
        
        distance = self.hasher.hamming_distance(hash1, hash2)
        self.assertGreater(distance, 0)  # 应该不同


class TestFeatureExtractor(unittest.TestCase):
    """测试特征提取模块"""
    
    def setUp(self):
        self.extractor = FeatureExtractor(device='cpu')
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        for f in Path(self.temp_dir).glob('*'):
            f.unlink()
        Path(self.temp_dir).rmdir()
    
    def create_test_image(self, name: str, color: tuple = (100, 150, 200)):
        """创建测试图片"""
        img = Image.new('RGB', (224, 224), color)
        path = Path(self.temp_dir) / name
        img.save(path)
        return path
    
    def test_feature_extraction(self):
        """测试特征提取"""
        img_path = self.create_test_image('feature_test.jpg')
        features = self.extractor.extract(img_path)
        
        self.assertIsNotNone(features)
        self.assertEqual(features.shape, (2048,))  # ResNet50 输出维度
    
    def test_cosine_similarity(self):
        """测试余弦相似度计算"""
        # 相同图片应该相似度为1
        img_path = self.create_test_image('sim1.jpg')
        features1 = self.extractor.extract(img_path)
        features2 = self.extractor.extract(img_path)
        
        sim = self.extractor.cosine_similarity(features1, features2)
        self.assertAlmostEqual(sim, 1.0, places=5)


class TestDuplicateDetector(unittest.TestCase):
    """测试重复检测器"""
    
    def setUp(self):
        self.detector = DuplicateDetector(
            hash_threshold=10,
            feature_threshold=0.85,
            use_features=False,  # 测试中禁用特征提取以加快速度
            num_workers=2
        )
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        for f in Path(self.temp_dir).glob('**/*'):
            if f.is_file():
                f.unlink()
        Path(self.temp_dir).rmdir()
    
    def create_test_image(self, name: str, color: tuple = (100, 150, 200)):
        """创建测试图片"""
        img = Image.new('RGB', (100, 100), color)
        path = Path(self.temp_dir) / name
        img.save(path)
        return path
    
    def test_scan_directory(self):
        """测试目录扫描"""
        # 创建几张测试图片
        self.create_test_image('img1.jpg')
        self.create_test_image('img2.png')
        self.create_test_image('img3.gif')
        
        images = self.detector.scan_directory(self.temp_dir)
        self.assertEqual(len(images), 3)
    
    def test_detect_duplicates(self):
        """测试重复检测"""
        # 创建重复图片
        self.create_test_image('original.jpg', color=(100, 150, 200))
        self.create_test_image('duplicate.jpg', color=(100, 150, 200))
        self.create_test_image('different.jpg', color=(50, 100, 150))
        
        groups = self.detector.detect(self.temp_dir)
        
        # 应该检测出一组重复
        self.assertEqual(len(groups), 1)
        self.assertEqual(len(groups[0].images), 2)


if __name__ == '__main__':
    unittest.main()
