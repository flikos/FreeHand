"""User palettes from JSON files: what loads, what is skipped, and that nothing is fatal."""
import json
import re

from freehand import style

GOOD = {k: "#123456" for k in style.PALETTES["dark"] if not re.fullmatch(r"s\d", k)}
GOOD["spectrum"] = "#111111 #222222 #333333 #444444 #555555 #666666 #777777 #888888"


def write(tmp_path, name, data):
    (tmp_path / f"{name}.json").write_text(json.dumps(data) if isinstance(data, dict) else data, encoding="utf-8")


def test_valid_file_loads(tmp_path):
    write(tmp_path, "mytheme", GOOD)
    out = style.load_user_themes(tmp_path)
    assert out["mytheme"]["accent"] == "#123456"
    assert out["mytheme"]["s8"] == "#888888"
    style.rich_theme(out["mytheme"])                     # the builders accept it
    style.pt_style(out["mytheme"])


def test_spectrum_as_list(tmp_path):
    data = dict(GOOD, spectrum=GOOD["spectrum"].split())
    write(tmp_path, "listy", data)
    assert style.load_user_themes(tmp_path)["listy"]["s1"] == "#111111"


def test_missing_role_skipped(tmp_path, capsys):
    data = dict(GOOD)
    del data["accent"]
    write(tmp_path, "broken", data)
    assert style.load_user_themes(tmp_path) == {}
    assert "accent" in capsys.readouterr().err


def test_bad_colour_skipped(tmp_path, capsys):
    write(tmp_path, "bad", dict(GOOD, accent="not-a-colour"))
    assert style.load_user_themes(tmp_path) == {}
    assert "bad.json" in capsys.readouterr().err


def test_builtin_not_shadowed(tmp_path, capsys):
    write(tmp_path, "dark", GOOD)
    assert style.load_user_themes(tmp_path) == {}
    assert "dark.json" in capsys.readouterr().err


def test_bad_json_skipped(tmp_path, capsys):
    write(tmp_path, "oops", "{not json")
    assert style.load_user_themes(tmp_path) == {}
    assert "oops.json" in capsys.readouterr().err


def test_wrong_spectrum_length(tmp_path):
    write(tmp_path, "short", dict(GOOD, spectrum="#111111 #222222"))
    assert style.load_user_themes(tmp_path) == {}


def test_missing_directory(tmp_path):
    assert style.load_user_themes(tmp_path / "nope") == {}
