from aion.scenario import run_simulation


def test_simulation_reproducible():
    a = run_simulation(n=100, seed=7)
    b = run_simulation(n=100, seed=7)
    assert a == b
    assert abs(sum(a["scenario_distribution"].values()) - 1.0) < 1e-9
