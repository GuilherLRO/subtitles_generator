# subtitles-generator

Generate SRT subtitle files from any video or audio file, locally, using [faster-whisper](https://github.com/SYSTRAN/faster-whisper).

Transcription runs entirely on your machine — no API keys or internet connection required after the model is downloaded on first use.

## Requirements

- Python 3.12+
- [uv](https://docs.astral.sh/uv/)

## Setup

```bash
git clone <repo-url>
cd subtitles_generator
uv sync
```

## Usage

### Command line

```bash
# Transcribe in the original spoken language
uv run python main.py /path/to/video.mp4

# Translate to English
uv run python main.py /path/to/video.mp4 --translate
# or
uv run python main.py /path/to/video.mp4 -t
```

The generated `.srt` file is saved in the same directory as the input file, with the same base name.

```
 Transcribing  video.mp4  (translate → English)

  Loading model…
  Model loaded. Starting transcription…

     #   1  00:00:01,000 → 00:00:04,200  The forest spirit walks…  (3.2s)
     #   2  00:00:04,200 → 00:00:07,100  Ashitaka, be careful…  (5.8s)
     ...

 Done  1247 segments  —  Subtitles saved to  video.srt  (142.3s)
```

### As a library

```python
from subtitles_generator import generate_subtitles

# Keep original language
srt_path = generate_subtitles("/path/to/video.mp4")

# Translate to English
srt_path = generate_subtitles("/path/to/video.mp4", translate_to_english=True)

print(srt_path)  # /path/to/video.srt
```

## How it works

1. The audio track is decoded by `faster-whisper` using `av`.
2. OpenAI's Whisper `base` model runs locally via CTranslate2.
3. Segments are streamed and written to an SRT file as they are produced.
4. If `--translate` is set, Whisper's built-in translation task is used to output English regardless of the source language.

## Model

The `base` Whisper model is used by default. It offers a good balance between speed and accuracy. The model weights are downloaded automatically from Hugging Face on first run and cached locally.

| Model  | Parameters | Relative speed |
|--------|-----------|----------------|
| tiny   | 39 M      | fastest        |
| base   | 74 M      | fast           |
| small  | 244 M     | moderate       |
| medium | 769 M     | slow           |
| large  | 1550 M    | slowest        |

To use a different model, change `WhisperModel("base")` in `subtitles_generator.py`.
