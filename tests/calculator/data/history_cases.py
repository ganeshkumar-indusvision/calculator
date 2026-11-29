from src import Calculation


class HistoryData:
    """Provide sample Calculation objects and JSON payloads for History tests."""

    def __init__(self) -> None:
        add_4_5     = Calculation("add", (4, 5), 9)
        mul_9_3     = Calculation("mul", (9, 3), 27)
        div_7_2     = Calculation("div", (7, 2), 3.5)
        sqrt_16     = Calculation("sqrt", (16,), 4)
        sub_0_5     = Calculation("sub", (0, 5), -5)
        sub_0_5_alt = Calculation("sub", (0, 5), -5)
        add_10_5    = Calculation("add", (10, 5), 15)
        add_1_2     = Calculation("add", (1, 2), 3)

        self.last_result_cases: list[tuple[list[Calculation], int | float | None]] = [
            ([], None),
            ([add_4_5], 9),
            ([add_4_5, mul_9_3], 27),
            ([div_7_2], 3.5),
            ([sqrt_16], 4),
            ([sub_0_5], -5),
        ]

        self.stats_cases: list[tuple[list[Calculation], dict]] = [
            ([], {"count": 0, "min": None, "max": None, "average": None}),
            ([add_4_5],
             {"count": 1, "min": 9, "max": 9, "average": 9.0}),
            ([add_4_5, mul_9_3],
             {"count": 2, "min": 9, "max": 27, "average": 18.0}),
            ([sub_0_5_alt, add_10_5],
             {"count": 2, "min": -5, "max": 15, "average": 5.0}),
        ]

        self.len_cases: list[tuple[list[Calculation], int]] = [
            ([], 0),
            ([add_1_2], 1),
            ([add_1_2] * 5, 5),
        ]

        self.str_cases: list[tuple[list[Calculation], str]] = [
            ([], "No calculations yet"),
            ([add_4_5], "1. add (4, 5) = 9"),
            ([add_4_5, mul_9_3],
             "1. add (4, 5) = 9\n2. mul (9, 3) = 27"),
        ]

        self.save_load_cases: list[tuple[list[Calculation], int | float | None]] = (
            self.last_result_cases + [([], 0)]
        )

        self.bad_json_cases: list[str] = [
            "{not valid json",
            "",
            "[1, 2, 3",
            "not json at all",
        ]

        self.clear_cases: list[list[Calculation]] = [
            [],
            [add_1_2],
        ]

        self.missing_file_name = "nope.json"
        self.data_file_name    = "data.json"
