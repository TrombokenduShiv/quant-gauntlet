import zipfile

import pytest

from gauntlet_core.klines import parse_zip, qc_problems, to_ms

GOOD = {"open": 10.0, "high": 12.0, "low": 9.0, "close": 11.0, "quote_volume": 5.0}


def test_time_units():
    assert to_ms(1733011200000) == 1733011200000
    assert to_ms(1735689600000000) == 1735689600000
    with pytest.raises(ValueError):
        to_ms(1733011200)  # seconds: refuse to guess


def test_good_row():
    assert qc_problems(GOOD) == []


def test_canaries():
    assert qc_problems(GOOD | {"high": 10.5}) == ["high"]
    assert "price" in qc_problems(GOOD | {"low": 0.0})
    assert qc_problems(GOOD | {"quote_volume": 0.0}) == ["volume"]


@pytest.mark.parametrize("bad", [-100_000_000_000, 17_000_000_000.0])
def test_bad_stamps(bad):
    with pytest.raises(ValueError):
        to_ms(bad)


@pytest.mark.parametrize("value", [float("nan"), float("inf")])
def test_nonfinite(value):
    assert qc_problems(GOOD | {"high": value}) == ["nonfinite"]


def test_intraday_row_rejected(tmp_path):
    path = tmp_path / "x.zip"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("a.csv", "1704070800000,10,12,9,11,1,0,100,1,0,0,0\n")
    with pytest.raises(ValueError):
        parse_zip(path)
