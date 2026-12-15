import pandas as pd
from pathlib import Path
import runpy
import io
from contextlib import redirect_stdout

# 1. 기본 경로 설정
base_path = Path(__file__).resolve().parent

# 2. 16번 파일 경로 설정
previous_file = (
    base_path
    / "p1215_16_복지분야분류개선.py"
)

# 3. 16번 파일 존재 여부 확인
if not previous_file.exists():
    raise FileNotFoundError(
        f"16번 파일을 찾을 수 없습니다: {previous_file}"
    )

# 4. 16번 코드 실행 및 결과 가져오기
# 기존 16번의 출력 내용은 화면에 표시하지 않음
with redirect_stdout(io.StringIO()):

    previous_result = runpy.run_path(
        str(previous_file)
    )

# 5. 16번 분류 완료 데이터 가져오기
personal_df = previous_result["personal_df"].copy()

# 6. 공백 제거 함수 가져오기
normalize_text = previous_result["normalize_text"]

# 7. 기본 자료 확인
print("===== 전체 자료 확인 =====")

print("16번 파일:", previous_file.name)
print("검증 대상 자료 수:", len(personal_df))

print(
    "서비스ID 중복 수:",
    personal_df["서비스ID"].duplicated().sum()
)

print(
    "전체 분류 후보 자료 수:",
    (personal_df["분류분야수"] > 0).sum()
)

# 8. 핵심 복지사업 검증 기준 설정
# 검색명, 기대 분야, 소관기관
test_services = [

    {
        "검색명": "생계급여",
        "기대분야": "식료품·생활지원",
        "소관기관": "보건복지부"
    },

    {
        "검색명": "의료급여",
        "기대분야": "의료·건강·돌봄",
        "소관기관": "보건복지부"
    },

    {
        "검색명": "주거급여",
        "기대분야": "주거·집수리",
        "소관기관": "국토교통부"
    },

    {
        "검색명": "교육급여",
        "기대분야": "출산·자녀교육",
        "소관기관": "교육부"
    },

    {
        "검색명": "기초연금",
        "기대분야": "식료품·생활지원",
        "소관기관": "보건복지부"
    },

    {
        "검색명": "장애인연금",
        "기대분야": "식료품·생활지원",
        "소관기관": "보건복지부"
    },

    {
        "검색명": "전기요금복지할인",
        "기대분야": "공과금·통신비",
        "소관기관": "한국전력공사"
    },

    {
        "검색명": "서울특별시 수도요금 감면",
        "기대분야": "공과금·통신비",
        "소관기관": "서울특별시"
    },

    {
        "검색명": "취약계층 통신요금감면",
        "기대분야": "공과금·통신비",
        "소관기관": "과학기술정보통신부"
    },

    {
        "검색명": "에너지바우처",
        "기대분야": "공과금·통신비",
        "소관기관": "기후에너지환경부"
    },

    {
        "검색명": "긴급복지",
        "기대분야": "긴급위기·빚조정",
        "소관기관": "보건복지부"
    },

    {
        "검색명": "첫만남이용권",
        "기대분야": "출산·자녀교육",
        "소관기관": "보건복지부"
    }
]

# 9. 검색용 서비스명 생성
personal_df["검색용서비스명"] = (
    personal_df["서비스명"]
    .apply(normalize_text)
)

# 10. 검증 결과 저장용 리스트
verification_results = []

# 11. 핵심 복지사업 검색 및 검증
for test in test_services:

    keyword = normalize_text(test["검색명"])
    expected = test["기대분야"]
    agency = test["소관기관"]

    # 서비스명 및 소관기관 검색
    result = personal_df[
        (
            personal_df["검색용서비스명"]
            .str.contains(
                keyword,
                regex=False,
                na=False
            )
        )
        &
        (
            personal_df["소관기관명"] == agency
        )
    ].copy()

    print("\n" + "=" * 60)
    print("검증 대상:", test["검색명"])
    print("소관기관:", agency)
    print("기대 복지 분야:", expected)
    print("검색 자료 수:", len(result))

    # 검색 결과가 없는 경우
    if result.empty:

        print("검증 결과: 자료 없음")

        verification_results.append({
            "검증대상": test["검색명"],
            "서비스ID": "",
            "서비스명": "",
            "소관기관명": agency,
            "기대분야": expected,
            "실제분류": "",
            "검증결과": "자료 없음"
        })

        continue

    # 검색된 사업별 분류 결과 확인
    for index, row in result.iterrows():

        actual = row["복지분야후보"]

        actual_categories = [
            category.strip()
            for category in actual.split("|")
            if category.strip()
        ]

        # 검증 결과 판단
        if not actual_categories:

            status = "분류 누락"

        elif expected in actual_categories:

            if len(actual_categories) == 1:
                status = "정상 분류 후보"

            else:
                status = "복수 분야 검토"

        else:

            status = "분류 불일치"

        # 개별 사업 검증 결과 출력
        print("\n서비스ID:", row["서비스ID"])
        print("서비스명:", row["서비스명"])
        print("기존 서비스분야:", row["서비스분야"])
        print("기대 복지 분야:", expected)
        print("실제 분류:", actual or "미분류")
        print("분류 점수:", row["분류점수"])
        print("분류 근거:", row["분류근거"])
        print("검토 사항:", row["검토사항"])
        print("검증 결과:", status)

        # 검증 결과 저장
        verification_results.append({
            "검증대상": test["검색명"],
            "서비스ID": row["서비스ID"],
            "서비스명": row["서비스명"],
            "소관기관명": row["소관기관명"],
            "기대분야": expected,
            "실제분류": actual,
            "검증결과": status
        })

# 12. 검증 결과 데이터프레임 생성
verification_df = pd.DataFrame(
    verification_results
)

# 13. 전체 검증 결과 출력
print("\n===== 핵심 복지사업 전체 검증 결과 =====")

print(
    verification_df[
        [
            "서비스명",
            "기대분야",
            "실제분류",
            "검증결과"
        ]
    ].to_string(index=False)
)

# 14. 검증 결과별 자료 수
print("\n===== 검증 결과별 자료 수 =====")

print(
    verification_df["검증결과"]
    .value_counts()
    .to_string()
)

# 15. 정상 분류 후보 자료
normal_df = verification_df[
    verification_df["검증결과"] == "정상 분류 후보"
]

# 16. 복수 분야 검토 자료
multiple_df = verification_df[
    verification_df["검증결과"] == "복수 분야 검토"
]

# 17. 분류 불일치 자료
wrong_df = verification_df[
    verification_df["검증결과"] == "분류 불일치"
]

# 18. 분류 누락 자료
missing_df = verification_df[
    verification_df["검증결과"] == "분류 누락"
]

# 19. 검색 자료 없음
not_found_df = verification_df[
    verification_df["검증결과"] == "자료 없음"
]

# 20. 개선이 필요한 자료 출력
print("\n===== 분류 개선 필요 자료 =====")

problem_df = verification_df[
    verification_df["검증결과"].isin([
        "분류 불일치",
        "분류 누락",
        "자료 없음"
    ])
]

if problem_df.empty:

    print("분류 누락 및 불일치 자료가 없습니다.")

else:

    print(
        problem_df[
            [
                "검증대상",
                "서비스명",
                "기대분야",
                "실제분류",
                "검증결과"
            ]
        ].to_string(index=False)
    )

# 21. 검증 대상별 결과 확인
print("\n===== 검증 대상별 결과 =====")

print(
    pd.crosstab(
        verification_df["검증대상"],
        verification_df["검증결과"]
    ).to_string()
)

# 22. 최종 결과 계산
found_count = (
    len(verification_df) - len(not_found_df)
)

matched_count = (
    len(normal_df) + len(multiple_df)
)

if found_count > 0:

    match_ratio = (
        matched_count / found_count * 100
    )

else:

    match_ratio = 0

# 23. 최종 검증 결과
print("\n===== 최종 검증 결과 =====")

print("검증 대상 종류 수:", len(test_services))
print("전체 검증 결과 수:", len(verification_df))
print("검색된 사업 검증 건수:", found_count)

print("정상 분류 후보:", len(normal_df))
print("복수 분야 검토:", len(multiple_df))
print("분류 불일치:", len(wrong_df))
print("분류 누락:", len(missing_df))
print("자료 없음:", len(not_found_df))

print("기대 분야 포함 건수:", matched_count)

print(
    f"기대 분야 포함 비율: {match_ratio:.2f}%"
)

# 24. 검증 결과 합계 확인
total_count = (
    len(normal_df)
    + len(multiple_df)
    + len(wrong_df)
    + len(missing_df)
    + len(not_found_df)
)

print(
    "검증 결과 수 일치 여부:",
    total_count == len(verification_df)
)