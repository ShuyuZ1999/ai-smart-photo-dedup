"""
测试模块
"""

import unittest
import tempfile
import numpy as np
from PIL import Image
import os

from core.hasher import ImageHasher
from core.feature import FeatureExtractor
from core.detector import DuplicateDetector


class TestImageHasher(unittest.TestCase):
    """测试图像哈希功能"""
    
    def setUp(self):
        self.hasher = ImageHasher()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def _create_test_image(self, name, size=(100, 100), color=(255, 0, 0)):
        """创建测试图片"""
        img = Image.new('RGB', size, color)
        path = os.path.join(self.temp_dir, name)
        img.save(path)
        return path
    
    def test_phash_consistency(self):
        """测试相同图片的 pHash 一致性"""
        img_path = self._create_test_image('test1.jpg')
        hash1 = self.hasher.phash(img_path)
        hash2 = self.hasher.phash(img_path)
        self.assertEqual(hash1, hash2)
    
    def test_phash_similarity(self):
        """测试相似图片的 pHash 相似性"""
        img1 = self._create_test_image('orig.jpg', (100, 100), (255, 0, 0))
        img2 = self._create_test_image('similar.jpg', (100, 100), (255, 1, 0))
        
        hash1 = self.hasher.phash(img1)
        hash2 = self.hasher.phash(img2)
        
        distance = self.hasher.hamming_distance(hash1, hash2)
        self.assertLess(distance, 5)  # 相似图片汉明距离应该很小


class TestDuplicateDetector(unittest.TestCase):
    """测试重复检测器"""
    
    def setUp(self):
        self.detector = DuplicateDetector()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir)
    
    def _create_test_image(self, name, size=(100, 100), color=(255, 0, 0)):
        """创建测试图片"""
        img = Image.new('RGB', size, color)
        path = os.path.join(self.temp_dir, name)
        img.save(path)
        return path
    
    def test_find_duplicates(self):
        """测试查找重复图片"""
        # 创建两张相同的图片
        img1 = self._create_test_image('dup1.jpg', (100, 100), (128, 128, 128))
        img2 = self._create_test_image('dup2.jpg', (100, 100), (128, 128, 128))
        # 创建一张不同的图片
        img3 = self._create_test_image('unique.jpg', (100, 100), (255, 0, 0))
        
        duplicates = self.detector.scan_directory(self.temp_dir, recursive=False)
        
        # 应该找到一组重复
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(len(duplicates[0]), 2)


if __name__ == '__main__':
    unittest.main()
