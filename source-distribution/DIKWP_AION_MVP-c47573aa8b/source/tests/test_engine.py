import tempfile
from pathlib import Path

from aion.storage import connect
from aion.seed import load_seed
from aion.engine import evidence_posterior, crowd_probability


def test_evidence_posterior_is_bounded():
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as d:
        conn = connect(Path(d) / "t.db")
        load_seed(conn, root / "data")
        p, audit = evidence_posterior(conn, "Q-AC3-2030")
        assert 0 < p < 1
        assert audit["contributions"]


def test_crowd_probability_exists():
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as d:
        conn = connect(Path(d) / "t.db")
        load_seed(conn, root / "data")
        p, details = crowd_probability(conn, "Q-WEEK-2028")
        assert p is not None and 0 < p < 1
        assert len(details) >= 2
