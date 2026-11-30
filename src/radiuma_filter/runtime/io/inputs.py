"""Normalization for in-memory NumPy image arrays."""
from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping, Set
from os import PathLike

import numpy as np

from ...api.extensions import LoadedImage, LogicalInput


class InputResolver:
    """Normalize one array or an ordered collection of arrays."""

    def discover(
        self,
        inputs: np.ndarray | Iterable[np.ndarray],
    ) -> Iterator[LogicalInput]:
        def generate() -> Iterator[LogicalInput]:
            for index, array in enumerate(self._normalize_many(inputs)):
                yield LogicalInput(index=index, key=f"memory-{index}", data=array)

        return generate()

    @staticmethod
    def load(
        item: LogicalInput,
        *,
        spacing: tuple[float, ...] | None = None,
    ) -> LoadedImage:
        return LoadedImage(data=item.data, spacing=spacing, source=item.key)

    @classmethod
    def _normalize_many(
        cls,
        inputs: np.ndarray | Iterable[np.ndarray],
    ) -> Iterator[np.ndarray]:
        if isinstance(inputs, Mapping):
            raise TypeError("inputs cannot be a mapping; pass one NumPy array or an ordered collection")
        if isinstance(inputs, Set):
            raise TypeError("inputs cannot be an unordered set; use a list, tuple, or ordered iterator")
        if isinstance(inputs, (str, bytes, PathLike)):
            raise TypeError(
                "file and folder inputs are not supported; load the image as a "
                "numpy.ndarray before calling execute()"
            )

        if isinstance(inputs, np.ndarray):
            yield cls._normalize_one(inputs, ordinal=0)
            return

        try:
            iterator = iter(inputs)
        except TypeError:
            yield cls._normalize_one(inputs, ordinal=0)
            return

        for ordinal, value in enumerate(iterator):
            yield cls._normalize_one(value, ordinal=ordinal)

    @staticmethod
    def _normalize_one(value: object, *, ordinal: int) -> np.ndarray:
        if not isinstance(value, np.ndarray):
            raise TypeError(
                f"inputs[{ordinal}] must be a numpy.ndarray; "
                "load image files before calling execute()"
            )
        if value.ndim < 2:
            raise ValueError(f"inputs[{ordinal}] must be at least 2D")
        return value
