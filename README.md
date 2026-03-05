# AI 智能清理重复照片

使用 AI 技术（图像感知哈希 + 深度学习特征提取）自动检测并清理重复或相似的照片。

## 功能特性

- 🔍 **智能检测**：使用感知哈希 (pHash) 和深度学习特征提取检测重复/相似照片
- 📊 **相似度评分**：为每组相似照片计算相似度分数
- 🖼️ **预览对比**：并排显示相似照片供人工确认
- ⚡ **高效处理**：支持多线程并行处理，快速扫描大量照片
- 🛡️ **安全删除**：默认移动到回收站，支持预览后再删除
- 📁 **多格式支持**：支持 JPG、PNG、GIF、WebP、BMP、TIFF 等常见格式

## 安装

```bash
# 克隆仓库
git clone https://github.com/ShuyuZ1999/ai-dedup-photos.git
cd ai-dedup-photos

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

## 使用方法

### 快速开始

```bash
# 扫描指定目录
python dedup.py /path/to/your/photos

# 扫描并自动删除（移动到回收站）
python dedup.py /path/to/your/photos --auto-delete

# 设置相似度阈值（默认 0.9）
python dedup.py /path/to/your/photos --threshold 0.85
```

### 命令行参数

```
python dedup.py [目录路径] [选项]

选项:
  --threshold FLOAT     相似度阈值 (0.0-1.0, 默认: 0.9)
  --auto-delete         自动删除重复照片（移动到回收站）
  --dry-run            仅扫描，不执行任何删除操作
  --recursive, -r      递归扫描子目录
  --format FORMAT      指定图片格式 (默认: jpg,jpeg,png,gif,webp,bmp,tiff)
  --workers N          并行处理线程数 (默认: 4)
  --output FILE        输出重复照片报告到文件
```

## 工作原理

1. **图像哈希**：使用感知哈希算法 (pHash) 计算每张图片的指纹
2. **特征提取**：使用预训练的 ResNet 模型提取图像深层特征
3. **相似度计算**：结合哈希距离和特征相似度计算综合相似度分数
4. **聚类分组**：将相似照片分组，优先保留高分辨率/高质量版本

## 项目结构

```
ai-dedup-photos/
├── dedup.py           # 主程序入口
├── core/
│   ├── __init__.py
│   ├── hasher.py      # 图像哈希模块
│   ├── feature.py     # 特征提取模块
│   ├── detector.py    # 重复检测引擎
│   └── utils.py       # 工具函数
├── tests/
│   └── test_detector.py
├── requirements.txt
├── README.md
└── LICENSE
```

## 许可证

MIT License
