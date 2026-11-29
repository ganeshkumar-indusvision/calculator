"""History calculation record model.
Input: fields `op`, `operands`, `result`.
Output: immutable `Calculation` namedtuple class.
"""

from collections import namedtuple
from dataclasses import dataclass
from enum import Enum

Calculation = namedtuple("Calculation", ["op", "operands", "result"])
