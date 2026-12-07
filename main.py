import sys
# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv

import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값.replace(",", ""))
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 분석하고_출력하기(남김, 설정):
    단위 = 설정["단위"]
    합계 = {}
    건수 = {}
    최대 = {}

    for 날짜, 분류, 값 in 남김:
        합계[분류] = 합계.get(분류, 0) + 값
        건수[분류] = 건수.get(분류, 0) + 1
        최대[분류] = max(최대.get(분류, 값), 값)

    for 제목, 결과, 표시단위 in [
        ("분류별 합계", 합계, 단위),
        ("분류별 건수", 건수, "건"),
        ("분류별 최댓값", 최대, 단위),
    ]:
        print()
        print("[%s]" % 제목)
        for 분류 in sorted(결과, key=lambda k: -결과[k]):
            print("  %-12s %10s %s" % (분류, format(결과[분류], ","), 표시단위))
    print()
    with open("결과.csv", "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계", "건수", "최댓값"])
        for 분류 in sorted(합계, key=lambda k: -합계[k]):
            쓰기.writerow([분류, 합계[분류], 건수[분류], 최대[분류]])

    print("결과.csv 파일 저장 완료")

    print("[분류별 지출 비율]")
    총지출 = sum(합계.values())
    if 총지출 > 0:
        for 분류 in sorted(합계, key=lambda k: -합계[k]):
            비율 = 합계[분류] / 총지출 * 100
            print("  %-12s %.1f%%" % (분류, 비율))
    else:
        print("계산할 지출이 없습니다")

    print()
    if 남김:
        전체합 = sum(값 for 날짜, 분류, 값 in 남김)
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def main():
    설정 = config.설정(sys.argv[1] if len(sys.argv) > 1 else None)
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    if len(sys.argv) > 2:
        검색어 = sys.argv[2]
        남김 = [
            (날짜, 분류, 값)
            for 날짜, 분류, 값 in 남김
            if 검색어 in 분류
        ]
        print("검색 항목:", 검색어)
        print("검색 결과: %d건" % len(남김))

    분석하고_출력하기(남김, 설정)


if __name__ == "__main__":
    main()