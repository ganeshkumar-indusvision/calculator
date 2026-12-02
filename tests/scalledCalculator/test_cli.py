from tests.scalledCalculator import build_parser, main, patch, unittest


class TestCli(unittest.TestCase):
    """Verify CLI argument parsing for selecting simple or scaled mode."""

    def test_no_args_defaults_to_simple(self):
        args = build_parser().parse_args([])
        self.assertEqual(args.mode, "simple")

    def test_simple_mode(self):
        args = build_parser().parse_args(["simple"])
        self.assertEqual(args.mode, "simple")

    def test_scaled_mode(self):
        args = build_parser().parse_args(["scaled"])
        self.assertEqual(args.mode, "scaled")

    def test_unknown_arg_rejected(self):
        with self.assertRaises(SystemExit):
            build_parser().parse_args(["--worker"])


class TestMain(unittest.TestCase):
    """Verify launcher entrypoint dispatches to CalculatorApp or ScaledCalculatorApp."""

    def test_main_no_args_runs_calculator_app(self):
        with patch("src.launcher.CalculatorApp") as app:
            main([])
            app.assert_called_once_with()
            app.return_value.run.assert_called_once_with()

    def test_main_simple_runs_calculator_app(self):
        with patch("src.launcher.CalculatorApp") as app:
            main(["simple"])
            app.assert_called_once_with()
            app.return_value.run.assert_called_once_with()

    def test_main_scaled_runs_scaled_calculator_app(self):
        with patch("src.launcher.ScaledCalculatorApp") as app:
            main(["scaled"])
            app.assert_called_once_with()
            app.return_value.run.assert_called_once_with()
