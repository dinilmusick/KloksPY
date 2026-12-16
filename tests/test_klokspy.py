from klokspy import AikoRuntime, KloksContract, MidiEvent


def test_klokspy_parity():
    assert KloksContract(id="c1", kind="workflow").is_valid() is True
    aiko = AikoRuntime()
    aiko.functions.register("double", lambda x: x * 2)
    aiko.functions.register("inc", lambda x: x + 1)
    assert aiko.orchestrations.execute_pipeline(["double", "inc"], 3) == [6, 7]

    aiko.graph.add_node("start", lambda s: {"step": s.get("step", 0) + 1})
    aiko.graph.add_node("end", lambda s: {"done": True})
    aiko.graph.add_edge("start", "end")
    res = aiko.graph.run("start", {"step": 1})
    assert res["done"] is True and res["_visited"] == ["start", "end"]

    aiko.backend.route("/ping", lambda req: {"pong": req.get("v")})
    assert aiko.client.request("/ping", {"v": 42}) == {"ok": True, "data": {"pong": 42}}
    assert aiko.semantic.resolve_intent("Play Track")["intent"] == "play"

    aiko.wasm.load("math", {"add": lambda a, b: a + b})
    assert aiko.wasm.call("math", "add", 2, 3) == 5

    aiko.audio.emit(MidiEvent(channel=1, note=60))
    assert len(aiko.audio.events) == 1
