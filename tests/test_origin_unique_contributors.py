from geektrend.analysis import Profile, infer_origin


def test_repeated_contributor_does_not_raise_origin_confidence() -> None:
    calls: list[str] = []

    def lookup(username: str) -> Profile:
        calls.append(username)
        return Profile(username, "Beijing", None, None)

    result = infer_origin("org/demo", ["alice", "Alice", "alice"], lookup)
    assert result == ("China", "low", ("alice: location=Beijing",))
    assert calls == ["alice"]

    result = infer_origin("org/demo", ["alice", "bob"], lookup)
    assert result[1] == "medium"
