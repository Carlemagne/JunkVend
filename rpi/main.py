#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# =============================================================================
# main.py -- JunkVend Application Entry Point
# =============================================================================
# Run this file to start the JunkVend machine:
#   python main.py
#
# The machine will:
#   1. Initialize all hardware (or mocks in development mode)
#   2. Connect to Supabase cloud database
#   3. Start the main state machine event loop
#   4. Run indefinitely until Ctrl+C
# =============================================================================

import sys
import os

# Fix Windows console Unicode encoding
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# Ensure we can import from rpi/ subdirectories
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import USE_MOCK_HARDWARE
from state_machine import JunkVendMachine


def main():
    print("\n" + "=" * 52)
    print("  JunkVend -- Smart Reverse Vending Machine")
    print("  MATA Compound, Barangay Culiat, QC")
    print("=" * 52)

    mode = "MOCK (Development)" if USE_MOCK_HARDWARE else "REAL HARDWARE (Production)"
    print(f"  Mode: {mode}")
    print("=" * 52 + "\n")

    # Initialize and start the machine
    machine = JunkVendMachine()
    machine.run()


if __name__ == "__main__":
    main()
