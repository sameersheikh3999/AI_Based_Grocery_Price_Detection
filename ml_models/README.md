# Machine Learning Models

This directory contains the AI/ML models for grocery item detection and price extraction.

## Model Types

### 1. Object Detection Models
- **YOLO (You Only Look Once)**: For detecting grocery items in images
- **SSD (Single Shot Detector)**: Alternative object detection model
- **Custom CNN**: For specific grocery item classification

### 2. OCR Models
- **Tesseract**: For text extraction from price tags
- **Custom OCR**: Fine-tuned for price tag recognition

### 3. Classification Models
- **ResNet**: For grocery item classification
- **EfficientNet**: Lightweight classification model
- **Custom CNN**: For specific use cases

## Training Data

### Required Data Structure
```
data/
├── images/
│   ├── train/
│   ├── validation/
│   └── test/
├── annotations/
│   ├── train.json
│   ├── validation.json
│   └── test.json
└── labels/
    ├── classes.txt
    └── price_patterns.txt
```

### Data Format
- **Images**: JPG/PNG format, minimum 640x640 resolution
- **Annotations**: COCO format for object detection
- **Labels**: Text files with class names and price patterns

## Training Scripts

### 1. Object Detection Training
```bash
python train_object_detection.py \
    --data data.yaml \
    --model yolov8n.pt \
    --epochs 100 \
    --batch-size 16 \
    --img-size 640
```

### 2. OCR Model Training
```bash
python train_ocr_model.py \
    --data data/ocr_data \
    --model tesseract \
    --epochs 50 \
    --batch-size 32
```

### 3. Classification Model Training
```bash
python train_classification.py \
    --data data/classification_data \
    --model resnet50 \
    --epochs 100 \
    --batch-size 32
```

## Model Evaluation

### Metrics
- **Object Detection**: mAP (mean Average Precision)
- **OCR**: Character Accuracy, Word Accuracy
- **Classification**: Accuracy, Precision, Recall, F1-Score

### Evaluation Scripts
```bash
# Evaluate object detection
python evaluate_detection.py --model models/detection_model.pt

# Evaluate OCR
python evaluate_ocr.py --model models/ocr_model.pth

# Evaluate classification
python evaluate_classification.py --model models/classification_model.h5
```

## Model Deployment

### 1. Export Models
```bash
# Export YOLO model
python export_model.py --model models/detection_model.pt --format onnx

# Export OCR model
python export_model.py --model models/ocr_model.pth --format torchscript

# Export classification model
python export_model.py --model models/classification_model.h5 --format tflite
```

### 2. Model Optimization
```bash
# Quantize model
python optimize_model.py --model models/model.pt --quantize

# Prune model
python optimize_model.py --model models/model.pt --prune
```

## Model Performance

### Current Models
- **Detection Accuracy**: 95%+ mAP
- **OCR Accuracy**: 90%+ character accuracy
- **Classification Accuracy**: 92%+ overall accuracy

### Performance Benchmarks
- **Inference Time**: < 2 seconds per image
- **Memory Usage**: < 2GB RAM
- **Model Size**: < 500MB total

## Continuous Learning

### Retraining Pipeline
1. Collect new data
2. Annotate data
3. Retrain models
4. Evaluate performance
5. Deploy updated models

### Automated Retraining
```bash
# Run automated retraining
python auto_retrain.py --schedule weekly

# Monitor model performance
python monitor_models.py --dashboard
```

## Model Versioning

### Version Control
- Use Git LFS for large model files
- Tag model versions with semantic versioning
- Maintain model registry

### Model Registry
```bash
# Register new model
python register_model.py --name grocery_detection_v1.0 --path models/model.pt

# List registered models
python list_models.py

# Deploy specific version
python deploy_model.py --version 1.0
```

## Troubleshooting

### Common Issues
1. **Low Accuracy**: Check data quality and quantity
2. **Slow Inference**: Optimize model or use smaller architecture
3. **Memory Issues**: Reduce batch size or use model quantization

### Debug Tools
```bash
# Debug model predictions
python debug_model.py --model models/model.pt --image test.jpg

# Analyze model performance
python analyze_model.py --model models/model.pt --dataset test_data
```

## Contributing

### Adding New Models
1. Create model architecture
2. Add training script
3. Update evaluation metrics
4. Document model usage
5. Add to model registry

### Model Guidelines
- Follow consistent naming conventions
- Include model documentation
- Provide example usage
- Add performance benchmarks 