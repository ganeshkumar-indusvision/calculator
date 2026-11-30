"""History calculation record model.
Input: fields `op`, `operands`, `result`.
Output: immutable `Calculation` namedtuple class.
"""

from collections import namedtuple

Calculation = namedtuple("Calculation", ["op", "operands", "result"])
