from aion.consciousness import assess


def test_claim_barrier_survives_high_average():
    values = {k: 0.8 for group in __import__('aion.consciousness', fromlist=['GROUPS']).GROUPS.values() for k in group}
    values["external_replication"] = 0.2
    result = assess(values)
    assert result["claim_barrier"]
    assert "不支持" in result["phenomenal_residual_statement"]
