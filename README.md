# AI 智能清理重复照片

基于感知哈希（pHash）和深度学习特征的智能重复照片检测与清理工具。

## 功能特性

- 🔍 **智能检测**：使用感知哈希和 ResNet 特征提取检测重复/相似照片
- 🚀 **高性能**：支持多线程并行处理，快速扫描大量照片
- 🛡️ **安全操作**：默认预览模式，删除前需确认，支持备份
- 📊 **可视化报告**：生成 HTML 报告展示重复照片组
- 🖼️ **支持格式**：JPG、PNG、GIF、BMP、WebP 等常见格式

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 扫描重复照片

```bash
python dedup.py scan /path/to/photos --output report.html
```

### 2. 预览将要删除的文件（安全模式）

```bash
python dedup.py clean /path/to/photos --dry-run
```

### 3. 执行清理（保留质量最佳的照片）

```bash
python dedup.py clean /path/to/photos --keep-best --backup ./backup
```

## 工作原理

1. **感知哈希**：计算图像的 pHash，检测视觉上相似的图片
2. **特征提取**：使用预训练的 ResNet 模型提取深层特征
3. **相似度计算**：结合哈希距离和特征余弦相似度
4. **智能分组**：DBSCAN 聚类算法自动分组重复照片
5. **质量评估**：根据分辨率、清晰度、文件完整性选择最佳保留项

## 项目结构

```
ai-dedup-photos/
├── dedup.py          # 主程序入口
├── core/
│   ├── __init__.py
│   ├── hasher.py     # 图像哈希模块
│   ├── feature.py    # 特征提取模块
│   ├── detector.py   # 重复检测引擎
│   └── cleaner.py    # 清理执行模块
├── utils/
│   ├── __init__.py
│   ├── image.py      # 图像处理工具
│   └── report.py     # 报告生成器
├── tests/
│   └── test_detector.py
├── requirements.txt
└── README.md
```

## 许可证

MIT License
