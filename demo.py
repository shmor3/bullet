#!/usr/bin/env python3
"""
Demo Chess Analyzer
===================
Simple demonstration of the chess analysis capabilities.
"""

import os
import sys
sys.path.append(os.path.dirname(__file__))

from basic_chess_analyzer import BasicChessAnalyzer, create_test_chessboard

def demo():
    print("Chess Analyzer Demo")
    print("==================")
    
    # Create analyzer
    analyzer = BasicChessAnalyzer()
    
    # Create test chessboard
    print("1. Creating test chessboard...")
    test_path = create_test_chessboard()
    print(f"   ✓ Test chessboard created: {test_path}")
    
    # Analyze the test image
    print("2. Analyzing chessboard...")
    result = analyzer.process_image_file(test_path)
    
    if result:
        output_path = "demo_analysis_result.png"
        result.save(output_path)
        print(f"   ✓ Analysis complete: {output_path}")
    else:
        print("   ✗ Analysis failed")
    
    print("\nDemo complete!")
    print("Files created:")
    print(f"  - {test_path} (test chessboard)")
    if result:
        print(f"  - {output_path} (analysis result)")

if __name__ == "__main__":
    demo()
