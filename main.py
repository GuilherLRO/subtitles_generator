import argparse

from rich.console import Console

from subtitles_generator import generate_subtitles

console = Console()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate an SRT subtitle file from a video or audio file."
    )
    parser.add_argument(
        "file_path",
        help="Path to the input video or audio file.",
    )
    parser.add_argument(
        "-t", "--translate",
        action="store_true",
        default=False,
        help="Translate subtitles to English (default: keep original language).",
    )

    args = parser.parse_args()
    try:
        generate_subtitles(args.file_path, translate_to_english=args.translate)
    except FileNotFoundError as e:
        console.print(f"\n[bold red] Error[/]  {e}\n")


if __name__ == "__main__":
    main()
