#!/bin/bash
# Run Upload Labs

# Check if pygame is installed
python3 -c "import pygame" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Pygame not installed. Installing..."
    pip install pygame
fi

# Run the game
cd "$(dirname "$0")"
python3 main.py
