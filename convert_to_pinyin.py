#!/usr/bin/env python3
"""
Convert Mandarin Chinese subtitles in MP4 files to Pinyin.

This script:
1. Extracts embedded subtitles from an MP4 file
2. Converts Chinese characters to Pinyin
3. Creates a new MP4 file with Pinyin subtitles

Usage:
    python convert_to_pinyin.py <input.mp4> [output.mp4]
    
If output filename is not provided, it will create <input>_pinyin.mp4
"""

import sys
import os
import re
import subprocess
import tempfile
from pypinyin import pinyin, Style


def extract_subtitles(input_mp4: str, output_srt: str) -> bool:
    """Extract subtitles from MP4 file to SRT format."""
    cmd = [
        'ffmpeg', '-y', '-i', input_mp4,
        '-map', '0:s:0',  # First subtitle stream
        '-c:s', 'srt',
        output_srt
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error extracting subtitles: {result.stderr}")
            return False
        return True
    except FileNotFoundError:
        print("Error: ffmpeg not found. Please install ffmpeg.")
        return False


def chinese_to_pinyin(text: str) -> str:
    """Convert Chinese characters to Pinyin with tone marks."""
    # Check if the text contains Chinese characters
    if not re.search(r'[\u4e00-\u9fff]', text):
        return text
    
    result = []
    # Process character by character to preserve non-Chinese text
    i = 0
    while i < len(text):
        char = text[i]
        # Check if it's a Chinese character
        if '\u4e00' <= char <= '\u9fff':
            # Get pinyin for this character
            py = pinyin(char, style=Style.TONE)
            if py and py[0]:
                result.append(py[0][0])
            else:
                result.append(char)
        else:
            # Keep non-Chinese characters as-is
            result.append(char)
        i += 1
    
    # Join with spaces between pinyin syllables, but handle punctuation
    output = ''
    for i, item in enumerate(result):
        if i > 0:
            prev = result[i-1]
            # Add space between pinyin syllables, but not before punctuation
            if (re.match(r'[a-zA-Zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]', prev) and 
                re.match(r'[a-zA-Zāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]', item)):
                output += ' '
        output += item
    
    return output


def convert_srt_to_pinyin(input_srt: str, output_srt: str) -> bool:
    """Convert Chinese subtitles in SRT file to Pinyin."""
    try:
        with open(input_srt, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        converted_lines = []
        
        for line in lines:
            # Check if this is a subtitle text line (not index or timestamp)
            if line.strip() and not re.match(r'^\d+$', line.strip()) and not re.match(r'\d{2}:\d{2}:\d{2}', line):
                # This is subtitle text - convert to pinyin
                converted_lines.append(chinese_to_pinyin(line))
            else:
                # Keep index and timestamp lines as-is
                converted_lines.append(line)
        
        with open(output_srt, 'w', encoding='utf-8') as f:
            f.write('\n'.join(converted_lines))
        
        return True
    except Exception as e:
        print(f"Error converting subtitles: {e}")
        return False


def embed_subtitles(input_mp4: str, subtitle_srt: str, output_mp4: str) -> bool:
    """Embed SRT subtitles into MP4 file, replacing existing subtitles."""
    cmd = [
        'ffmpeg', '-y',
        '-i', input_mp4,
        '-i', subtitle_srt,
        '-map', '0:v',  # Video from input
        '-map', '0:a',  # Audio from input
        '-map', '1:0',  # Subtitles from SRT file
        '-c:v', 'copy',  # Copy video codec
        '-c:a', 'copy',  # Copy audio codec
        '-c:s', 'mov_text',  # Subtitle codec for MP4
        '-metadata:s:s:0', 'language=cmn',  # Set language to Mandarin
        output_mp4
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error embedding subtitles: {result.stderr}")
            return False
        return True
    except FileNotFoundError:
        print("Error: ffmpeg not found. Please install ffmpeg.")
        return False


def process_video(input_mp4: str, output_mp4: str = None) -> bool:
    """Main function to process a video file."""
    if not os.path.exists(input_mp4):
        print(f"Error: Input file '{input_mp4}' not found.")
        return False
    
    # Generate output filename if not provided
    if output_mp4 is None:
        base, ext = os.path.splitext(input_mp4)
        output_mp4 = f"{base}_pinyin{ext}"
    
    print(f"Processing: {input_mp4}")
    print(f"Output will be: {output_mp4}")
    
    # Create temporary files for intermediate steps
    with tempfile.NamedTemporaryFile(suffix='.srt', delete=False) as tmp_original:
        original_srt = tmp_original.name
    with tempfile.NamedTemporaryFile(suffix='.srt', delete=False) as tmp_pinyin:
        pinyin_srt = tmp_pinyin.name
    
    try:
        # Step 1: Extract subtitles
        print("Step 1: Extracting subtitles...")
        if not extract_subtitles(input_mp4, original_srt):
            print("Failed to extract subtitles. The video may not have embedded subtitles.")
            return False
        
        # Step 2: Convert to Pinyin
        print("Step 2: Converting to Pinyin...")
        if not convert_srt_to_pinyin(original_srt, pinyin_srt):
            print("Failed to convert subtitles to Pinyin.")
            return False
        
        # Show a preview of the conversion
        print("\nPreview of converted subtitles:")
        with open(pinyin_srt, 'r', encoding='utf-8') as f:
            preview_lines = f.readlines()[:20]
            for line in preview_lines:
                print(f"  {line.rstrip()}")
        print("  ...")
        
        # Step 3: Embed Pinyin subtitles
        print("\nStep 3: Embedding Pinyin subtitles into video...")
        if not embed_subtitles(input_mp4, pinyin_srt, output_mp4):
            print("Failed to embed subtitles.")
            return False
        
        print(f"\nSuccess! Output saved to: {output_mp4}")
        return True
        
    finally:
        # Clean up temporary files
        for tmp_file in [original_srt, pinyin_srt]:
            if os.path.exists(tmp_file):
                os.remove(tmp_file)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        print("\nError: Please provide an input MP4 file.")
        sys.exit(1)
    
    input_mp4 = sys.argv[1]
    output_mp4 = sys.argv[2] if len(sys.argv) > 2 else None
    
    success = process_video(input_mp4, output_mp4)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
