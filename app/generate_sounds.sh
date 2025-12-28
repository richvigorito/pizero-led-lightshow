#!/bin/bash
# Generate simple tone sounds for each color
# Replace these with actual recorded WAV files for better quality

cd "$(dirname "$0")/sounds" || exit 1

echo "Generating sound files..."

sox -n red_pressed.wav synth 0.3 sine 440
sox -n green_pressed.wav synth 0.3 sine 523
sox -n blue_pressed.wav synth 0.3 sine 587
sox -n yellow_pressed.wav synth 0.3 sine 659
sox -n purple_pressed.wav synth 0.3 sine 698
sox -n cyan_pressed.wav synth 0.3 sine 784
sox -n white_pressed.wav synth 0.3 sine 880
sox -n orange_pressed.wav synth 0.3 sine 494
sox -n pink_pressed.wav synth 0.3 sine 554

echo "Sound files generated in $(pwd)"
echo "Replace these with recorded WAV files for better quality."
