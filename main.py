"""Compatibility entry point for local execution.

Use the installable package entry points instead:
- `upled-linux`
- `python -m upled_linux`
"""

from upled_linux.cli import main


if __name__ == "__main__":
    main()
