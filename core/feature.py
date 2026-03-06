"""
特征提取模块 - 使用预训练模型
"""

import torch
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image
import numpy as np


class FeatureExtractor:
    """图像特征提取器"""
    
    def __init__(self, model_name: str = 'resnet18'):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = self._load_model(model_name)
        self.model.eval()
        
        # 图像预处理
        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    def _load_model(self, model_name: str):
        """加载预训练模型"""
        if model_name == 'resnet18':
            model = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
            # 移除最后的全连接层，获取特征
            model = torch.nn.Sequential(*list(model.children())[:-1])
        elif model_name == 'resnet50':
            model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
            model = torch.nn.Sequential(*list(model.children())[:-1])
        else:
            raise ValueError(f"不支持的模型: {model_name}")
        
        return model.to(self.device)
    
    def extract(self, image_path: str) -> np.ndarray:
        """
        提取图像特征向量
        
        Args:
            image_path: 图片路径
            
        Returns:
            特征向量 (numpy array)
        """
        # 加载图像
        img = Image.open(image_path).convert('RGB')
        
        # 预处理
        img_tensor = self.transform(img).unsqueeze(0).to(self.device)
        
        # 提取特征
        with torch.no_grad():
            features = self.model(img_tensor)
        
        # 转换为 numpy 并展平
        features = features.cpu().numpy().flatten()
        
        # L2 归一化
        features = features / np.linalg.norm(features)
        
        return features
