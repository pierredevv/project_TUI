"""Entry point for OS Sentinel."""

import sys


def main() -> None:
    """Launch the OS Sentinel TUI application."""
    from os_sentinel.app import OSSentinelApp

    app = OSSentinelApp()
    app.run()


if __name__ == "__main__":
    main()
