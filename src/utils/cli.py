"""Command-line argument helpers."""

from src.utils import argparse, sys


class _ArgumentParser(argparse.ArgumentParser):
    """Reject bad arguments with a message naming the accepted ones.
    Input: command-line arguments parsed by argparse.
    Output: error output lists `simple` and `scaled` as accepted modes.
    """

    def error(self, message: str) -> None:
        """Report a bad command line and list the allowed arguments.
        Input: `message` produced by argparse.
        Output: prints usage and exits with status 2; returns None.
        """
        self.print_usage(sys.stderr)
        self.exit(
            2,
            f"{self.prog}: error: {message}\n"
            "Only these arguments are allowed: simple, scaled "
            "(or no arguments for the simple calculator)\n",
        )


class CliParser:
    """Build the CLI parser and own its argument helpers.
    Input: command-line arguments passed by the launcher.
    Output: parser accepting `simple` or `scaled` plus built-in -h/--help.
    """

    def __init__(self) -> None:
        """Build the parser accepting optional positional `mode` (`simple` or `scaled`).
        Input: none.
        Output: sets `self.parser`.
        """
        self.parser = _ArgumentParser(
            prog="main.py",
            description="Run the simple calculator, or the scaled job runner.",
        )
        self.parser.add_argument(
            "mode",
            nargs="?",
            choices=("simple", "scaled"),
            default="simple",
            help="calculator mode: 'simple' (default) or 'scaled' (background workers)",
        )

    @staticmethod
    def build_parser() -> argparse.ArgumentParser:
        """Return the configured CLI parser.
        Input: none.
        Output: configured parser with argparse's built-in -h/--help.
        """
        return CliParser().parser
