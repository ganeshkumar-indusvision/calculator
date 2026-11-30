"""Command-line interface."""

from src import CalculatorApp, ScaledCalculatorApp, build_parser


def main(argv=None) -> int:
    """Dispatch: no flag -> CalculatorApp; --worker [N] -> ScaledCalculatorApp."""
    args = build_parser().parse_args(argv)
    if args.worker is None:
        CalculatorApp().run()
    else:
        ScaledCalculatorApp(num_workers=args.worker).run()
    return 0
