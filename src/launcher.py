"""Command-line interface."""

from src import CalculatorApp, ScaledCalculatorApp, build_parser


def main(argv=None) -> int:
    """Dispatch to the simple calculator or the scaled worker-backed runner.
    Input: `argv` optional argument list; parsed by `build_parser()`.
    Output: runs CalculatorApp for 'simple' (default) or ScaledCalculatorApp for 'scaled'; returns 0.
    """
    args = build_parser().parse_args(argv)
    if args.mode == "scaled":
        ScaledCalculatorApp().run()
    else:
        CalculatorApp().run()
    return 0
