# Pinyin Subtitles Converter

A tool to convert Mandarin Chinese subtitles embedded in MP4 video files to Pinyin (romanized Chinese with tone marks).

## What This Repository Does

This tool solves a common problem for Chinese language learners: watching videos with Chinese subtitles can be challenging if you can't read Chinese characters yet. This converter:

1. **Extracts** embedded Chinese subtitles from MP4 video files
2. **Converts** the Chinese characters to Pinyin with proper tone marks (e.g., `你好` → `nǐ hǎo`)
3. **Creates** a new MP4 file with the Pinyin subtitles embedded

The original video and audio quality is preserved - only the subtitle track is replaced.

## Example

**Before (Chinese characters):**
```
他像绵羊被人牵去宰杀
他一直不开口
```

**After (Pinyin with tone marks):**
```
tā xiàng mián yáng bèi rén qiān qù zǎi shā
tā yī zhí bù kāi kǒu
```

## Requirements

### System Requirements
- **Python 3.6+** - For running the conversion script
- **ffmpeg** - For extracting and embedding subtitles in video files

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
# Convert a video - output will be named <input>_pinyin.mp4
./run_convert.sh your_video.mp4

# Specify a custom output filename
./run_convert.sh your_video.mp4 my_output.mp4
```

### Using Python Directly

```bash
# Activate the virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run the converter
python convert_to_pinyin.py your_video.mp4

# Or with custom output name
python convert_to_pinyin.py your_video.mp4 output.mp4
```

### Command Line Help

```bash
./venv/bin/python convert_to_pinyin.py --help
```

## How It Works

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Input MP4     │     │   Extract SRT   │     │  Convert to     │
│  with Chinese   │ ──► │   Subtitles     │ ──► │    Pinyin       │
│   Subtitles     │     │   (ffmpeg)      │     │  (pypinyin)     │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Output MP4    │     │  Embed Pinyin   │     │  Pinyin SRT     │
│  with Pinyin    │ ◄── │   Subtitles     │ ◄── │   Subtitles     │
│   Subtitles     │     │   (ffmpeg)      │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
```

1. **Extraction**: Uses ffmpeg to extract the embedded subtitle stream from the MP4 file into SRT format
2. **Conversion**: Uses the `pypinyin` library to convert each Chinese character to its Pinyin representation with tone marks
3. **Embedding**: Uses ffmpeg to create a new MP4 file with the Pinyin subtitles, copying the video and audio streams without re-encoding

## Project Structure

```
pinyin_subtitles/
├── convert_to_pinyin.py   # Main Python conversion script
├── run_convert.sh         # Convenience shell script wrapper
├── requirements.txt       # Python dependencies (pypinyin)
├── README.md              # This documentation file
├── venv/                  # Python virtual environment (auto-created)
└── *.mp4                  # Your video files
```

## Supported Formats

- **Input**: MP4 files with embedded subtitle streams (mov_text/tx3g format)
- **Output**: MP4 files with Pinyin subtitles in the same format
- **Subtitle Languages**: Mandarin Chinese (simplified and traditional characters)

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

## Dependencies

- **[pypinyin](https://github.com/mozillazg/python-pinyin)** - Python library for converting Chinese characters to Pinyin
- **[ffmpeg](https://ffmpeg.org/)** - Multimedia framework for handling video/audio/subtitle streams

## License

This project is provided as-is for educational purposes.

## Contributing

Feel free to submit issues or pull requests to improve the converter.
