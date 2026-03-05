"""
特征提取模块 - 使用深度学习模型提取图像特征
"""

import torch
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image
from typing import Union, List
from pathlib import Path
import numpy as np


class FeatureExtractor:
    """基于 ResNet 的图像特征提取器"""
    
    def __init__(self, device: str = None):
        """
        初始化特征提取器
        
        Args:
            device: 计算设备 ('cuda', 'cpu', 或 None 自动选择)
        """
        if device is None:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
        
        # 加载预训练的 ResNet50 模型
        self.model = models.resnet50(pretrained=True)
        # 移除最后的分类层，使用全局平均池化后的特征
        self.model = torch.nn.Sequential(*list(self.model.children())[:-1])
        self.model.to(self.device)
        self.model.eval()
        
        # 图像预处理
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    def extract(self, image_path: Union[str, Path]) -> np.ndarray:
        """
        提取单张图片的特征向量
        
        Args:
            image_path: 图片路径
            
        Returns:
            特征向量 (numpy array)
        """
        try:
            image = Image.open(image_path).convert('RGB')
            image_tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                features = self.model(image_tensor)
            
            # 展平特征向量
            features = features.squeeze().cpu().numpy()
            return features
        except Exception as e:
            print(f"Error extracting features from {image_path}: {e}")
            return None
    
    def extract_batch(self, image_paths: List[Union[str, Path]], batch_size: int = 32) -> List[np.ndarray]:
        """
        批量提取图片特征
        
        Args:
            image_paths: 图片路径列表
            batch_size: 批处理大小
            
        Returns:
            特征向量列表
        """
        features_list = []
        
        for i in range(0, len(image_paths), batch_size):
            batch_paths = image_paths[i:i + batch_size]
            batch_tensors = []
            valid_indices = []
            
            for idx, path in enumerate(batch_paths):
                try:
                    image = Image.open(path).convert('RGB')
                    image_tensor = self.transform(image)
                    batch_tensors.append(image_tensor)
                    valid_indices.append(idx)
                except Exception as e:
                    print(f"Error loading {path}: {e}")
                    features_list.append(None)
            
            if batch_tensors:
                batch = torch.stack(batch_tensors).to(self.device)
                with torch.no_grad():
                    features = self.model(batch)
                features = features.squeeze().cpu().numpy()
                
                # 将特征放回对应位置
                for idx, feat in zip(valid_indices, features):
                    features_list.append(feat)
        
        return features_list
    
    @staticmethod
    def cosine_similarity(features1: np.ndarray, features2: np.ndarray) -> float:
        """
        计算两个特征向量的余弦相似度
        
        Args:
            features1: 第一个特征向量
            features2: 第二个特征向量
            
        Returns:
            余弦相似度 (-1.0 到 1.0)
        """
        if features1 is None or features2 is None:
            return 0.0
        
        norm1 = np.linalg.norm(features1)
        norm2 = np.linalg.norm(features2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return np.dot(features1, features2) / (norm1 * norm2)
    
    @staticmethod
    def euclidean_distance(features1: np.ndarray, features2: np.ndarray) -> float:
        """
        计算两个特征向量的欧氏距离
        
        Args:
            features1: 第一个特征向量
            features2: 第二个特征向量
            
        Returns:
            欧氏距离
        """
        if features1 is None or features2 is None:
            return float('inf')
        return np.linalg.norm(features1 - features2)
