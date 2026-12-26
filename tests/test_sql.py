import pathlib
import subprocess
import sys

import pytest

pytest.importorskip("pixeltable_pgserver", reason="needs the small PostgreSQL package from requirements.txt")


def test_schema_and_queries_on_a_real_postgresql():
    script = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "check_sql.py"
    done = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=300)
    assert done.returncode == 0, done.stderr[-800:]
    assert "SQL and Python lineage agree on 48 clauses" in done.stdout
    assert "unexplained clauses: []" in done.stdout
    assert "rejected: insert or update" in done.stdout
