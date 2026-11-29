class CalculatorAppData:
    """Provide CLI interaction and persistence fixtures for CalculatorApp tests."""

    def __init__(self) -> None:
        self.output_cases: dict[str, str] = {
            "add 4 5": "9",
            "ADD 4 5": "9",
            "sub 10 3.5": "6.5",
            "mul 3 4": "12",
            "div 7 2": "3.5",
            "pow 2 10": "1024",
            "mod 10 3": "1",
            "sqrt 16": "4",
            "abs -7": "7",
            "add 0.1 0.2": "0.3",
            "add -1 -1": "-2",
            "add 4": "add needs 2 numbers",
            "add 4 5 6": "add needs 2 numbers",
            "sqrt": "sqrt needs 1 number",
            "add 4 abc": "'abc' is not a valid number",
            "add abc 5": "'abc' is not a valid number",
            "add last 5": "No previous result yet",
            "ms": "No previous result yet",
            "history": "No calculations yet",
            "stats": "No calculations yet",
            "mr": "Memory is empty",
            "mc": "Memory cleared",
            "clear": "History cleared",
        }

        self.raised_cases: dict[str, type] = {
            "div 5 0": ZeroDivisionError,
            "mod 5 0": ZeroDivisionError,
            "sqrt -4": ValueError,
            "pow 0 -1": ZeroDivisionError,
            "pow -2 0.5": ValueError,
        }

        self.history_cases: list[tuple[list[str], int]] = [
            ([], 0),
            (["add 4 5"], 1),
            (["add 4 5", "mul 3 4"], 2),
            (["add 4 5", "clear"], 0),
            (["add 4 5", "mul 3 4", "clear", "sub 10 3"], 1),
        ]

        self.memory_cases: list[tuple[list[str], int | float | None]] = [
            ([], None),
            (["ms"], None),
            (["add 4 5"], None),
            (["add 4 5", "ms"], 9),
            (["add 4 5", "ms", "mc"], None),
            (["add 4 5", "ms", "add 10 20", "ms"], 30),
            (["div 7 2", "ms"], 3.5),
        ]

        self.last_sub_cases: list[tuple[list[str], int | float | None]] = [
            (["add 4 5", "add last 5"], 14),
            (["add 4 5", "mul last 3"], 27),
            (["add 4 5", "sub last 20"], -11),
            (["add 4 5", "add 10 last"], 19),
            (["add 4 5", "mul 2 3", "add last 100"], 106),
        ]
