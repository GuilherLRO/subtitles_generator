"""Subtitle generation module using faster-whisper.

Provides a single public function, :func:`generate_subtitles`, that transcribes
a video or audio file and writes the result as a standard SRT file alongside the
input. Transcription is performed locally via the faster-whisper library (a
CTranslate2-based reimplementation of OpenAI Whisper). Rich is used for
colourful, real-time terminal output.
"""

import time
from pathlib import Path

from faster_whisper import WhisperModel
from rich.console import Console
from rich.status import Status

console = Console()


def generate_subtitles(file_path: str, translate_to_english: bool = False) -> str:
    """Generate an SRT subtitle file from a video or audio file using Whisper.

    Transcribes the given media file and writes the result as an SRT file in the
    same directory, with the same base name as the input file. Progress is printed
    to the terminal using rich, including a spinner during model loading and a
    running segment count with elapsed time during transcription.

    Args:
        file_path: Path to the input video or audio file.
        translate_to_english: If True, the output subtitles are translated to
            English regardless of the source language. If False, subtitles are
            produced in the original spoken language. Defaults to False.

    Returns:
        The path to the generated ``.srt`` file.

    Raises:
        FileNotFoundError: If ``file_path`` does not point to an existing file.
    """
    input_path = Path(file_path)
    if not input_path.is_file():
        raise FileNotFoundError(f"No such file: '{file_path}'")

    task = "translate" if translate_to_english else "transcribe"
    mode = "[bold cyan]translate → English[/]" if translate_to_english else "[bold cyan]transcribe[/]"

    console.print(f"\n[bold green] Transcribing[/]  [yellow]{input_path.name}[/]  ({mode})\n")

    with Status("[bold yellow] Loading model…[/]", console=console, spinner="dots"):
        model = WhisperModel("base")

    console.print("[green] Model loaded.[/] Starting transcription…\n")

    t_start = time.monotonic()
    segments, _ = model.transcribe(str(input_path), task=task)

    srt_path = input_path.with_suffix(".srt")
    segment_count = 0

    with srt_path.open("w", encoding="utf-8") as f:
        for index, segment in enumerate(segments, start=1):
            start = _format_timestamp(segment.start)
            end = _format_timestamp(segment.end)
            text = segment.text.strip()
            elapsed = time.monotonic() - t_start
            segment_count = index
            console.print(
                f"  [dim cyan]#{index:>4}[/]  [dim]{start} → {end}[/]  "
                f"{text}  [dim]({elapsed:.1f}s)[/]"
            )
            f.write(f"{index}\n")
            f.write(f"{start} --> {end}\n")
            f.write(f"{text}\n\n")

    elapsed = time.monotonic() - t_start
    console.print(
        f"\n[bold green] Done[/]  [dim]{segment_count} segments[/]  —  "
        f"Subtitles saved to  [yellow]{srt_path}[/]  [dim]({elapsed:.1f}s)[/]\n"
    )
    return str(srt_path)


def _format_timestamp(seconds: float) -> str:
    """Convert a duration in seconds to SRT timestamp format (HH:MM:SS,mmm)."""
    ms = round(seconds * 1000)
    hours, ms = divmod(ms, 3_600_000)
    minutes, ms = divmod(ms, 60_000)
    secs, ms = divmod(ms, 1_000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"
