"""Diagram pipeline: decode -> binarise -> trace strokes -> graph -> compare with prose, labels and any AI proposal."""

from .pipeline import DiagramResult, compile_diagram, image_from_bytes  # noqa: F401
from .graph import Circuit, Component, circuit_equations  # noqa: F401
from .preprocessing import ImageError  # noqa: F401
