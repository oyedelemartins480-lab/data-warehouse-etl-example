from etl import pipeline


def test_report():
    assert pipeline()[0] == ("2026-01", "Electronics", 4500)
    assert len(pipeline()) == 4
