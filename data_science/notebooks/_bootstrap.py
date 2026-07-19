from pathlib import Path
import sys


def setup(marker="src"):
    current = Path.cwd()

    while current != current.parent:
        if (current / marker).exists():
            if str(current) not in sys.path:
                sys.path.insert(0, str(current))
            return current
        current = current.parent

    raise RuntimeError(f"Could not find project root containing '{marker}'.")


# Run automatically when executed
PROJECT_ROOT = setup()
