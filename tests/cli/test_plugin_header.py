"""Regression coverage for the active plugin list shown by the CLI."""
from pathlib import Path
import subprocess
import sys

import pytest


@pytest.mark.parametrize("plugin_names", [
    [],
    ["ExamplePlugin"],
    ["FirstPluginWithALongButReasonableClassName", "SecondPluginWithALongButReasonableClassName",
     "ThirdPluginWithALongButReasonableClassName"],
])
def test_active_plugin_header(tmp_path: Path, plugin_names: list[str]):
    """Collect a real session and verify the registered plugin names in its banner."""
    (tmp_path / "balderglob.py").write_text(
        "import balder\n" + "\n".join(f"class {name}(balder.BalderPlugin):\n    pass\n" for name in plugin_names),
        encoding="utf-8",
    )
    result = subprocess.run(
        [sys.executable, "-c", "from _balder.console.balder import console_balder; console_balder()",
         "--collect-only", "--working-dir", str(tmp_path)],
        capture_output=True, text=True, check=True, timeout=20,
    )
    lines = result.stdout.splitlines()
    closing_index = next(i for i, line in enumerate(lines[1:], 1) if line.startswith("+"))
    header = lines[:closing_index + 1]
    assert all(line.startswith(("+", "|")) and line.endswith(("+", "|")) for line in header)
    assert len({len(line) for line in header}) == 1
    plugin_rows = header[3:-1]
    assert plugin_rows and plugin_rows[0].startswith("|  plugins:")
    names = " ".join(row[1:-1].strip() for row in plugin_rows)
    expected = ", ".join(f"`{tmp_path.stem}.balderglob.{name}`" for name in plugin_names) or "none"
    assert names == f"plugins: {expected}"
    assert lines[closing_index + 1] == "Collect 0 Setups and 0 Scenarios"
