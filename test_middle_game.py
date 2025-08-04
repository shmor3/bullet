#!/usr/bin/env python3
"""
Create a test chessboard with a middle game position
"""

import os
from PIL import Image, ImageDraw, ImageFont

def create_middle_game_chessboard():
    """Create a test chessboard with a middle game position"""
    print("Creating middle game test chessboard...")
    
    # Create a realistic chessboard
    img_size = 800
    board_size = 560
    margin = (img_size - board_size) // 2
    square_size = board_size // 8
    
    # Create image with neutral background
    img = Image.new('RGB', (img_size, img_size), (128, 128, 128))
    draw = ImageDraw.Draw(img)
    
    # Draw board border
    border_size = 20
    draw.rectangle([margin - border_size, margin - border_size, 
                   margin + board_size + border_size, margin + board_size + border_size], 
                  fill=(101, 67, 33), outline=(0, 0, 0), width=3)
    
    # Draw chessboard squares with high contrast
    for row in range(8):
        for col in range(8):
            x1 = margin + col * square_size
            y1 = margin + row * square_size
            x2 = x1 + square_size
            y2 = y1 + square_size
            
            if (row + col) % 2 == 1:  # Dark squares
                color = (60, 40, 20)  # Dark brown
            else:  # Light squares
                color = (240, 217, 181)  # Light cream
                
            draw.rectangle([x1, y1, x2, y2], fill=color, outline=None)
    
    # Add clear grid lines for better detection
    for i in range(9):  # 0 to 8 for 9 lines
        # Vertical lines
        x = margin + i * square_size
        draw.line([(x, margin), (x, margin + board_size)], fill=(0, 0, 0), width=2)
        # Horizontal lines
        y = margin + i * square_size
        draw.line([(margin, y), (margin + board_size, y)], fill=(0, 0, 0), width=2)
    
    # Define a middle game position (Sicilian Defense opening)
    # FEN: rnbqkb1r/pppppppp/5n2/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 1 2
    position = [
        ['r', 'n', 'b', 'q', 'k', 'b', '.', 'r'],  # Row 8 (Black back rank)
        ['p', 'p', 'p', 'p', 'p', 'p', 'p', 'p'],  # Row 7 (Black pawns)
        ['.', '.', '.', '.', '.', 'n', '.', '.'],   # Row 6 (Black knight)
        ['.', '.', '.', '.', '.', '.', '.', '.'],   # Row 5 (Empty)
        ['.', '.', '.', '.', 'P', '.', '.', '.'],   # Row 4 (White pawn)
        ['.', '.', '.', '.', '.', '.', '.', '.'],   # Row 3 (Empty)
        ['P', 'P', 'P', 'P', '.', 'P', 'P', 'P'],  # Row 2 (White pawns)
        ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R']   # Row 1 (White back rank)
    ]
    
    # Piece symbols mapping
    piece_symbols = {
        'r': '♜', 'n': '♞', 'b': '♝', 'q': '♛', 'k': '♚', 'p': '♟',
        'R': '♖', 'N': '♘', 'B': '♗', 'Q': '♕', 'K': '♔', 'P': '♙',
        '.': ''
    }
    
    try:
        piece_font = ImageFont.truetype("arial.ttf", 32)
    except:
        piece_font = ImageFont.load_default()
    
    # Draw pieces according to position
    for row in range(8):
        for col in range(8):
            piece = position[row][col]
            if piece != '.':
                symbol = piece_symbols[piece]
                x = margin + col * square_size + square_size // 2 - 15
                y = margin + row * square_size + square_size // 2 - 20
                draw.text((x, y), symbol, fill='black', font=piece_font)
    
    # Add coordinate labels
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except:
        font = ImageFont.load_default()
    
    # Files (a-h)
    for i, file_letter in enumerate('abcdefgh'):
        x = margin + i * square_size + square_size // 2 - 5
        y = margin + board_size + 5
        draw.text((x, y), file_letter, fill='black', font=font)
        
    # Ranks (1-8)
    for i, rank_number in enumerate('87654321'):  # Reversed for proper orientation
        x = margin - 20
        y = margin + i * square_size + square_size // 2 - 8
        draw.text((x, y), rank_number, fill='black', font=font)
    
    # Save test image
    test_path = os.path.join(os.path.dirname(__file__), 'test_middle_game.png')
    img.save(test_path)
    print(f"Middle game test chessboard saved to: {test_path}")
    return test_path

if __name__ == "__main__":
    create_middle_game_chessboard()
