"""Build the current paper without creating duplicate previews or cover PDFs."""
from pathlib import Path
import subprocess


def main():
    paper = Path(__file__).resolve().parents[1]
    subprocess.run(
        ['typst', 'compile', '--font-path', 'fonts', '--ignore-system-fonts',
         'main.typ', 'main.pdf'], cwd=paper, check=True,
    )
    print(paper / 'main.pdf')


if __name__ == '__main__':
    main()
