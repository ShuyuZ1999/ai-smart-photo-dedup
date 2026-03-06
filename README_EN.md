# AI Duplicate Photo Cleaner

An intelligent tool for detecting and removing duplicate/similar photos using perceptual hashing and deep learning features.

## Features

- 🔍 **Smart Detection**: Uses pHash and ResNet features to find duplicates
- 🚀 **High Performance**: Multi-threaded processing for large photo libraries
- 🛡️ **Safe Operations**: Preview mode and backup support
- 📊 **Visual Reports**: HTML reports showing duplicate groups
- 🖼️ **Multiple Formats**: Supports JPG, PNG, GIF, BMP, WebP

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Scan for duplicates
python dedup.py scan /path/to/photos --output report.html

# Preview cleanup (dry run)
python dedup.py clean /path/to/photos --dry-run

# Auto-clean (keep best quality)
python dedup.py clean /path/to/photos --keep-best --backup ./backup
```

## How It Works

1. **Perceptual Hash**: Calculates pHash for visual similarity
2. **Feature Extraction**: Uses pre-trained ResNet for deep features
3. **Similarity Calculation**: Combines hash distance and cosine similarity
4. **Smart Grouping**: DBSCAN clustering for duplicate groups
5. **Quality Scoring**: Selects best photo based on resolution, sharpness, etc.

## License

MIT
