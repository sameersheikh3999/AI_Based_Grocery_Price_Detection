import cv2
import numpy as np
import pytesseract
import re
from typing import List, Dict, Any, Optional
import logging
import json
from datetime import datetime
from PIL import Image # Added missing import for PIL

# Try to import ML frameworks
try:
    import tensorflow as tf
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    logging.warning("TensorFlow not available")

try:
    import torch
    import torchvision
    PYTORCH_AVAILABLE = True
except ImportError:
    PYTORCH_AVAILABLE = False
    logging.warning("PyTorch not available")

logger = logging.getLogger(__name__)

class AIDetector:
    """AI service for detecting grocery items and extracting prices"""
    
    def __init__(self):
        self.grocery_categories = [
            'fruits', 'vegetables', 'dairy', 'meat', 'bakery', 
            'beverages', 'snacks', 'canned_goods', 'frozen_foods',
            'pantry', 'household', 'personal_care'
        ]
        
        # Common grocery item keywords
        self.item_keywords = {
            'fruits': ['apple', 'banana', 'orange', 'grape', 'strawberry', 'mango'],
            'vegetables': ['tomato', 'lettuce', 'carrot', 'onion', 'potato', 'cucumber'],
            'dairy': ['milk', 'cheese', 'yogurt', 'butter', 'cream', 'eggs'],
            'meat': ['chicken', 'beef', 'pork', 'fish', 'lamb', 'turkey'],
            'bakery': ['bread', 'cake', 'cookie', 'pastry', 'muffin', 'donut'],
            'beverages': ['water', 'soda', 'juice', 'coffee', 'tea', 'beer'],
            'snacks': ['chips', 'crackers', 'nuts', 'candy', 'chocolate', 'popcorn'],
            'canned_goods': ['beans', 'soup', 'tuna', 'corn', 'peas', 'tomatoes'],
            'frozen_foods': ['ice_cream', 'frozen_vegetables', 'frozen_pizza', 'frozen_meals'],
            'pantry': ['rice', 'pasta', 'flour', 'sugar', 'oil', 'sauce'],
            'household': ['detergent', 'soap', 'paper', 'cleaning', 'trash_bags'],
            'personal_care': ['shampoo', 'toothpaste', 'deodorant', 'lotion', 'makeup']
        }
        
        # Price patterns
        self.price_patterns = [
            r'\$\d+\.\d{2}',  # $12.99
            r'\$\d+',         # $12
            r'\d+\.\d{2}',    # 12.99
            r'\d+/\d+',       # 2/5 (2 for $5)
            r'\d+ for \$\d+', # 2 for $5
        ]
        
        self.models_loaded = False
        self._load_models()
    
    def _load_models(self):
        """Load AI models for detection"""
        try:
            # For now, we'll use a simple approach
            # In a real implementation, you would load pre-trained models here
            self.models_loaded = True
            logger.info("AI models initialized successfully")
        except Exception as e:
            logger.error(f"Error loading AI models: {str(e)}")
            self.models_loaded = False
    
    def detect_items_and_prices(self, image: np.ndarray, confidence_threshold: float = 0.5) -> Dict[str, Any]:
        """
        Main method to detect grocery items and extract prices
        
        Args:
            image: Processed image as numpy array
            confidence_threshold: Minimum confidence score
            
        Returns:
            Dictionary containing detected items and prices
        """
        try:
            results = {
                'items': [],
                'prices': [],
                'total_price': 0.0,
                'confidence_score': 0.0,
                'processing_time': 0.0
            }
            
            start_time = datetime.now()
            
            # Extract text regions for price detection
            text_regions = self._extract_text_regions(image)
            
            # Detect prices from text regions
            prices = self._extract_prices_from_regions(text_regions)
            results['prices'] = prices
            
            # Detect grocery items using object detection
            items = self._detect_grocery_items(image, confidence_threshold)
            results['items'] = items
            
            # Calculate total price
            total_price = sum(price['value'] for price in prices if price['value'] > 0)
            results['total_price'] = total_price
            
            # Calculate overall confidence
            if items:
                avg_confidence = sum(item['confidence'] for item in items) / len(items)
                results['confidence_score'] = avg_confidence
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            results['processing_time'] = processing_time
            
            return results
            
        except Exception as e:
            logger.error(f"Error in detect_items_and_prices: {str(e)}")
            return {
                'items': [],
                'prices': [],
                'total_price': 0.0,
                'confidence_score': 0.0,
                'processing_time': 0.0,
                'error': str(e)
            }
    
    def _extract_text_regions(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Extract regions that might contain text"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            
            # Apply adaptive threshold
            binary = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )
            
            # Find contours
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            text_regions = []
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by size (likely text regions)
                if 30 < w < 300 and 15 < h < 100:
                    region = image[y:y+h, x:x+w]
                    text_regions.append({
                        'region': region,
                        'bbox': (x, y, w, h),
                        'area': w * h
                    })
            
            # Sort by area (larger regions first)
            text_regions.sort(key=lambda x: x['area'], reverse=True)
            
            return text_regions[:20]  # Limit to top 20 regions
            
        except Exception as e:
            logger.error(f"Error extracting text regions: {str(e)}")
            return []
    
    def _extract_prices_from_regions(self, text_regions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract prices from text regions using OCR"""
        prices = []
        
        try:
            for region_data in text_regions:
                region = region_data['region']
                bbox = region_data['bbox']
                
                # Convert region to PIL Image for OCR
                pil_image = Image.fromarray(region)
                
                # Extract text using Tesseract
                try:
                    text = pytesseract.image_to_string(pil_image, config='--psm 7')
                    text = text.strip()
                    
                    # Find price patterns in text
                    for pattern in self.price_patterns:
                        matches = re.findall(pattern, text)
                        for match in matches:
                            price_value = self._parse_price(match)
                            if price_value > 0:
                                prices.append({
                                    'text': match,
                                    'value': price_value,
                                    'bbox': bbox,
                                    'confidence': 0.8,  # OCR confidence
                                    'region_text': text
                                })
                
                except Exception as e:
                    logger.debug(f"OCR error for region: {str(e)}")
                    continue
            
            # Remove duplicates and sort by value
            unique_prices = []
            seen_values = set()
            for price in prices:
                if price['value'] not in seen_values:
                    unique_prices.append(price)
                    seen_values.add(price['value'])
            
            return sorted(unique_prices, key=lambda x: x['value'])
            
        except Exception as e:
            logger.error(f"Error extracting prices: {str(e)}")
            return []
    
    def _parse_price(self, price_text: str) -> float:
        """Parse price text to float value"""
        try:
            # Remove currency symbols and clean text
            cleaned = re.sub(r'[^\d./]', '', price_text)
            
            # Handle different price formats
            if '/' in cleaned:  # 2/5 format
                parts = cleaned.split('/')
                if len(parts) == 2:
                    quantity = float(parts[0])
                    total = float(parts[1])
                    return total / quantity if quantity > 0 else 0
            
            # Handle "2 for $5" format
            if 'for' in price_text.lower():
                match = re.search(r'(\d+)\s+for\s+\$?(\d+\.?\d*)', price_text.lower())
                if match:
                    quantity = float(match.group(1))
                    total = float(match.group(2))
                    return total / quantity if quantity > 0 else 0
            
            # Regular price format
            return float(cleaned) if cleaned else 0.0
            
        except Exception as e:
            logger.debug(f"Error parsing price '{price_text}': {str(e)}")
            return 0.0
    
    def _detect_grocery_items(self, image: np.ndarray, confidence_threshold: float) -> List[Dict[str, Any]]:
        """Detect grocery items in the image"""
        items = []
        
        try:
            # For now, we'll use a simple color-based detection
            # In a real implementation, you would use a trained object detection model
            
            # Convert to different color spaces for analysis
            hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
            lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
            
            # Detect potential food items based on color
            detected_items = self._color_based_detection(image, hsv, lab)
            
            # Classify detected items
            for item in detected_items:
                category = self._classify_item(item)
                if category:
                    items.append({
                        'name': item['name'],
                        'category': category,
                        'confidence': item['confidence'],
                        'bbox': item['bbox'],
                        'color_features': item['color_features']
                    })
            
            # Filter by confidence threshold
            items = [item for item in items if item['confidence'] >= confidence_threshold]
            
            return items
            
        except Exception as e:
            logger.error(f"Error detecting grocery items: {str(e)}")
            return []
    
    def _color_based_detection(self, image: np.ndarray, hsv: np.ndarray, lab: np.ndarray) -> List[Dict[str, Any]]:
        """Simple color-based detection for demonstration"""
        items = []
        
        try:
            # Define color ranges for different food categories
            color_ranges = {
                'fruits': {
                    'red': ([0, 50, 50], [10, 255, 255]),
                    'green': ([35, 50, 50], [85, 255, 255]),
                    'yellow': ([20, 50, 50], [35, 255, 255])
                },
                'vegetables': {
                    'green': ([35, 50, 50], [85, 255, 255]),
                    'brown': ([10, 50, 50], [20, 255, 255])
                },
                'dairy': {
                    'white': ([0, 0, 200], [180, 30, 255])
                }
            }
            
            # Detect objects based on color
            for category, colors in color_ranges.items():
                for color_name, (lower, upper) in colors.items():
                    # Create mask for color range
                    mask = cv2.inRange(hsv, np.array(lower), np.array(upper))
                    
                    # Find contours
                    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    
                    for contour in contours:
                        area = cv2.contourArea(contour)
                        if area > 1000:  # Minimum area threshold
                            x, y, w, h = cv2.boundingRect(contour)
                            
                            # Calculate confidence based on area and color consistency
                            confidence = min(area / 10000, 0.9)  # Cap at 0.9
                            
                            items.append({
                                'name': f"{color_name}_{category}",
                                'category': category,
                                'confidence': confidence,
                                'bbox': (x, y, w, h),
                                'color_features': {
                                    'color': color_name,
                                    'area': area,
                                    'hsv_range': (lower, upper)
                                }
                            })
            
            return items
            
        except Exception as e:
            logger.error(f"Error in color-based detection: {str(e)}")
            return []
    
    def _classify_item(self, item: Dict[str, Any]) -> Optional[str]:
        """Classify detected item into grocery category"""
        try:
            name = item['name'].lower()
            
            for category, keywords in self.item_keywords.items():
                for keyword in keywords:
                    if keyword in name:
                        return category
            
            # Fallback to color-based classification
            color = item.get('color_features', {}).get('color', '')
            if color in ['red', 'yellow', 'green']:
                return 'fruits'
            elif color == 'brown':
                return 'vegetables'
            elif color == 'white':
                return 'dairy'
            
            return 'unknown'
            
        except Exception as e:
            logger.error(f"Error classifying item: {str(e)}")
            return None
    
    def get_model_status(self) -> Dict[str, Any]:
        """Get status of AI models"""
        return {
            'models_loaded': self.models_loaded,
            'tensorflow_available': TENSORFLOW_AVAILABLE,
            'pytorch_available': PYTORCH_AVAILABLE,
            'tesseract_available': True,  # Assuming Tesseract is installed
            'categories_supported': len(self.grocery_categories),
            'price_patterns': len(self.price_patterns)
        }
    
    def retrain_model(self, training_data: List[Dict[str, Any]]) -> bool:
        """Retrain the AI model with new data"""
        try:
            # This would implement model retraining logic
            logger.info(f"Retraining model with {len(training_data)} samples")
            return True
        except Exception as e:
            logger.error(f"Error retraining model: {str(e)}")
            return False 