#!/usr/bin/env python3
"""
Convert Mandarin Chinese subtitles in MP4 files to Pinyin with Dutch translations.

This script:
1. Extracts embedded subtitles from an MP4 file
2. Segments Chinese text into words
3. Converts Chinese characters to Pinyin
4. Translates each word to Dutch (displayed in light blue)
5. Creates a new MP4 file with Pinyin + Dutch subtitles

Usage:
    python convert_to_pinyin.py <input.mp4> [output.mp4] [--no-dutch]
    
If output filename is not provided, it will create <input>_pinyin.mp4
Use --no-dutch to skip Dutch translations (faster, Pinyin only)
"""

import sys
import os
import re
import subprocess
import tempfile
import json
import time
from pathlib import Path
from pypinyin import pinyin, Style
import jieba

# Try to import translation library
try:
    from deep_translator import GoogleTranslator
    TRANSLATION_AVAILABLE = True
except ImportError:
    TRANSLATION_AVAILABLE = False

# Cache file for translations to avoid repeated API calls
CACHE_FILE = Path(__file__).parent / "translation_cache.json"

# ASS subtitle header with styles
# Light blue color for Dutch: &H00FFFF00 (BGR format: cyan/light blue)
ASS_HEADER = """[Script Info]
Title: Pinyin Subtitles with Dutch Translation
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pinyin,Arial,48,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,1,2,10,10,30,1
Style: Dutch,Arial,36,&H00FFFF00,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,1,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def load_translation_cache() -> dict:
    """Load cached translations from file."""
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return {}
    return {}


def save_translation_cache(cache: dict):
    """Save translations cache to file."""
    try:
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
    except IOError as e:
        print(f"Warning: Could not save translation cache: {e}")


def translate_word_to_dutch(word: str, cache: dict) -> str:
    """Translate a Chinese word to Dutch using Google Translate."""
    if not TRANSLATION_AVAILABLE:
        return ""
    
    # Check cache first
    if word in cache:
        return cache[word]
    
    # Skip non-Chinese text
    if not re.search(r'[\u4e00-\u9fff]', word):
        return ""
    
    try:
        translator = GoogleTranslator(source='zh-CN', target='nl')
        translation = translator.translate(word)
        cache[word] = translation
        # Small delay to avoid rate limiting
        time.sleep(0.1)
        return translation
    except Exception as e:
        print(f"Warning: Could not translate '{word}': {e}")
        return ""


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


def segment_chinese_text(text: str) -> list:
    """Segment Chinese text into words using jieba."""
    # Use jieba for word segmentation
    words = list(jieba.cut(text))
    return words


def word_to_pinyin(word: str) -> str:
    """Convert a Chinese word to Pinyin."""
    if not re.search(r'[\u4e00-\u9fff]', word):
        return word
    
    py_list = pinyin(word, style=Style.TONE)
    return ''.join([p[0] for p in py_list])


def time_to_ass(time_str: str) -> str:
    """Convert SRT time format to ASS time format.
    SRT: 00:00:08,031
    ASS: 0:00:08.03
    """
    # Replace comma with dot
    time_str = time_str.replace(',', '.')
    # Remove leading zero from hours if present
    parts = time_str.split(':')
    if len(parts) == 3:
        hours = str(int(parts[0]))
        minutes = parts[1]
        seconds = parts[2][:5]  # Truncate to 2 decimal places
        return f"{hours}:{minutes}:{seconds}"
    return time_str


def convert_line_to_pinyin_dutch(text: str, cache: dict, include_dutch: bool = True) -> tuple:
    """
    Convert a line of Chinese text to Pinyin with Dutch translations.
    
    Returns:
        tuple: (pinyin_line, dutch_line)
    """
    # Check if the text contains Chinese characters
    if not re.search(r'[\u4e00-\u9fff]', text):
        return text, ""
    
    # Segment the text into words
    words = segment_chinese_text(text)
    
    pinyin_parts = []
    dutch_parts = []
    
    for word in words:
        word = word.strip()
        if not word:
            continue
            
        # Convert to pinyin
        py = word_to_pinyin(word)
        pinyin_parts.append(py)
        
        # Translate to Dutch if enabled
        if include_dutch and re.search(r'[\u4e00-\u9fff]', word):
            dutch = translate_word_to_dutch(word, cache)
            if dutch and dutch.lower() != py.lower():
                dutch_parts.append(dutch)
            else:
                dutch_parts.append("")
        else:
            dutch_parts.append("")
    
    pinyin_line = ' '.join(pinyin_parts)
    
    # Create Dutch line - only include if there are translations
    if include_dutch and any(dutch_parts):
        # Join Dutch words with spaces, skip empty ones
        dutch_line = ' '.join(d for d in dutch_parts if d)
    else:
        dutch_line = ""
    
    return pinyin_line, dutch_line


def parse_srt(content: str) -> list:
    """Parse SRT content into a list of subtitle entries."""
    entries = []
    blocks = re.split(r'\n\n+', content.strip())
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 3:
            # First line is index
            # Second line is timestamp
            timestamp_match = re.match(r'(\d{2}:\d{2}:\d{2},\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2},\d{3})', lines[1])
            if timestamp_match:
                start_time = timestamp_match.group(1)
                end_time = timestamp_match.group(2)
                # Rest is text
                text = '\n'.join(lines[2:])
                entries.append({
                    'start': start_time,
                    'end': end_time,
                    'text': text
                })
    
    return entries


def convert_srt_to_ass(input_srt: str, output_ass: str, include_dutch: bool = True) -> bool:
    """Convert Chinese subtitles in SRT file to ASS with Pinyin and colored Dutch translations."""
    try:
        # Load translation cache
        cache = load_translation_cache() if include_dutch else {}
        
        with open(input_srt, 'r', encoding='utf-8') as f:
            content = f.read()
        
        entries = parse_srt(content)
        
        ass_content = ASS_HEADER
        
        total_entries = len(entries)
        
        for i, entry in enumerate(entries):
            if include_dutch:
                print(f"  Processing subtitle {i+1}/{total_entries}: {entry['text'][:30]}...")
            
            start = time_to_ass(entry['start'])
            end = time_to_ass(entry['end'])
            
            pinyin_line, dutch_line = convert_line_to_pinyin_dutch(entry['text'], cache, include_dutch)
            
            # Add Pinyin line (white, at bottom)
            ass_content += f"Dialogue: 0,{start},{end},Pinyin,,0,0,0,,{pinyin_line}\n"
            
            # Add Dutch line (light blue, above Pinyin) if available
            if dutch_line:
                ass_content += f"Dialogue: 1,{start},{end},Dutch,,0,0,0,,{dutch_line}\n"
        
        with open(output_ass, 'w', encoding='utf-8') as f:
            f.write(ass_content)
        
        # Save translation cache
        if include_dutch:
            save_translation_cache(cache)
        
        return True
    except Exception as e:
        print(f"Error converting subtitles: {e}")
        import traceback
        traceback.print_exc()
        return False


def embed_ass_subtitles(input_mp4: str, subtitle_ass: str, output_mp4: str) -> bool:
    """Embed ASS subtitles into MP4 file by burning them into the video."""
    # For colored subtitles, we need to burn them into the video using the subtitles filter
    cmd = [
        'ffmpeg', '-y',
        '-i', input_mp4,
        '-vf', f"ass={subtitle_ass}",
        '-c:v', 'libx264',  # Re-encode video with subtitles burned in
        '-preset', 'fast',
        '-crf', '18',  # High quality
        '-c:a', 'copy',  # Copy audio
        output_mp4
    ]
    try:
        print("  Encoding video with subtitles (this may take a moment)...")
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error embedding subtitles: {result.stderr}")
            return False
        return True
    except FileNotFoundError:
        print("Error: ffmpeg not found. Please install ffmpeg.")
        return False


def process_video(input_mp4: str, output_mp4: str = None, include_dutch: bool = True) -> bool:
    """Main function to process a video file."""
    if not os.path.exists(input_mp4):
        print(f"Error: Input file '{input_mp4}' not found.")
        return False
    
    # Generate output filename if not provided
    if output_mp4 is None:
        base, ext = os.path.splitext(input_mp4)
        suffix = "_pinyin_dutch" if include_dutch else "_pinyin"
        output_mp4 = f"{base}{suffix}{ext}"
    
    print(f"Processing: {input_mp4}")
    print(f"Output will be: {output_mp4}")
    print(f"Dutch translations: {'enabled (light blue)' if include_dutch else 'disabled'}")
    
    if include_dutch and not TRANSLATION_AVAILABLE:
        print("Warning: deep-translator not installed. Run: pip install deep-translator")
        print("Continuing without Dutch translations...")
        include_dutch = False
    
    # Create temporary files for intermediate steps
    with tempfile.NamedTemporaryFile(suffix='.srt', delete=False) as tmp_original:
        original_srt = tmp_original.name
    with tempfile.NamedTemporaryFile(suffix='.ass', delete=False) as tmp_ass:
        ass_file = tmp_ass.name
    
    try:
        # Step 1: Extract subtitles
        print("\nStep 1: Extracting subtitles...")
        if not extract_subtitles(input_mp4, original_srt):
            print("Failed to extract subtitles. The video may not have embedded subtitles.")
            return False
        
        # Step 2: Convert to ASS with Pinyin and Dutch translations
        print("\nStep 2: Converting to Pinyin" + (" with Dutch translations (light blue)..." if include_dutch else "..."))
        if not convert_srt_to_ass(original_srt, ass_file, include_dutch):
            print("Failed to convert subtitles.")
            return False
        
        # Show a preview of the conversion
        print("\nPreview of converted subtitles (ASS format):")
        with open(ass_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            # Show header info and first few dialogue lines
            for line in lines:
                if line.startswith('Style:') or line.startswith('Dialogue:'):
                    print(f"  {line.rstrip()}")
                    if lines.index(line) > 25:
                        break
        print("  ...")
        
        # Step 3: Embed subtitles (burned into video for color support)
        print("\nStep 3: Embedding colored subtitles into video...")
        if not embed_ass_subtitles(input_mp4, ass_file, output_mp4):
            print("Failed to embed subtitles.")
            return False
        
        print(f"\nSuccess! Output saved to: {output_mp4}")
        print("\nSubtitle colors:")
        print("  - Pinyin: White")
        print("  - Dutch translations: Light Blue (Cyan)")
        return True
        
    finally:
        # Clean up temporary files
        for tmp_file in [original_srt, ass_file]:
            if os.path.exists(tmp_file):
                os.remove(tmp_file)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        print("\nError: Please provide an input MP4 file.")
        sys.exit(1)
    
    # Parse arguments
    args = sys.argv[1:]
    include_dutch = True
    input_mp4 = None
    output_mp4 = None
    
    for arg in args:
        if arg == '--no-dutch':
            include_dutch = False
        elif input_mp4 is None:
            input_mp4 = arg
        else:
            output_mp4 = arg
    
    if input_mp4 is None:
        print("Error: Please provide an input MP4 file.")
        sys.exit(1)
    
    success = process_video(input_mp4, output_mp4, include_dutch)
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
