#!/usr/bin/env python3
"""
Chess Analyzer Configuration
============================
Configuration settings for the chess analysis system.
"""

import os

# Engine Configuration
STOCKFISH_PATH = os.path.join(os.path.dirname(__file__), 'engines', 'stockfish.exe')
STOCKFISH_DEPTH = 15
STOCKFISH_THREADS = 4
STOCKFISH_HASH = 512
STOCKFISH_SKILL_LEVEL = 20

# Neural Network Configuration
NN_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'chessboard-recognizer', 'nn', 'model.tf')
USE_NEURAL_NETWORK = True
FALLBACK_TO_SIMPLE_RECOGNITION = True

# Image Processing Configuration
CHESSBOARD_SIZE = 640
SQUARE_SIZE = 80
USE_GRAYSCALE = True
DETECTION_CONFIDENCE_THRESHOLD = 0.7

# Output Configuration
OUTPUT_DIRECTORY = "output"
SAVE_INTERMEDIATE_IMAGES = False
OVERLAY_FONT_SIZE = 24
OVERLAY_SMALL_FONT_SIZE = 16

# Screen Capture Configuration
CAPTURE_DELAY = 3  # seconds
DEFAULT_REGION = None  # None for full screen

# Analysis Configuration
ANALYSIS_TIME_LIMIT = 1.0  # seconds
TOP_MOVES_COUNT = 3
SHOW_EVALUATION = True
SHOW_CONFIDENCE = True

# Colors for overlay (RGB)
COLORS = {
    'background': (0, 0, 0, 200),
    'border': (0, 255, 0),
    'best_move': (255, 255, 0),
    'evaluation': (255, 255, 255),
    'good_eval': (0, 255, 0),
    'bad_eval': (255, 100, 100),
    'mate': (255, 255, 0),
    'status_analyzed': (0, 255, 0),
    'status_demo': (0, 150, 255),
    'status_scanning': (255, 255, 0),
    'move_arrow': (0, 255, 255),
}

# Demo positions (FEN notation)
DEMO_POSITIONS = [
    "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",  # Starting position
    "r1bqkb1r/pppp1ppp/2n2n2/1B2p3/4P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4",  # Italian Game
    "rnbqk2r/ppppbppp/5n2/4p3/2B1P3/3P1N2/PPP2PPP/RNBQK2R w KQkq - 4 4",  # Ruy Lopez
    "r2qkb1r/ppp2ppp/2n1bn2/2bpp3/2B1P3/3P1N2/PPP2PPP/RNBQK2R w KQkq - 4 5",  # Spanish Opening
]

# Piece Recognition Configuration
FEN_CHARS = '1RNBQKPrnbqkp'  # Empty, White pieces, Black pieces

# Validation
def validate_config():
    """Validate configuration settings"""
    issues = []
    
    if not os.path.exists(os.path.dirname(STOCKFISH_PATH)):
        issues.append(f"Stockfish directory not found: {os.path.dirname(STOCKFISH_PATH)}")
    
    if USE_NEURAL_NETWORK and not os.path.exists(os.path.dirname(NN_MODEL_PATH)):
        issues.append(f"Neural network directory not found: {os.path.dirname(NN_MODEL_PATH)}")
    
    if STOCKFISH_DEPTH < 1 or STOCKFISH_DEPTH > 30:
        issues.append(f"Stockfish depth should be between 1-30, got: {STOCKFISH_DEPTH}")
    
    return issues

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIRECTORY, exist_ok=True)

if __name__ == "__main__":
    print("Chess Analyzer Configuration")
    print("===========================")
    print(f"Stockfish Path: {STOCKFISH_PATH}")
    print(f"Neural Network Path: {NN_MODEL_PATH}")
    print(f"Output Directory: {OUTPUT_DIRECTORY}")
    
    issues = validate_config()
    if issues:
        print("\nConfiguration Issues:")
        for issue in issues:
            print(f"  ⚠️  {issue}")
    else:
        print("\n✅ Configuration is valid")