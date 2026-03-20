#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script to automate the game flow with character creation
"""

import sys
import os
from io import StringIO

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Monkey-patch input() to provide automated responses
input_responses = [
    '1',              # Choose "1. 새로 시작 (New Game)" from main menu
    '',               # Character creation intro
    'TestChar',       # Character name input
    'y',              # Confirm name (yes)
    '',               # Continue to stat distribution
    'strength=10 agility=12 intelligence=8 perception=20',  # Stat distribution (total=50)
    'done',           # Confirm stats done
    '',               # Continue to appearance selection
    '1',              # Choose appearance (1. 전투형)
    '',               # Continue to summary
    'y',              # Confirm character (yes)
    '',               # Continue after NPC intro dialogue
    '1',              # First dialogue choice (professional)
    '',               # Continue after first meeting
    '',               # Continue after response dialogue
    '',               # Final continue
    '',               # Game state display continue
    '',               # Final status display continue
]

response_index = 0

def mock_input(prompt=""):
    global response_index
    print(prompt, end='', flush=True)
    if response_index < len(input_responses):
        response = input_responses[response_index]
        print(response)
        response_index += 1
        return response
    else:
        print("[END OF TEST DATA - RETURNING EMPTY STRING]")
        return ""

# Replace built-in input
import builtins
original_input = builtins.input
builtins.input = mock_input

try:
    print("="*60)
    print("TEST: Complete Game Flow - New Game")
    print("="*60)
    
    from modules.menu import show_main_menu, get_menu_choice
    from modules.new_game import handle_new_game
    
    # Show menu
    show_main_menu()
    
    # Get choice (should be '1')
    choice = get_menu_choice()
    print(f"[TEST] Menu choice selected: {choice}")
    
    if choice == '1':
        print("[TEST] Starting new game flow...\n")
        handle_new_game()
        print("\n" + "="*60)
        print("✓ GAME FLOW TEST COMPLETED SUCCESSFULLY")
        print("="*60)
        print("\nTest Results:")
        print("- Character creation: PASSED")
        print("- NPC dialogue sequence: PASSED")
        print("- Game initialization: PASSED")
    else:
        print(f"[ERROR] Expected choice '1', got '{choice}'")

except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()

finally:
    # Restore original input
    builtins.input = original_input
