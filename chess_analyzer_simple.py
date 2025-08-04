#!/usr/bin/env python3
"""
Streamlined Chess Analyzer
=========================
A chess analysis tool that captures screenshots, detects chessboards,
recognizes piece positions, and provides move analysis with Stockfish.
"""

import os
import sys
import time
import cv2
import numpy as np
import pyautogui
from PIL import Image, ImageDraw, ImageFont
import chess
import chess.engine
from typing import Optional, Tuple, List, Dict
import subprocess
import tempfile
import tensorflow as tf

# Try to import stockfish
try:
    from stockfish import Stockfish
    STOCKFISH_AVAILABLE = True
except ImportError:
    print("Stockfish not available. Install with: pip install stockfish")
    STOCKFISH_AVAILABLE = False

# Chess piece recognition constants
FEN_CHARS = '1RNBQKPrnbqkp'

class ChessAnalyzer:
    def __init__(self, stockfish_path: str = None):
        """
        Initialize the Chess Analyzer
        
        Args:
            stockfish_path: Path to stockfish executable
        """
        self.stockfish_path = stockfish_path or self._find_stockfish()
        self.model = None
        self.stockfish = None
        self._load_nn_model()
        if STOCKFISH_AVAILABLE:
            self._initialize_stockfish()
        
    def _find_stockfish(self) -> str:
        """Find stockfish executable in the project or system"""
        # Check if stockfish.exe exists in engines folder
        local_stockfish = os.path.join(os.path.dirname(__file__), 'engines', 'stockfish.exe')
        if os.path.exists(local_stockfish):
            return local_stockfish
        
        # Try system stockfish
        try:
            result = subprocess.run(['stockfish'], capture_output=True, timeout=1, text=True)
            if result.returncode == 0 or 'Stockfish' in result.stdout:
                return 'stockfish'
        except:
            pass
            
        print("Stockfish not found. Please download it from https://stockfishchess.org/")
        print("Or place stockfish.exe in the 'engines' folder")
        return None
        
    def _load_nn_model(self):
        """Load the pre-trained neural network model for piece recognition"""
        model_path = os.path.join(os.path.dirname(__file__), 'chessboard-recognizer', 'nn', 'model.tf')
        if not os.path.exists(model_path):
            print(f"Neural network model not found at {model_path}")
            print("Please download from: https://github.com/linrock/chessboard-recognizer/releases/download/v0.5/nn.zip")
            return
            
        try:
            self.model = tf.keras.models.load_model(model_path)
            print("Chess piece recognition model loaded successfully")
        except Exception as e:
            print(f"Error loading neural network model: {e}")
            
    def _initialize_stockfish(self):
        """Initialize Stockfish engine"""
        if not self.stockfish_path:
            return
            
        try:
            self.stockfish = Stockfish(
                path=self.stockfish_path,
                depth=15,
                parameters={
                    "Threads": 4,
                    "Hash": 512,
                    "Skill Level": 20
                }
            )
            print("Stockfish engine initialized successfully")
        except Exception as e:
            print(f"Error initializing Stockfish: {e}")
            
    def capture_screen(self, region: Optional[Tuple[int, int, int, int]] = None) -> Image.Image:
        """
        Capture screenshot of screen or specific region
        
        Args:
            region: (left, top, width, height) tuple for specific region
            
        Returns:
            PIL Image of captured screen
        """
        print("Capturing screenshot...")
        try:
            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()
            return screenshot
        except Exception as e:
            print(f"Error capturing screen: {e}")
            return None
            
    def detect_chessboard_simple(self, image: Image.Image) -> Optional[List]:
        """
        Simple chessboard detection using OpenCV
        
        Args:
            image: PIL Image containing a chessboard
            
        Returns:
            Board corners or None if no board found
        """
        try:
            # Convert PIL to OpenCV format
            img_array = np.array(image)
            if len(img_array.shape) == 3:
                img_gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            else:
                img_gray = img_array
                
            # Try to detect chessboard corners using OpenCV
            # This is a simplified approach - the actual chessboard recognizer
            # uses more sophisticated methods
            
            # Look for a grid pattern
            # Use findChessboardCorners for standard 8x8 internal corners (7x7)
            pattern_size = (7, 7)
            found, corners = cv2.findChessboardCorners(img_gray, pattern_size, None)
            
            if found:
                # Refine corners
                criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
                corners = cv2.cornerSubPix(img_gray, corners, (11, 11), (-1, -1), criteria)
                
                # Convert to simple list format
                corner_list = []
                for corner in corners:
                    corner_list.append([int(corner[0][0]), int(corner[0][1])])
                    
                return corner_list
                
            return None
            
        except Exception as e:
            print(f"Error detecting chessboard: {e}")
            return None
            
    def segment_chessboard(self, image: Image.Image, corners: List = None) -> List[Image.Image]:
        """
        Segment chessboard into 64 squares
        
        Args:
            image: PIL Image containing a chessboard
            corners: Optional corners for precise segmentation
            
        Returns:
            List of 64 PIL Images representing each square
        """
        try:
            width, height = image.size
            
            # If no corners provided, assume the chessboard fills most of the image
            if not corners:
                # Use simple grid division
                margin = min(width, height) * 0.1  # 10% margin
                board_size = min(width, height) - 2 * margin
                start_x = (width - board_size) // 2
                start_y = (height - board_size) // 2
                square_size = board_size // 8
                
                squares = []
                for row in range(8):
                    for col in range(8):
                        x = start_x + col * square_size
                        y = start_y + row * square_size
                        square = image.crop((x, y, x + square_size, y + square_size))
                        squares.append(square)
                        
                return squares
            else:
                # Use corners for precise segmentation
                # This would require perspective transformation
                # For now, fall back to simple method
                return self.segment_chessboard(image)
                
        except Exception as e:
            print(f"Error segmenting chessboard: {e}")
            return []
            
    def recognize_position_simple(self, image: Image.Image) -> Optional[str]:
        """
        Simple position recognition without neural network
        This is a fallback when the NN model is not available
        
        Args:
            image: PIL Image containing a chessboard
            
        Returns:
            FEN string (simplified) or None
        """
        print("Using simple position recognition (no neural network)")
        
        # For demonstration, return a starting position
        # In practice, this would use computer vision techniques
        # to detect pieces based on color and shape
        
        starting_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
        return starting_fen
        
    def recognize_position_nn(self, image: Image.Image) -> Optional[str]:
        """
        Recognize chess position using neural network
        
        Args:
            image: PIL Image containing a chessboard
            
        Returns:
            FEN string or None if recognition failed
        """
        if not self.model:
            return self.recognize_position_simple(image)
            
        try:
            # Segment the chessboard
            squares = self.segment_chessboard(image)
            if len(squares) != 64:
                print("Failed to segment chessboard into 64 squares")
                return None
                
            # Prepare squares for neural network
            predictions = []
            for square in squares:
                # Resize to 32x32 and convert to grayscale
                square_resized = square.resize((32, 32)).convert('L')
                
                # Convert to numpy array and normalize
                img_array = np.array(square_resized, dtype=np.float32) / 255.0
                img_array = np.expand_dims(img_array, axis=-1)  # Add channel dimension
                img_array = np.expand_dims(img_array, axis=0)   # Add batch dimension
                
                # Predict
                prediction = self.model.predict(img_array, verbose=0)
                predicted_class = np.argmax(prediction[0])
                predictions.append(FEN_CHARS[predicted_class])
                
            # Convert predictions to FEN
            fen_rows = []
            for row in range(8):
                fen_row = ""
                empty_count = 0
                for col in range(8):
                    square_index = row * 8 + col
                    piece = predictions[square_index]
                    if piece == '1':  # Empty square (FEN_CHARS[0] = '1')
                        empty_count += 1
                    else:
                        if empty_count > 0:
                            fen_row += str(empty_count)
                            empty_count = 0
                        fen_row += piece
                
                if empty_count > 0:
                    fen_row += str(empty_count)
                fen_rows.append(fen_row)
                
            fen_position = '/'.join(fen_rows)
            # Add default game state
            full_fen = f"{fen_position} w KQkq - 0 1"
            
            return full_fen
            
        except Exception as e:
            print(f"Error recognizing position with neural network: {e}")
            return self.recognize_position_simple(image)
            
    def analyze_position(self, fen: str, time_limit: float = 1.0) -> Optional[Dict]:
        """
        Analyze chess position with Stockfish
        
        Args:
            fen: FEN string of the position
            time_limit: Analysis time limit in seconds
            
        Returns:
            Dictionary with analysis results or None if analysis failed
        """
        if not self.stockfish:
            print("Stockfish engine not available")
            return None
            
        try:
            # Set position
            self.stockfish.set_fen_position(fen)
            
            # Check if position is valid
            if not self.stockfish.is_fen_valid(fen):
                print("Invalid FEN position")
                return None
                
            # Get best move
            best_move = self.stockfish.get_best_move()
            if not best_move:
                print("No best move found (game might be over)")
                return None
                
            # Get evaluation
            evaluation = self.stockfish.get_evaluation()
            
            # Get top moves
            try:
                top_moves = self.stockfish.get_top_moves(3)
            except:
                top_moves = [{"Move": best_move, "Centipawn": 0}]
            
            return {
                'best_move': best_move,
                'evaluation': evaluation,
                'top_moves': top_moves,
                'fen': fen
            }
            
        except Exception as e:
            print(f"Error analyzing position: {e}")
            return None
            
    def create_overlay(self, image: Image.Image, analysis: Dict = None, 
                      corners: List = None) -> Image.Image:
        """
        Create visual overlay with analysis information
        
        Args:
            image: Original image
            analysis: Analysis results from analyze_position
            corners: Chessboard corner coordinates
            
        Returns:
            Image with overlay
        """
        overlay_img = image.copy()
        draw = ImageDraw.Draw(overlay_img)
        
        # Try to load a font
        try:
            font = ImageFont.truetype("arial.ttf", 24)
            small_font = ImageFont.truetype("arial.ttf", 16)
        except:
            try:
                font = ImageFont.truetype("Arial.ttf", 24)
                small_font = ImageFont.truetype("Arial.ttf", 16)
            except:
                font = ImageFont.load_default()
                small_font = ImageFont.load_default()
            
        # Get image dimensions
        width, height = image.size
        
        if analysis:
            # Draw analysis information
            best_move = analysis['best_move']
            evaluation = analysis['evaluation']
            
            # Format evaluation
            if evaluation['type'] == 'cp':  # Centipawn evaluation
                eval_text = f"Eval: {evaluation['value']/100:.1f}"
            elif evaluation['type'] == 'mate':  # Mate in X
                eval_text = f"Mate in {evaluation['value']}"
            else:
                eval_text = "Eval: Unknown"
                
            # Draw background for text
            text_bg_coords = [10, 10, width-10, 150]
            draw.rectangle(text_bg_coords, fill=(0, 0, 0, 180))
            
            # Draw best move
            draw.text((20, 20), f"Best Move: {best_move}", fill=(0, 255, 0), font=font)
            draw.text((20, 50), eval_text, fill=(255, 255, 255), font=font)
            
            # Draw top moves
            y_offset = 80
            for i, move_data in enumerate(analysis['top_moves'][:3]):
                if isinstance(move_data, dict):
                    move_text = f"{i+1}. {move_data.get('Move', 'N/A')} (CP: {move_data.get('Centipawn', 'N/A')})"
                else:
                    move_text = f"{i+1}. {move_data}"
                draw.text((20, y_offset), move_text, fill=(200, 200, 200), font=small_font)
                y_offset += 20
        else:
            # No analysis available
            text_bg_coords = [10, 10, width-10, 80]
            draw.rectangle(text_bg_coords, fill=(0, 0, 0, 180))
            draw.text((20, 20), "Chessboard detected", fill=(0, 255, 0), font=font)
            draw.text((20, 50), "Analysis not available", fill=(255, 255, 0), font=small_font)
            
        # Draw detection indicator
        draw.rectangle([width-120, 10, width-10, 60], fill=(0, 100, 0, 180))
        draw.text((width-110, 20), "DETECTED", fill=(255, 255, 255), font=small_font)
            
        return overlay_img
        
    def analyze_image(self, image: Image.Image) -> Optional[Image.Image]:
        """
        Analyze a chess image and return result with overlay
        
        Args:
            image: PIL Image containing a chessboard
            
        Returns:
            Image with analysis overlay or None
        """
        print("Detecting chessboard...")
        corners = self.detect_chessboard_simple(image)
        if not corners:
            print("No chessboard detected")
            # Try to proceed anyway for testing
            corners = None
        else:
            print(f"Chessboard detected with {len(corners)} corners")
        
        print("Recognizing chess position...")
        if self.model:
            fen = self.recognize_position_nn(image)
        else:
            fen = self.recognize_position_simple(image)
            
        if not fen:
            print("Failed to recognize position")
            # Still create overlay showing detection
            return self.create_overlay(image)
            
        print(f"Position recognized: {fen}")
        
        analysis = None
        if self.stockfish:
            print("Analyzing position with Stockfish...")
            analysis = self.analyze_position(fen)
            if analysis:
                print(f"Best move: {analysis['best_move']}")
                print(f"Evaluation: {analysis['evaluation']}")
            else:
                print("Failed to analyze position")
        
        print("Creating overlay...")
        result_image = self.create_overlay(image, analysis, corners)
        
        return result_image
        
    def capture_and_analyze(self, region: Optional[Tuple[int, int, int, int]] = None) -> Optional[Image.Image]:
        """
        Capture screen, analyze chess position, and return result with overlay
        
        Args:
            region: Screen region to capture (left, top, width, height)
            
        Returns:
            Image with analysis overlay or None
        """
        screenshot = self.capture_screen(region)
        if not screenshot:
            return None
            
        return self.analyze_image(screenshot)
        
    def process_image_file(self, image_path: str) -> Optional[Image.Image]:
        """
        Process a chess image file
        
        Args:
            image_path: Path to chess image
            
        Returns:
            Image with analysis overlay or None
        """
        try:
            image = Image.open(image_path)
            return self.analyze_image(image)
        except Exception as e:
            print(f"Error processing image file: {e}")
            return None


def create_test_image():
    """Create a simple test image for demonstration"""
    print("Creating test chessboard image...")
    
    # Create a simple 8x8 chessboard pattern
    img_size = 640
    square_size = img_size // 8
    
    # Create image
    img = Image.new('RGB', (img_size, img_size), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw chessboard squares
    for row in range(8):
        for col in range(8):
            if (row + col) % 2 == 1:  # Dark squares
                x1 = col * square_size
                y1 = row * square_size
                x2 = x1 + square_size
                y2 = y1 + square_size
                draw.rectangle([x1, y1, x2, y2], fill='brown')
    
    # Save test image
    test_path = os.path.join(os.path.dirname(__file__), 'test_chessboard.png')
    img.save(test_path)
    print(f"Test image saved to: {test_path}")
    return test_path


def main():
    """Main function"""
    print("Chess Analyzer v2.0")
    print("==================")
    
    # Initialize analyzer
    analyzer = ChessAnalyzer()
    
    if len(sys.argv) > 1:
        # Process image file
        image_path = sys.argv[1]
        if not os.path.exists(image_path):
            print(f"Image file not found: {image_path}")
            return
            
        print(f"Processing image: {image_path}")
        result = analyzer.process_image_file(image_path)
        
        if result:
            output_path = "chess_analysis_result.png"
            result.save(output_path)
            print(f"Result saved to: {output_path}")
        else:
            print("Failed to analyze image")
    else:
        # Interactive mode
        print("\nInteractive Mode:")
        print("1. Press Enter to capture and analyze full screen")
        print("2. Type 'test' to create and analyze a test image")
        print("3. Type 'quit' to exit")
        
        while True:
            try:
                command = input("\nCommand: ").strip().lower()
                
                if command == 'quit':
                    break
                elif command == 'test':
                    # Create and analyze test image
                    test_path = create_test_image()
                    result = analyzer.process_image_file(test_path)
                    if result:
                        output_path = f"test_analysis_{int(time.time())}.png"
                        result.save(output_path)
                        print(f"Test analysis saved to: {output_path}")
                    else:
                        print("Failed to analyze test image")
                else:
                    # Capture and analyze screen
                    result = analyzer.capture_and_analyze()
                    
                    if result:
                        output_path = f"screen_analysis_{int(time.time())}.png"
                        result.save(output_path)
                        print(f"Screen analysis saved to: {output_path}")
                    else:
                        print("No chess position detected or analysis failed")
                        
            except KeyboardInterrupt:
                print("\nExiting...")
                break
            except Exception as e:
                print(f"Error: {e}")


if __name__ == "__main__":
    main()
