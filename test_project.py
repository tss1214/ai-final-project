import pytest
import config
from main import 읽기, 정제

설정 = config.DOMAINS["가계부"]


def test_정상_행은_남는다():
    행들 = [{"날짜": "2026-03-01", "항목": "식비", "금액": "15000"}]
    남김, 버림 = 정제(행들, 설정)
    assert 남김 == [("2026-03-01", "식비", 15000)]
    assert sum(버림.values()) == 0


def test_빈칸은_버린다():
    행들 = [{"날짜": "2026-03-01", "항목": "식비", "금액": ""}]
    남김, 버림 = 정제(행들, 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


@pytest.mark.parametrize("값, 남는가", [
    ("-1", False), ("0", True), ("99999", True),
    ("100000", True), ("100001", False),
])
def test_경계값을_올바르게_처리한다(값, 남는가):
    행들 = [{"날짜": "2026-03-01", "항목": "식비", "금액": 값}]
    남김, 버림 = 정제(행들, 설정)
    assert (len(남김) == 1) == 남는가


def test_천단위_쉼표를_처리한다():
    행들 = [{"날짜": "2026-03-01", "항목": "식비", "금액": "35,000"}]
    남김, 버림 = 정제(행들, 설정)
    assert 남김 == [("2026-03-01", "식비", 35000)]
    assert sum(버림.values()) == 0


def test_없는_파일은_오류가_발생한다(tmp_path):
    with pytest.raises(FileNotFoundError):
        읽기(tmp_path / "없는파일.csv")