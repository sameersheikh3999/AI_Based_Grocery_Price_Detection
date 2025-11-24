# AI-Based Grocery Price Identification App

A comprehensive web application that uses artificial intelligence to identify grocery items and their prices from images. Built with modern web technologies and AI/ML capabilities.

## 🚀 Features

- **Image Upload & Processing**: Upload grocery images for analysis
- **AI-Powered Recognition**: Detect grocery items using computer vision
- **Price Extraction**: Extract and display prices from images
- **Real-time Analysis**: Get instant results with confidence scores
- **Responsive UI**: Modern, mobile-friendly interface
- **Price Comparison**: Compare prices across different stores
- **History Tracking**: Save and view previous scans

## 🛠️ Tech Stack

### Frontend
- **React.js** - Modern UI framework
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling
- **Axios** - HTTP client for API calls

### Backend
- **Python** - Core backend language
- **FastAPI** - High-performance web framework
- **OpenCV** - Computer vision processing
- **Tesseract OCR** - Text extraction from images
- **TensorFlow/PyTorch** - AI/ML models
- **SQLite** - Lightweight database

### AI/ML
- **YOLO/SSD** - Object detection for grocery items
- **OCR** - Optical Character Recognition for price extraction
- **NLP** - Natural Language Processing for item classification

## 📁 Project Structure

```
Grocery_Price_Detection_AI/
├── frontend/                 # React frontend application
├── backend/                  # Python FastAPI backend
├── ml_models/               # AI/ML models and training scripts
├── data/                    # Training data and datasets
├── docs/                    # Documentation
├── tests/                   # Test files
└── deployment/              # Deployment configurations
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/grocery-price-detection-ai.git
   cd grocery-price-detection-ai
   ```

2. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   ```
   ![Alt text](https://github.com/sameersheikh3999/AI_Based_Grocery_Price_Detection/blob/main/grocery.jpeg)

4. **Run the Application**
   ```bash
   # Terminal 1 - Backend
   cd backend
   uvicorn main:app --reload

   # Terminal 2 - Frontend
   cd frontend
   npm start
   ```

## 📖 Usage

1. Open the application in your browser
2. Upload an image of grocery items
3. The AI will detect items and extract prices
4. View results with confidence scores
5. Save scans for future reference

## 🤖 AI Model Training

The project includes pre-trained models and training scripts:

```bash
cd ml_models
python train_object_detection.py
python train_ocr_model.py
```

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📊 API Documentation

Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🚀 Deployment

### Docker Deployment
```bash
docker-compose up --build
```

### Cloud Deployment
- **Backend**: Deploy to Heroku, AWS, or Google Cloud
- **Frontend**: Deploy to Vercel, Netlify, or AWS S3
- **ML Models**: Use cloud ML services or deploy models separately

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenCV community for computer vision tools
- TensorFlow/PyTorch for ML frameworks
- React and FastAPI communities for excellent documentation

## 📞 Contact

- Project Link: [https://github.com/yourusername/grocery-price-detection-ai](https://github.com/yourusername/grocery-price-detection-ai)
- Email: your.email@example.com

## 📈 Roadmap

- [ ] Mobile app development
- [ ] Barcode scanning integration
- [ ] Multi-language support
- [ ] Advanced price prediction
- [ ] Store inventory integration
- [ ] Social features (price sharing) 
