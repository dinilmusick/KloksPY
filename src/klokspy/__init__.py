from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from gutpy import is_blank
from krnlpy import ServiceRuntime
from frnlpy import FrontendFacade

@dataclass(frozen=True)
class KloksContract:
    id: str
    kind: str
    version: str = "0.1.0"

    def is_valid(self) -> bool:
        return not is_blank(self.id) and not is_blank(self.kind)

class FunctionRegistry:
    def __init__(self) -> None:
        self._fns: Dict[str, Callable[..., Any]] = {}

    def register(self, name: str, fn: Callable[..., Any]) -> None:
        self._fns[name] = fn

    def invoke(self, name: str, *args: Any, **kwargs: Any) -> Any:
        if name not in self._fns:
            raise KeyError(f"Unknown function: {name}")
        return self._fns[name](*args, **kwargs)

    def list_names(self) -> List[str]:
        return sorted(self._fns.keys())

class StateGraph:
    def __init__(self) -> None:
        self._nodes: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}
        self._edges: Dict[str, List[str]] = {}

    def add_node(self, node_id: str, handler: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        self._nodes[node_id] = handler
        self._edges.setdefault(node_id, [])

    def add_edge(self, src: str, dst: str) -> None:
        self._edges.setdefault(src, []).append(dst)

    def run(self, start: str, state: Dict[str, Any]) -> Dict[str, Any]:
        cur: Optional[str] = start
        visited: List[str] = []
        ctx = dict(state)
        while cur is not None and cur not in visited:
            visited.append(cur)
            if cur in self._nodes:
                ctx.update(self._nodes[cur](ctx))
            nxt = self._edges.get(cur, [])
            cur = nxt[0] if nxt else None
        ctx["_visited"] = visited
        return ctx

class OrchestrationEngine:
    def __init__(self, functions: Optional[FunctionRegistry] = None) -> None:
        self.functions = functions or FunctionRegistry()

    def execute_pipeline(self, steps: List[str], payload: Any) -> List[Any]:
        results: List[Any] = []
        cur = payload
        for step in steps:
            cur = self.functions.invoke(step, cur)
            results.append(cur)
        return results

class KloksBackend:
    def __init__(self) -> None:
        self._handlers: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}

    def route(self, endpoint: str, handler: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        self._handlers[endpoint] = handler

    def handle(self, endpoint: str, req: Dict[str, Any]) -> Dict[str, Any]:
        if endpoint not in self._handlers:
            return {"ok": False, "error": "not_found"}
        return {"ok": True, "data": self._handlers[endpoint](req)}

class KloksClient:
    def __init__(self, backend: KloksBackend) -> None:
        self.backend = backend

    def request(self, endpoint: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        return self.backend.handle(endpoint, payload or {})

class SemanticRuntime:
    def resolve_intent(self, utterance: str) -> Dict[str, Any]:
        words = [w for w in utterance.strip().lower().split() if w]
        return {"intent": words[0] if words else "none", "tokens": words}

class WasmRuntime:
    def __init__(self) -> None:
        self._modules: Dict[str, Dict[str, Callable[..., Any]]] = {}

    def load(self, name: str, exports: Dict[str, Callable[..., Any]]) -> None:
        self._modules[name] = dict(exports)

    def call(self, module: str, export: str, *args: Any) -> Any:
        return self._modules[module][export](*args)

@dataclass(frozen=True)
class MidiEvent:
    channel: int
    note: int
    velocity: int = 100
    kind: str = "note_on"

class AudioMidiEngine:
    def __init__(self, bpm: int = 120) -> None:
        self.bpm = bpm
        self.events: List[MidiEvent] = []

    def emit(self, ev: MidiEvent) -> None:
        self.events.append(ev)

class AikoRuntime:
    def __init__(self) -> None:
        self.kernel = ServiceRuntime()
        self.frontend = FrontendFacade(self.kernel)
        self.functions = FunctionRegistry()
        self.orchestrations = OrchestrationEngine(self.functions)
        self.graph = StateGraph()
        self.backend = KloksBackend()
        self.client = KloksClient(self.backend)
        self.semantic = SemanticRuntime()
        self.wasm = WasmRuntime()
        self.audio = AudioMidiEngine()
