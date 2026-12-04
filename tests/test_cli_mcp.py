import json

from conftest import EXAMPLES

from kerfkit.cli import main
from kerfkit.mcp_server import handle


def test_cli_check_exit_codes(capsys):
    assert main(["check", str(EXAMPLES / "box-side-3mm.svg")]) == 0
    assert main(["check", str(EXAMPLES / "messy-panel.svg")]) == 1
    assert "FAIL" in capsys.readouterr().out


def test_cli_fix_and_slot(tmp_path, capsys):
    out = tmp_path / "f.svg"
    assert main(["fix", str(EXAMPLES / "messy-panel.svg"), "-o", str(out)]) == 0
    assert out.exists()
    assert main(["slot", "--thickness", "3", "--kerf", "0.15", "--json"]) == 0
    assert '"draw_slot_mm": 2.85' in capsys.readouterr().out
    assert main(["kerf", "square", "20.16", "19.84"]) == 0


def rpc(method, params=None, mid=1):
    return handle({"jsonrpc": "2.0", "id": mid, "method": method, "params": params or {}})


def test_mcp_roundtrip(tmp_path):
    init = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
    assert init["result"]["serverInfo"]["name"] == "kerfkit"
    assert handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None
    tools = {t["name"] for t in rpc("tools/list")["result"]["tools"]}
    assert {"check_laser_file", "fix_laser_svg", "slot_width", "kerf_from_test", "refit_slots",
            "make_slot_gauge", "make_test_sheet"} == tools
    r = rpc("tools/call", {"name": "check_laser_file", "arguments": {"path": str(EXAMPLES / "messy-panel.svg")}})
    rep = json.loads(r["result"]["content"][0]["text"])
    assert rep["pass"] is False
    out = tmp_path / "fixed.svg"
    r = rpc("tools/call", {"name": "fix_laser_svg", "arguments": {"path": str(EXAMPLES / "messy-panel.svg"),
                                                                 "output_path": str(out)}})
    assert not r["result"]["isError"] and out.exists()
    r = rpc("tools/call", {"name": "slot_width", "arguments": {"thickness_mm": 3, "kerf_mm": 0.15}})
    assert json.loads(r["result"]["content"][0]["text"])["draw_slot_mm"] == 2.85
    r = rpc("tools/call", {"name": "check_laser_file", "arguments": {"svg": "<svg"}})
    assert r["result"]["isError"]
    assert "error" in rpc("nope/nope")
