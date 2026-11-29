"""Calculator factory base."""

from src.calculator.core.calculator import Calculator


class MakeCalculator:
    """Create the calculator used by the app.
    Input: none.
    Output: sets `self.calculator`; returns None.
    """
    def _make_calculator(self) -> Calculator:
        """Return the calculator instance; override to use a subclass.
        Input: none.
        Output: a Calculator instance.
        """
        return Calculator()
