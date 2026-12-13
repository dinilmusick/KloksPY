"""ULTRST-Armada reusable backend capabilities built on KrnlPY."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict

from krnlpy import KernelRegistry, ServiceContext


@dataclass(frozen=True)
class Capability:
    name: str
    description: str
    handler: Callable[[ServiceContext, Dict[str, Any]], Any]


class CapabilityRegistry:
    """Registers reusable backend capabilities into a KernelRegistry."""

    def __init__(self, kernel: KernelRegistry | None = None) -> None:
        self.kernel = kernel or KernelRegistry()
        self._capabilities: Dict[str, Capability] = {}

    def register(self, capability: Capability) -> None:
        self._capabilities[capability.name] = capability
        self.kernel.register(capability.name, capability.handler)

    def list_names(self) -> list[str]:
        return sorted(self._capabilities.keys())


__all__ = ["Capability", "CapabilityRegistry"]
