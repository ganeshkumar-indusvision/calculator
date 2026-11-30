"""Command-line argument helpers."""

from src.utils import argparse, os, sys


class _ArgumentParser(argparse.ArgumentParser):
    """Reject bad arguments with a message naming the accepted ones.
    Input: command-line arguments parsed by argparse.
    Output: error output lists --worker [N] as the only accepted option.
    """

    def error(self, message: str) -> None:
        """Report a bad command line and list the allowed arguments.
        Input: `message` produced by argparse.
        Output: prints usage and exits with status 2; returns None.
        """
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: error: {message}\n"
                      "Only these arguments are allowed: --worker [N] "
                      "(or no arguments for the plain calculator)\n")


class CliParser:
    """Build the CLI parser and own its argument helpers.
    Input: command-line arguments passed by the launcher.
    Output: parser accepting only --worker [N] plus built-in -h/--help.
    """

    @staticmethod
    def default_worker_count() -> int:
        """Return the default worker count.
        Input: none.
        Output: CPU count minus one, at least 1.
        """
        return max(1, (os.cpu_count() or 1) - 1)

    @staticmethod
    def positive_int(value: str) -> int:
        """Convert a command-line value into an integer of at least one.
        Input: `value` string from the command line.
        Output: positive int; raises ArgumentTypeError when invalid.
        """
        try:
            n = int(value)
        except ValueError as e:
            raise argparse.ArgumentTypeError(f"invalid int value: {value!r}") from e
        if n < 1:
            raise argparse.ArgumentTypeError(f"value must be >= 1, got {n}")
        return n

    @staticmethod
    def build_parser() -> argparse.ArgumentParser:
        """Build the parser that accepts only --worker [N].
        Input: none.
        Output: configured parser with argparse's built-in -h/--help.
        """
        parser = _ArgumentParser(
            prog="main.py",
            description="Run the calculator, or the job runner with --worker [N].",
        )
        parser.add_argument(
            "--worker",
            nargs="?",
            const=CliParser.default_worker_count(),
            type=CliParser.positive_int,
            default=None,
            metavar="N",
            help="run as background-task runner with N workers (default: CPUs-1)",
        )
        return parser
