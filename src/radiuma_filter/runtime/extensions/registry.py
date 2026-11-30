"""Extension discovery and runtime resolution."""
from __future__ import annotations

import logging
from importlib import metadata
from typing import Any

from ...api.errors import BackendUnavailableError, UnsupportedFilterError
from ...api.execution import DevicePreference
from ...api.extensions import FilterBackend, FilterContext
from ...filters import Filter

_LOG = logging.getLogger(__name__)
_FILTER_GROUP = "radiuma_filter.filter_backends"

class BuiltinFilterBackend:
    """Fallback CPU backend for filters carrying a built-in ``_apply`` hook."""

    @staticmethod
    def is_standardized(filter: Filter) -> bool:
        return bool(type(filter)._preserved_standardized)

    def supports(
        self,
        filter: Filter,
        *,
        device: DevicePreference,
    ) -> bool:
        return (
            type(filter)._has_builtin_implementation()
            and device in {DevicePreference.AUTO, DevicePreference.CPU}
        )

    def execute(
        self,
        filter: Filter,
        *,
        image: Any,
        context: FilterContext,
    ) -> Any:
        if context.device not in {DevicePreference.AUTO, DevicePreference.CPU}:
            raise TypeError(
                f"BuiltinFilterBackend cannot execute on {context.device.value}"
            )
        if not type(filter)._has_builtin_implementation():
            raise TypeError(
                f"BuiltinFilterBackend cannot execute {type(filter).__name__}"
            )
        return filter._apply(image)

class ExtensionRegistry:
    """Runtime registry for filter backends."""

    @staticmethod
    def _materialize(value: Any) -> tuple[Any, ...]:
        if isinstance(value, type):
            value = value()
        elif callable(value) and not any(
            hasattr(value, attr) for attr in ("supports", "discover", "execute")
        ):
            value = value()
        if value is None:
            return ()
        if isinstance(value, (tuple, list)):
            return tuple(value)
        return (value,)

    @classmethod
    def _discover_extensions(cls) -> tuple[Any, ...]:
        filter_backends: list[Any] = []
        for entry in metadata.entry_points(group=_FILTER_GROUP):
            try:
                filter_backends.extend(cls._materialize(entry.load()))
            except Exception:
                _LOG.exception(
                    "Failed to load filter extension %s:%s",
                    _FILTER_GROUP,
                    entry.name,
                )
        return tuple(filter_backends)

    def __init__(self) -> None:
        external_backends = self._discover_extensions()
        self._builtin_backend = BuiltinFilterBackend()
        self._filter_backends: tuple[FilterBackend, ...] = (
            *external_backends,
            self._builtin_backend,
        )

    def resolve_filter_backend(
        self,
        filter: Filter,
        *,
        device: DevicePreference,
    ) -> FilterBackend:
        # Standardized filters are deliberately pinned to the preserved
        # implementation. A different backend must never silently replace it.
        if self._builtin_backend.is_standardized(filter):
            if self._builtin_backend.supports(filter, device=device):
                return self._builtin_backend
            raise BackendUnavailableError(
                f"{type(filter).__name__} is standardized and has no preserved "
                f"implementation for requested device {device.value!r}"
            )

        supported_on_other_device = False
        for backend in self._filter_backends:
            try:
                if backend.supports(filter, device=device):
                    return backend
                if (
                    device is not DevicePreference.AUTO
                    and backend.supports(filter, device=DevicePreference.AUTO)
                ):
                    supported_on_other_device = True
            except Exception:
                continue

        if supported_on_other_device:
            raise BackendUnavailableError(
                f"{type(filter).__name__} has no backend for requested "
                f"device {device.value!r}"
            )
        raise UnsupportedFilterError(
            f"no installed filter backend supports {type(filter).__name__}"
        )
