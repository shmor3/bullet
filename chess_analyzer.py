#!/usr/bin/env python3
"""
Chess Analyzer
==============
A comprehensive chess analysis tool that:
1. Detects chessboards on screen or from images
2. Recognizes piece positions using neural networks
3. Analyzes positions with Stockfish engine
4. Provides best move suggestions with visual overlays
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

# Add chessboard recognizer to path
chessboard_path = os.path.join(os.path.dirname(__file__), 'chessboard-recognizer')
sys.path.insert(0, chessboard_path)

from stockfish import Stockfish

# Import chessboard recognizer components
try:
    from recognize import _chessboard_tiles_img_data
    from chessboard_finder import get_chessboard_corners
    from chessboard_image import get_chessboard_tiles
    from constants import NN_MODEL_PATH, FEN_CHARS
except ImportError as e:
    print(f"Warning: Could not import chessboard recognizer components: {e}")
    print("Make sure the chessboard-recognizer repository is properly set up")

import tensorflow as tf

class ChessAnalyzer:
    def __init__(self, stockfish_path: str = None):
        """
        Initialize the Chess Analyzer
        
        Args:
            stockfish_path: Path to stockfish executable (if None, uses system stockfish)
        """
        self.stockfish_path = stockfish_path or self._find_stockfish()
        self.model = None
        self.stockfish = None
        self._load_nn_model()
        self._initialize_stockfish()
        
    def _find_stockfish(self) -> str:
        """Find stockfish executable in the project or system"""
        # Check if stockfish.exe exists in engines folder
        local_stockfish = os.path.join(os.path.dirname(__file__), 'engines', 'stockfish.exe')
        if os.path.exists(local_stockfish):
            return local_stockfish
        
        # Try system stockfish
        try:
            subprocess.run(['stockfish'], capture_output=True, timeout=1)
            return 'stockfish'
        except:
            pass
            
        # Download stockfish if not found
        print("Stockfish not found. Please download it from https://stockfishchess.org/")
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
        if region:
            screenshot = pyautogui.screenshot(region=region)
        else:
            screenshot = pyautogui.screenshot()
        return screenshot
        
    def detect_chessboard(self, image: Image.Image) -> Optional[Tuple[List, float]]:
        """
        Detect chessboard corners in an image
        
        Args:
            image: PIL Image containing a chessboard
            
        Returns:
            Tuple of (corners, confidence) or None if no board found
        """
        # Save image temporarily for processing
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
            image.save(tmp_file.name)
            temp_path = tmp_file.name
            
        try:
            corners = get_chessboard_corners(temp_path)
            if corners is not None:
                return corners, 1.0  # Basic confidence
            return None
        except Exception as e:
            print(f"Error detecting chessboard: {e}")
            return None
        finally:
            os.unlink(temp_path)
            
    def recognize_position(self, image: Image.Image) -> Optional[str]:
        """
        Recognize chess piece positions and return FEN notation
        
        Args:
            image: PIL Image containing a chessboard
            
        Returns:
            FEN string of the position or None if recognition failed
        """
        if not self.model:
            print("Neural network model not loaded")
            return None
            
        # Save image temporarily for processing
        with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp_file:
            image.save(tmp_file.name)
            temp_path = tmp_file.name
            
        try:
            # Get chessboard tiles
            img_data_list = _chessboard_tiles_img_data(temp_path)
            
            # Predict pieces for each square
            predictions = []
            for img_data in img_data_list:
                img_array = tf.expand_dims(img_data, 0)
                prediction = self.model.predict(img_array, verbose=0)
                predicted_class = tf.argmax(prediction[0]).numpy()
                predictions.append(FEN_CHARS[predicted_class])
                
            # Convert predictions to FEN
            fen_rows = []
            for row in range(8):
                fen_row = ""
                empty_count = 0
                for col in range(8):
                    square_index = row * 8 + col
                    piece = predictions[square_index]
                    if piece == '.':  # Empty square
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
            # Add default game state (active color, castling, en passant, halfmove, fullmove)
            full_fen = f"{fen_position} w - - 0 1"
            
            return full_fen
            
        except Exception as e:
            print(f"Error recognizing position: {e}")
            return None
        finally:
            os.unlink(temp_path)
            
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
            print("Stockfish engine not initialized")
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
                print("No best move found")
                return None
                
            # Get evaluation
            evaluation = self.stockfish.get_evaluation()
            
            # Get top moves
            top_moves = self.stockfish.get_top_moves(3)
            
            return {
                'best_move': best_move,
                'evaluation': evaluation,
                'top_moves': top_moves,
                'fen': fen
            }
            
        except Exception as e:
            print(f"Error analyzing position: {e}")
            return None
            
    def create_overlay(self, image: Image.Image, analysis: Dict, 
                      board_corners: List = None) -> Image.Image:
        """
        Create visual overlay with best move and analysis
        
        Args:
            image: Original image
            analysis: Analysis results from analyze_position
            board_corners: Chessboard corner coordinates
            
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
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
            
        # Get image dimensions
        width, height = image.size
        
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
        text_bg_coords = [10, 10, width-10, 120]
        draw.rectangle(text_bg_coords, fill=(0, 0, 0, 180))
        
        # Draw best move
        draw.text((20, 20), f"Best Move: {best_move}", fill=(255, 255, 255), font=font)
        draw.text((20, 50), eval_text, fill=(255, 255, 255), font=font)
        
        # Draw top moves
        y_offset = 80
        for i, move_data in enumerate(analysis['top_moves'][:3]):
            move_text = f"{i+1}. {move_data['Move']} (CP: {move_data['Centipawn']})"
            draw.text((20, y_offset), move_text, fill=(200, 200, 200), font=small_font)
            y_offset += 20
            
        # Draw move arrow on board if corners are available
        if board_corners and len(board_corners) >= 4:
            self._draw_move_arrow(draw, best_move, board_corners)
            
        return overlay_img
        
    def _draw_move_arrow(self, draw: ImageDraw.Draw, move: str, corners: List):
        """
        Draw arrow for best move on the chessboard
        
        Args:
            draw: ImageDraw object
            move: Move in UCI notation (e.g., 'e2e4')
            corners: Chessboard corner coordinates
        """
        try:
            if len(move) < 4:
                return
                
            from_square = move[:2]
            to_square = move[2:4]
            
            # Convert square names to coordinates
            from_coords = self._square_to_coords(from_square, corners)
            to_coords = self._square_to_coords(to_square, corners)
            
            if from_coords and to_coords:
                # Draw arrow
                draw.line([from_coords, to_coords], fill=(0, 255, 0), width=8)
                
                # Draw arrowhead
                self._draw_arrowhead(draw, from_coords, to_coords, (0, 255, 0))
                
        except Exception as e:
            print(f"Error drawing move arrow: {e}")
            
    def _square_to_coords(self, square: str, corners: List) -> Optional[Tuple[int, int]]:
        """
        Convert chess square notation to pixel coordinates
        
        Args:
            square: Square in algebraic notation (e.g., 'e4')
            corners: Chessboard corner coordinates
            
        Returns:
            (x, y) pixel coordinates or None
        """
        try:
            file = ord(square[0]) - ord('a')  # 0-7
            rank = int(square[1]) - 1  # 0-7
            
            # Assume standard board orientation (white on bottom)
            # This is a simplified calculation - in practice, you'd need
            # more sophisticated corner detection and perspective correction
            if len(corners) >= 4:
                # Use the four corners to calculate square positions
                # This is a basic approximation
                x = corners[0][0] + (corners[1][0] - corners[0][0]) * (file + 0.5) / 8
                y = corners[0][1] + (corners[3][1] - corners[0][1]) * (7 - rank + 0.5) / 8
                return (int(x), int(y))
                
        except Exception as e:
            print(f"Error converting square to coordinates: {e}")
            
        return None
        
    def _draw_arrowhead(self, draw: ImageDraw.Draw, start: Tuple[int, int], 
                       end: Tuple[int, int], color: Tuple[int, int, int]):
        """Draw arrowhead at the end of a line"""
        import math
        
        # Calculate angle
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        angle = math.atan2(dy, dx)
        
        # Arrowhead parameters
        head_length = 20
        head_angle = math.pi / 6  # 30 degrees
        
        # Calculate arrowhead points
        x1 = end[0] - head_length * math.cos(angle - head_angle)
        y1 = end[1] - head_length * math.sin(angle - head_angle)
        x2 = end[0] - head_length * math.cos(angle + head_angle)
        y2 = end[1] - head_length * math.sin(angle + head_angle)
        
        # Draw arrowhead
        draw.polygon([end, (int(x1), int(y1)), (int(x2), int(y2))], fill=color)
        
    def process_image(self, image_path: str) -> Optional[Image.Image]:
        """
        Process a chess image: detect board, recognize position, analyze, and create overlay
        
        Args:
            image_path: Path to chess image
            
        Returns:
            Image with analysis overlay or None
        """
        try:
            image = Image.open(image_path)
            return self.analyze_image(image)
        except Exception as e:
            print(f"Error processing image: {e}")
            return None
            
    def analyze_image(self, image: Image.Image) -> Optional[Image.Image]:
        """
        Analyze a chess image and return result with overlay
        
        Args:
            image: PIL Image containing a chessboard
            
        Returns:
            Image with analysis overlay or None
        """
        print("Detecting chessboard...")
        board_detection = self.detect_chessboard(image)
        if not board_detection:
            print("No chessboard detected")
            return None
            
        corners, confidence = board_detection
        print(f"Chessboard detected with confidence: {confidence}")
        
        print("Recognizing chess position...")
        fen = self.recognize_position(image)
        if not fen:
            print("Failed to recognize position")
            return None
            
        print(f"Position recognized: {fen}")
        
        print("Analyzing position with Stockfish...")
        analysis = self.analyze_position(fen)
        if not analysis:
            print("Failed to analyze position")
            return None
            
        print(f"Best move: {analysis['best_move']}")
        print(f"Evaluation: {analysis['evaluation']}")
        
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
        print("Capturing screen...")
        screenshot = self.capture_screen(region)
        
        return self.analyze_image(screenshot)


def main():
    """Main function to demonstrate the chess analyzer"""
    print("Chess Analyzer v1.0")
    print("==================")
    
    # Initialize analyzer
    analyzer = ChessAnalyzer()
    
    if len(sys.argv) > 1:
        # Process image file
        image_path = sys.argv[1]
        print(f"Processing image: {image_path}")
        
        result = analyzer.process_image(image_path)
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
        print("2. Type 'region' to capture a specific region")
        print("3. Type 'quit' to exit")
        
        while True:
            command = input("\nCommand: ").strip().lower()
            
            if command == 'quit':
                break
            elif command == 'region':
                print("Click and drag to select region...")
                # This would require a GUI for region selection
                # For now, use full screen
                result = analyzer.capture_and_analyze()
            else:
                result = analyzer.capture_and_analyze()
                
            if result:
                output_path = f"chess_analysis_{int(time.time())}.png"
                result.save(output_path)
                print(f"Analysis saved to: {output_path}")
            else:
                print("No chess position detected or analysis failed")


if __name__ == "__main__":
    main()
