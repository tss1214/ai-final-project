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


def test_검색_기능(monkeypatch, tmp_path, capsys):
    import main
    import sys

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["main.py", "가계부", "식비"])
    monkeypatch.setattr(main, "읽기", lambda 경로: [
        {"날짜": "2026-03-01", "항목": "식비", "금액": "15000"},
        {"날짜": "2026-03-02", "항목": "교통", "금액": "5000"},
    ])

    main.main()
    출력 = capsys.readouterr().out

    assert "검색 결과: 1건" in 출력
    assert "15,000" in 출력
    assert "교통" not in 출력


def test_CSV_저장_기능(monkeypatch, tmp_path):
    import csv
    from main import 분석하고_출력하기

    monkeypatch.chdir(tmp_path)

    남김 = [
        ("2026-03-01", "식비", 15000),
        ("2026-03-02", "식비", 5000),
        ("2026-03-03", "교통", 3000),
    ]

    분석하고_출력하기(남김, 설정)

    경로 = tmp_path / "결과.csv"
    assert 경로.exists()

    with open(경로, encoding="utf-8-sig") as f:
        결과 = list(csv.reader(f))

    assert 결과 == [
        ["분류", "합계", "건수", "최댓값"],
        ["식비", "20000", "2", "15000"],
        ["교통", "3000", "1", "3000"],
    ]
