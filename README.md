# Pinyin Subtitles Converter

A tool to convert Mandarin Chinese subtitles embedded in MP4 video files to Pinyin (romanized Chinese with tone marks) with word-by-word Dutch translations in color.

## What This Repository Does

This tool is designed for Dutch speakers learning Mandarin Chinese. It:

1. **Extracts** embedded Chinese subtitles from MP4 video files
2. **Segments** Chinese text into individual words
3. **Converts** the Chinese characters to Pinyin with proper tone marks
4. **Translates** each word individually to Dutch
5. **Creates** a new MP4 file with colored subtitles burned in:
   - **Pinyin** in **white** (bottom)
   - **Dutch translations** in **light blue/cyan** (above Pinyin)

## Example

**Before (Chinese characters):**
```
他像绵羊被人牵去宰杀
```

**After (Pinyin with Dutch translations):**
```
tā xiàng miányáng bèi rén qiān qù zǎishā     ← White
Hij afbeelding schaap dekbed mensen...        ← Light Blue
```

Each word is translated individually, making it easier to learn vocabulary while watching videos.

## Requirements

### System Requirements
- **Python 3.6+** - For running the conversion script
- **ffmpeg** - For extracting and embedding subtitles in video files
- **Internet connection** - For Dutch translations (uses Google Translate)

### Installing ffmpeg

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS (with Homebrew):**
```bash
brew install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to your PATH.

## Installation

1. Clone or download this repository:
   ```bash
   git clone <repository-url>
   cd pinyin_subtitles
   ```

2. The Python virtual environment and dependencies will be set up automatically on first run.

   Or set up manually:
   ```bash
   python3 -m venv venv
   ./venv/bin/pip install -r requirements.txt
   ```

## Usage

### Quick Start (Recommended)

Use the convenience shell script:

```bash
# Convert with Pinyin + Dutch translations (default)
./run_convert.sh your_video.mp4

# Specify a custom output filename
./run_convert.sh your_video.mp4 my_output.mp4

# Pinyin only (no Dutch translations - faster)
./run_convert.sh your_video.mp4 --no-dutch
```

### Using Python Directly

```bash
# Activate the virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run with Dutch translations (default)
python convert_to_pinyin.py your_video.mp4

# Run without Dutch translations (faster)
python convert_to_pinyin.py your_video.mp4 --no-dutch

# Custom output name
python convert_to_pinyin.py your_video.mp4 output.mp4
```

### Command Line Options

| Option | Description |
|--------|-------------|
| `<input.mp4>` | Input video file with Chinese subtitles (required) |
| `[output.mp4]` | Output filename (optional, defaults to `<input>_pinyin_dutch.mp4`) |
| `--no-dutch` | Skip Dutch translations, output Pinyin only (faster) |

## How It Works

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Input MP4     │     │   Extract SRT   │     │  Segment into   │
│  with Chinese   │ ──► │   Subtitles     │ ──► │     Words       │
│   Subtitles     │     │   (ffmpeg)      │     │    (jieba)      │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  Convert to     │     │  Translate to   │     │  Word-by-word   │
│    Pinyin       │ ◄── │     Dutch       │ ◄── │   Processing    │
│  (pypinyin)     │     │(Google Translate)│    │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │
        ▼
┌─────────────────┐     ┌─────────────────┐
│   Output MP4    │     │  Embed Pinyin   │
│  with Pinyin +  │ ◄── │  + Dutch Subs   │
│ Dutch Subtitles │     │   (ffmpeg)      │
└─────────────────┘     └─────────────────┘
```

1. **Extraction**: Uses ffmpeg to extract the embedded subtitle stream from the MP4 file into SRT format
2. **Segmentation**: Uses `jieba` library to segment Chinese sentences into individual words
3. **Pinyin Conversion**: Uses `pypinyin` library to convert each Chinese word to Pinyin with tone marks
4. **Translation**: Uses Google Translate (via `deep-translator`) to translate each word to Dutch
5. **Caching**: Translations are cached locally to avoid repeated API calls
6. **Embedding**: Uses ffmpeg to create a new MP4 file with the new subtitles

## Translation Cache

The script caches translations in `translation_cache.json` to:
- Speed up processing of videos with repeated vocabulary
- Reduce API calls to Google Translate
- Allow offline processing of previously translated words

## Project Structure

```
pinyin_subtitles/
├── convert_to_pinyin.py     # Main Python conversion script
├── run_convert.sh           # Convenience shell script wrapper
├── requirements.txt         # Python dependencies
├── README.md                # This documentation file
├── translation_cache.json   # Cached Dutch translations (auto-created)
├── venv/                    # Python virtual environment (auto-created)
└── *.mp4                    # Your video files
```

## Supported Formats

- **Input**: MP4 files with embedded subtitle streams (mov_text/tx3g format)
- **Output**: MP4 files with Pinyin + Dutch subtitles in the same format
- **Subtitle Languages**: Mandarin Chinese (simplified and traditional characters)
- **Translation Target**: Dutch (Nederlands)

## Troubleshooting

### "ffmpeg not found"
Make sure ffmpeg is installed and available in your PATH. Run `ffmpeg -version` to verify.

### "Failed to extract subtitles"
The video file may not have embedded subtitles. Check with:
```bash
ffprobe -v quiet -print_format json -show_streams your_video.mp4 | grep subtitle
```

### Permission denied on run_convert.sh
Make the script executable:
```bash
chmod +x run_convert.sh
```

### Virtual environment issues
Remove and recreate the virtual environment:
```bash
rm -rf venv
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
```

### Translation errors
- Check your internet connection
- Google Translate may rate-limit requests; the script includes delays to mitigate this
- Use `--no-dutch` flag to skip translations if issues persist

## Dependencies

- **[pypinyin](https://github.com/mozillazg/python-pinyin)** - Python library for converting Chinese characters to Pinyin
- **[jieba](https://github.com/fxsjy/jieba)** - Chinese text segmentation library
- **[deep-translator](https://github.com/nidhaloff/deep-translator)** - Translation library using Google Translate
- **[ffmpeg](https://ffmpeg.org/)** - Multimedia framework for handling video/audio/subtitle streams

## License

This project is provided as-is for educational purposes.

## Contributing

Feel free to submit issues or pull requests to improve the converter.
