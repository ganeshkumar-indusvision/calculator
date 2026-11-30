"""Command-line interface."""

from src import CalculatorApp, ScaledCalculatorApp, build_parser


def main(argv=None) -> int:
    """Dispatch to the plain calculator or the worker-backed runner.
    Input: `argv` optional argument list; parsed by `build_parser()`.
    Output: runs CalculatorApp with no flag, else ScaledCalculatorApp with
        `num_workers=args.worker`; returns exit status 0.
    """
    args = build_parser().parse_args(argv)
    if args.worker is None:
        CalculatorApp().run()
    else:
        ScaledCalculatorApp(num_workers=args.worker).run()
    return 0
