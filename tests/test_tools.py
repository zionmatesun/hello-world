from content_agent.tools import Workspace


def ws(tmp_path):
    (tmp_path / "sources").mkdir()
    (tmp_path / "sources" / "a.md").write_text("hello")
    return Workspace(tmp_path)


def test_save_draft_ok_and_limit(tmp_path):
    w = ws(tmp_path)
    assert "Saved" in w.save_draft("x", "Hi There!", "short post")
    assert (tmp_path / "drafts" / "x-hi-there.md").exists()
    assert "Error" in w.save_draft("x", "long", "a" * 281)
    assert "Error" in w.save_draft("myspace", "z", "hi")


def test_read_source_sandboxed(tmp_path):
    w = ws(tmp_path)
    assert w.read_source("a.md") == "hello"
    assert w.read_source("../brand/voice.md").startswith("Error")
    assert w.list_sources() == "a.md"
