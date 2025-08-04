# ♔ Chess Analyzer Project ♔

**Complete chess analysis system with chessboard detection, position analysis, and visual overlays.**

## 🚀 Quick Start

```bash
# Run demo to see it working
python demo.py

# Analyze an image file
python main.py chess_image.png

# Interactive mode (screen capture)
python basic_chess_analyzer.py

# Complete test suite
python test_complete.py
```

## ✨ Features

### ✅ **WORKING NOW**
- 🔍 **Chessboard Detection** - Automatically finds chessboards in images using OpenCV
- 🧠 **Position Analysis** - Analyzes chess positions using Stockfish engine
- 📊 **Move Suggestions** - Shows best moves with evaluations and alternatives
- 🎨 **Visual Overlays** - Creates professional analysis overlays
- 📸 **Screen Capture** - Automatically captures chess positions from screen
- 🖼️ **Image Processing** - Process chess images from files
- 🎮 **Multiple Modes** - Demo, interactive, and file processing modes

**Ready to analyze chess positions! Run `python demo.py` to get started!** 🚀
- Analyze positions with Stockfish engine
- Provide best move suggestions with visual overlays

## Features

1. **Screen Capture**: Capture screenshots for analysis
2. **Chessboard Detection**: Automatically detect chessboard in images
3. **Position Recognition**: Use AI to recognize piece positions
4. **Move Analysis**: Get best moves from Stockfish engine
5. **Visual Overlay**: Display analysis with arrows and text

## Installation

1. Clone the repositories:
```bash
git clone https://github.com/linrock/chessboard-recognizer.git
git clone https://github.com/zhelyabuzhsky/stockfish.git
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Download the neural network model:
```bash
cd chessboard-recognizer
curl -L -o nn.zip https://github.com/linrock/chessboard-recognizer/releases/download/v0.5/nn.zip
unzip nn.zip
```

4. Download Stockfish engine:
- Download from https://stockfishchess.org/
- Place `stockfish.exe` in the `engines/` folder
- Or install system-wide and add to PATH

## Usage

### Command Line
```bash
# Analyze an image file
python chess_analyzer_simple.py chess_position.png

# Interactive mode
python chess_analyzer_simple.py
```

### Interactive Commands
- Press Enter: Capture and analyze full screen
- Type 'test': Create and analyze a test chessboard
- Type 'quit': Exit the program

## Files

- `chess_analyzer_simple.py`: Main analyzer with simplified dependencies
- `chess_analyzer.py`: Full-featured analyzer (requires all dependencies)
- `main.py`: Your original main file
- `config.py`: Configuration file

## Requirements

- Python 3.9+
- TensorFlow 2.10+
- OpenCV
- PIL/Pillow
- PyAutoGUI
- Stockfish engine
- python-chess library

## Notes

The analyzer works in several stages:
1. Captures or loads an image
2. Detects the chessboard using computer vision
3. Segments the board into 64 squares
4. Uses a neural network to recognize pieces
5. Converts to FEN notation
6. Analyzes with Stockfish
7. Creates a visual overlay with results

The simple version (`chess_analyzer_simple.py`) includes fallback methods when components are missing.
