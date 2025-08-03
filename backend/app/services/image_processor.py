import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import io
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class ImageProcessor:
    """Service for processing and enhancing images for better AI detection"""
    
    def __init__(self):
        self.target_size = (640, 640)  # Standard size for most AI models
        self.enhancement_factor = 1.5
    
    def process_image(self, image_data: bytes) -> np.ndarray:
        """
        Process uploaded image data for AI detection
        
        Args:
            image_data: Raw image bytes
            
        Returns:
            Processed image as numpy array
        """
        try:
            # Convert bytes to PIL Image
            pil_image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if necessary
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # Enhance image quality
            enhanced_image = self._enhance_image(pil_image)
            
            # Resize image
            resized_image = self._resize_image(enhanced_image)
            
            # Convert to numpy array
            numpy_image = np.array(resized_image)
            
            # Apply additional OpenCV preprocessing
            processed_image = self._apply_cv_preprocessing(numpy_image)
            
            return processed_image
            
        except Exception as e:
            logger.error(f"Error processing image: {str(e)}")
            raise
    
    def _enhance_image(self, image: Image.Image) -> Image.Image:
        """Enhance image quality for better detection"""
        try:
            # Enhance contrast
            contrast_enhancer = ImageEnhance.Contrast(image)
            enhanced = contrast_enhancer.enhance(self.enhancement_factor)
            
            # Enhance sharpness
            sharpness_enhancer = ImageEnhance.Sharpness(enhanced)
            enhanced = sharpness_enhancer.enhance(self.enhancement_factor)
            
            # Enhance brightness slightly
            brightness_enhancer = ImageEnhance.Brightness(enhanced)
            enhanced = brightness_enhancer.enhance(1.1)
            
            return enhanced
            
        except Exception as e:
            logger.warning(f"Error enhancing image: {str(e)}")
            return image
    
    def _resize_image(self, image: Image.Image) -> Image.Image:
        """Resize image to target size while maintaining aspect ratio"""
        try:
            # Calculate new size maintaining aspect ratio
            original_width, original_height = image.size
            target_width, target_height = self.target_size
            
            # Calculate scaling factor
            scale = min(target_width / original_width, target_height / original_height)
            new_width = int(original_width * scale)
            new_height = int(original_height * scale)
            
            # Resize image
            resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Create new image with target size and paste resized image
            new_image = Image.new('RGB', self.target_size, (255, 255, 255))
            paste_x = (target_width - new_width) // 2
            paste_y = (target_height - new_height) // 2
            new_image.paste(resized, (paste_x, paste_y))
            
            return new_image
            
        except Exception as e:
            logger.warning(f"Error resizing image: {str(e)}")
            return image.resize(self.target_size, Image.Resampling.LANCZOS)
    
    def _apply_cv_preprocessing(self, image: np.ndarray) -> np.ndarray:
        """Apply OpenCV preprocessing techniques"""
        try:
            # Convert to BGR for OpenCV
            if len(image.shape) == 3:
                image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            else:
                image_bgr = image
            
            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(image_bgr, (3, 3), 0)
            
            # Apply bilateral filter to preserve edges
            filtered = cv2.bilateralFilter(blurred, 9, 75, 75)
            
            # Convert back to RGB
            processed = cv2.cvtColor(filtered, cv2.COLOR_BGR2RGB)
            
            return processed
            
        except Exception as e:
            logger.warning(f"Error applying CV preprocessing: {str(e)}")
            return image
    
    def extract_text_regions(self, image: np.ndarray) -> list:
        """
        Extract regions that might contain text (prices)
        
        Args:
            image: Input image as numpy array
            
        Returns:
            List of text regions as numpy arrays
        """
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            
            # Apply threshold to get binary image
            _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Find contours
            contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            text_regions = []
            for contour in contours:
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by size (likely text regions)
                if 20 < w < 200 and 10 < h < 50:
                    region = image[y:y+h, x:x+w]
                    text_regions.append({
                        'region': region,
                        'bbox': (x, y, w, h)
                    })
            
            return text_regions
            
        except Exception as e:
            logger.error(f"Error extracting text regions: {str(e)}")
            return []
    
    def normalize_image(self, image: np.ndarray) -> np.ndarray:
        """Normalize image for AI model input"""
        try:
            # Convert to float and normalize to [0, 1]
            normalized = image.astype(np.float32) / 255.0
            
            # Add batch dimension if needed
            if len(normalized.shape) == 3:
                normalized = np.expand_dims(normalized, axis=0)
            
            return normalized
            
        except Exception as e:
            logger.error(f"Error normalizing image: {str(e)}")
            return image
    
    def get_image_info(self, image_data: bytes) -> dict:
        """Get basic information about the image"""
        try:
            pil_image = Image.open(io.BytesIO(image_data))
            
            return {
                'format': pil_image.format,
                'mode': pil_image.mode,
                'size': pil_image.size,
                'width': pil_image.width,
                'height': pil_image.height
            }
            
        except Exception as e:
            logger.error(f"Error getting image info: {str(e)}")
            return {} 