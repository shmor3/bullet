#!/usr/bin/env python3
"""
Chess Analyzer - Main Entry Point
=================================
Integrated chess analysis system with chessboard detection,
piece recognition, and move analysis.
"""

import os
import sys
from basic_chess_analyzer import BasicChessAnalyzer, create_test_chessboard

def main():
    print("♔ Chess Analyzer v1.0 ♔")
    print("========================")
    
    # Check if this is a demo run
    if len(sys.argv) > 1 and sys.argv[1].lower() in ['demo', 'test']:
        print("Running demo mode...")
        test_path = create_test_chessboard()
        analyzer = BasicChessAnalyzer()
        result = analyzer.process_image_file(test_path)
        
        if result:
            output_path = "main_demo_result.png"
            result.save(output_path)
            print(f"Demo result saved to: {output_path}")
        return
    
    # Initialize the analyzer
    analyzer = BasicChessAnalyzer()
    
    if not analyzer.stockfish:
        print("⚠️  Warning: Stockfish not available")
        print("Download from: https://stockfishchess.org/")
        print("Place stockfish.exe in the 'engines' folder")
        print()
    
    print("Available commands:")
    print("  main.py demo     - Run demonstration")
    print("  main.py <image>  - Analyze image file")
    print("  main.py          - Interactive mode")
    print()
    
    if len(sys.argv) > 1:
        # Process image file
        image_path = sys.argv[1]
        if os.path.exists(image_path):
            print(f"Analyzing image: {image_path}")
            result = analyzer.process_image_file(image_path)
            if result:
                output_path = f"analysis_{os.path.basename(image_path)}"
                result.save(output_path)
                print(f"Analysis saved to: {output_path}")
            else:
                print("Analysis failed")
        else:
            print(f"Image file not found: {image_path}")
    else:
        # Interactive mode - simplified
        print("Press Enter to capture screen or Ctrl+C to exit...")
        try:
            input()
            print("Capturing screen in 3 seconds...")
            import time
            time.sleep(3)
            
            result = analyzer.capture_and_analyze()
            if result:
                import time
                output_path = f"screen_capture_{int(time.time())}.png"
                result.save(output_path)
                print(f"Screen analysis saved to: {output_path}")
            else:
                print("Screen capture failed")
                
        except KeyboardInterrupt:
            print("\nExiting...")

if __name__ == "__main__":
    main()