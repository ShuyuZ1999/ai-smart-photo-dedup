"""
图像处理工具
"""

import cv2
import numpy as np
from PIL import Image
from pathlib import Path


def load_image_safe(image_path: str) -> np.ndarray:
    """安全加载图像（处理各种格式）"""
    try:
        # 先尝试 OpenCV
        img = cv2.imread(image_path)
        if img is not None:
            return img
        
        # 失败则使用 PIL
        pil_img = Image.open(image_path)
        if pil_img.mode != 'RGB':
            pil_img = pil_img.convert('RGB')
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        
    except Exception as e:
        raise ValueError(f"无法加载图像 {image_path}: {e}")


def get_image_info(image_path: str) -> dict:
    """获取图像信息"""
    img = load_image_safe(image_path)
    height, width = img.shape[:2]
    file_size = Path(image_path).stat().st_size
    
    return {
        'path': image_path,
        'width': width,
        'height': height,
        'channels': img.shape[2] if len(img.shape) > 2 else 1,
        'file_size': file_size
    }


def calculate_sharpness(image_path: str) -> float:
    """计算图像清晰度（拉普拉斯方差）"""
    img = load_image_safe(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return cv2.Laplacian(gray, cv2.CV_64F).var()
