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
from rich.live import Live
from rich.status import Status
from rich.text import Text

console = Console()


def generate_subtitles(file_path: str, translate_to_english: bool = False) -> str:
    """Generate an SRT subtitle file from a video or audio file using Whisper.

    Transcribes the given media file and writes the result as an SRT file in the
    same directory, with the same base name as the input file. Progress is printed
    to the terminal using rich, including:

    - A spinner while the model is loading.
    - A spinner while the first audio chunk is being processed (the longest
      silent phase before any segment appears).
    - A live elapsed-time ticker that updates continuously between segments so
      the terminal never appears frozen.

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

    # Advance the generator to the first segment inside a spinner so the
    # initial dead zone (audio decoding + first inference chunk) has visible
    # activity instead of a frozen terminal.
    segments_iter = iter(segments)
    with Status("[bold yellow] Processing first chunk…[/]", console=console, spinner="dots"):
        first_segment = next(segments_iter, None)

    srt_path = input_path.with_suffix(".srt")
    segment_count = 0

    def _status_text(index: int) -> Text:
        elapsed = time.monotonic() - t_start
        return Text.from_markup(
            f"  [dim]Processing…[/]  [dim cyan]#{index}[/]  [dim]({elapsed:.1f}s)[/]"
        )

    with srt_path.open("w", encoding="utf-8") as f:
        with Live(_status_text(0), console=console, refresh_per_second=10) as live:
            segment = first_segment
            index = 0
            while segment is not None:
                index += 1
                start = _format_timestamp(segment.start)
                end = _format_timestamp(segment.end)
                text = segment.text.strip()
                elapsed = time.monotonic() - t_start
                segment_count = index
                live.console.print(
                    f"  [dim cyan]#{index:>4}[/]  [dim]{start} → {end}[/]  "
                    f"{text}  [dim]({elapsed:.1f}s)[/]"
                )
                f.write(f"{index}\n")
                f.write(f"{start} --> {end}\n")
                f.write(f"{text}\n\n")
                segment = next(segments_iter, None)
                live.update(_status_text(index))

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
