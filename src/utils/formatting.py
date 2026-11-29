"""Logging and output formatting helpers."""

import json
import logging

from src.core import ScientificCalculator
from src.config import DEFAULT_DIGIT_LIMIT

class ResultFormatter:

    def __init__(self,calculator: ScientificCalculator):
        """Store calculator reference and initialize memory field.
        Input: `calculator` ScientificCalculator instance.
        Output: sets `self.calculator` and `self.memory`; returns None.
        """
        self.calculator = calculator
        self.memory = None
    def check_digit(self, value: int ) -> tuple[int, bool]:
        """Check if an integer exceeds the display digit limit.
        Input: integer `value`.
        Output: `(digit_count, True)` if over limit, else `(value, False)`.
        """
        if isinstance(value, int) and not isinstance(value, bool):
            length = len(str(value))
            if length > DEFAULT_DIGIT_LIMIT:
               return length , True
        return value, False

    def add_digit_words(self, msg):
        """Append the word 'digits' to a count string.
        Input: `msg` string value.
        Output: formatted string ending with ' digits'.
        """
        return msg + " digits" 

    def formate_msg(self, op: str, result) -> str:
        """Format a calculation result for user display.
        Input: `op` command name, `result` value or tuple.
        Output: human-readable result string.
        """
        if op not in self.calculator.scientific_operations:
            return str(result)

        if op == "primes":
            count, largest = result
            value, is_digit = self.check_digit(count)
            msg = f"{value} primes"
            if is_digit:
                msg = self.add_digit_words(msg)
            value, is_digit = self.check_digit(largest)
            msg = msg + f", largest {value}"
            if is_digit:
                msg = self.add_digit_words(msg)
            return msg

        value, is_digit = self.check_digit(result)
        msg = f"{value}"
        if is_digit:
            msg = self.add_digit_words(msg)
        return msg


Utils = ResultFormatter
