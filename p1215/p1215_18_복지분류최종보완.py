import pandas as pd
from pathlib import Path
import runpy
import io
from contextlib import redirect_stdout
from datetime import datetime

# 1. 기본 경로 설정
base_path = Path(__file__).resolve().parent

previous_file = (
    base_path
    / "p1215_16_복지분야분류개선.py"
)

# 2. 16번 파일 존재 여부 확인
if not previous_file.exists():

    raise FileNotFoundError(
        f"16번 파일을 찾을 수 없습니다: {previous_file}"
    )

# 3. 16번 분류 결과 불러오기
with redirect_stdout(io.StringIO()):

    previous_result = runpy.run_path(
        str(previous_file)
    )

personal_df = previous_result["personal_df"].copy()

# 4. 복지 분야 목록 가져오기
category_keywords = previous_result["category_keywords"]

valid_categories = list(category_keywords.keys())

# 5. 수정 전 전체 자료 보존
before_df = personal_df.copy(deep=True)

# 6. 기본 자료 확인
print("===== 수정 전 기본 자료 확인 =====")

print("전체 자료 수:", len(personal_df))

print(
    "서비스ID 중복 수:",
    personal_df["서비스ID"].duplicated().sum()
)

print(
    "분류 후보 자료 수:",
    (personal_df["분류분야수"] > 0).sum()
)

# 7. 자동 분류 결과 보존
personal_df["자동분류후보"] = (
    personal_df["복지분야후보"]
)

personal_df["자동분류상태"] = (
    personal_df["분류상태"]
)

personal_df["자동분류분야수"] = (
    personal_df["분류분야수"]
)

# 8. 수정 관리용 컬럼 생성
personal_df["분류수정여부"] = "N"
personal_df["분류수정사유"] = ""
personal_df["분류수정일시"] = ""

# 공식 검증 전이므로 승인 상태가 아님
personal_df["검증상태"] = "검토대기"

# 9. 개별 분류 수정 기준 설정
correction_rules = {

    "135200005015": {

        "서비스명": "첫만남이용권 지원",

        "수정분야": [
            "출산·자녀교육"
        ],

        "수정사유": (
            "출산 지원 사업의 자동 분류 누락 보완"
        )
    },

    "134200000003": {

        "서비스명": "교육급여",

        "수정분야": [
            "출산·자녀교육"
        ],

        "수정사유": (
            "교육활동지원 관련 키워드로 발생한 "
            "의료 분야 오분류 수정"
        )
    },

    "SD0000016137": {

        "서비스명": "긴급복지 교육지원",

        "수정분야": [
            "출산·자녀교육",
            "긴급위기·빚조정"
        ],

        "수정사유": (
            "긴급복지 분야 유지 및 "
            "교육 지원 분야 추가"
        )
    }
}

# 10. 수정 이력 저장용 리스트
correction_history = []

# 수정 실패 자료 저장용 리스트
failed_corrections = []

# 11. 수정 일시 생성
modified_at = datetime.now().strftime(
    "%Y-%m-%d %H:%M:%S"
)

# 12. 서비스ID 기준 개별 분류 수정
print("\n===== 개별 분류 수정 작업 =====")

for service_id, rule in correction_rules.items():

    # 서비스ID가 일치하는 자료 검색
    condition = (
        personal_df["서비스ID"] == service_id
    )

    matched_df = personal_df[condition]

    # 수정 대상이 정확히 1건인지 확인
    if len(matched_df) != 1:

        failed_corrections.append(service_id)

        print("\n수정 실패:", service_id)
        print("검색된 자료 수:", len(matched_df))

        continue

    # 수정 대상 행 번호 가져오기
    row_index = matched_df.index[0]

    # 기존 서비스명 확인
    actual_name = personal_df.at[
        row_index,
        "서비스명"
    ]

    # 서비스명이 일치하지 않으면 수정 중단
    if actual_name != rule["서비스명"]:

        failed_corrections.append(service_id)

        print("\n서비스명 불일치:", service_id)
        print("예상 서비스명:", rule["서비스명"])
        print("실제 서비스명:", actual_name)

        continue

    # 수정 전 분류 결과 가져오기
    before_category = personal_df.at[
        row_index,
        "복지분야후보"
    ]

    # 수정할 복지 분야 가져오기
    new_categories = rule["수정분야"]

    # 등록된 복지 분야인지 확인
    if not all(
        category in valid_categories
        for category in new_categories
    ):

        failed_corrections.append(service_id)

        print("\n등록되지 않은 복지 분야:", service_id)

        continue

    # 중복 분야 제거
    new_categories = list(
        dict.fromkeys(new_categories)
    )

    # 수정 후 분류 문자열 생성
    after_category = " | ".join(
        new_categories
    )

    # 수정 후 분야 수 계산
    category_count = len(new_categories)

    # 수정 후 분류 상태 설정
    if category_count == 1:

        new_status = "단일 분야 후보"

    elif category_count >= 2:

        new_status = "복수 분야 후보"

    else:

        new_status = "추가 검토"

    # 13. 개별 자료 수정
    personal_df.at[
        row_index,
        "복지분야후보"
    ] = after_category

    personal_df.at[
        row_index,
        "분류분야수"
    ] = category_count

    personal_df.at[
        row_index,
        "분류상태"
    ] = new_status

    personal_df.at[
        row_index,
        "분류수정여부"
    ] = "Y"

    personal_df.at[
        row_index,
        "분류수정사유"
    ] = rule["수정사유"]

    personal_df.at[
        row_index,
        "분류수정일시"
    ] = modified_at

    # 14. 수정 이력 기록
    correction_history.append({

        "서비스ID": service_id,

        "서비스명": actual_name,

        "수정전분류": before_category,

        "수정후분류": after_category,

        "수정사유": rule["수정사유"],

        "수정일시": modified_at
    })

    # 15. 개별 수정 결과 출력
    print("\n서비스ID:", service_id)
    print("서비스명:", actual_name)

    print(
        "수정 전:",
        before_category or "미분류"
    )

    print(
        "수정 후:",
        after_category or "미분류"
    )

    print("수정 사유:", rule["수정사유"])
    print("수정 결과: 정상")

# 16. 수정 이력 데이터프레임 생성
history_df = pd.DataFrame(
    correction_history,
    columns=[
        "서비스ID",
        "서비스명",
        "수정전분류",
        "수정후분류",
        "수정사유",
        "수정일시"
    ]
)

print("\n===== 분류 수정 이력 =====")

print(
    history_df.to_string(index=False)
)

# 17. 수정 결과 확인
print("\n===== 수정 작업 결과 =====")

print("수정 요청 건수:", len(correction_rules))
print("수정 성공 건수:", len(history_df))
print("수정 실패 건수:", len(failed_corrections))

if failed_corrections:

    print("수정 실패 ID:", failed_corrections)

# 18. 수정 전후 상태별 자료 수 비교
before_counts = (
    before_df["분류상태"].value_counts()
)

after_counts = (
    personal_df["분류상태"].value_counts()
)

comparison_df = pd.DataFrame({

    "수정전": before_counts,

    "수정후": after_counts

}).fillna(0).astype(int)

comparison_df["증감"] = (
    comparison_df["수정후"]
    - comparison_df["수정전"]
)

print("\n===== 수정 전후 분류 상태 비교 =====")

print(comparison_df.to_string())

# 19. 복지 분야별 자료 수 비교
category_comparison = []

for category in valid_categories:

    before_count = before_df[
        before_df["복지분야후보"].str.contains(
            category,
            regex=False,
            na=False
        )
    ].shape[0]

    after_count = personal_df[
        personal_df["복지분야후보"].str.contains(
            category,
            regex=False,
            na=False
        )
    ].shape[0]

    category_comparison.append({

        "복지분야": category,

        "수정전": before_count,

        "수정후": after_count,

        "증감": after_count - before_count
    })

category_df = pd.DataFrame(
    category_comparison
)

print("\n===== 복지 분야별 수정 전후 비교 =====")

print(category_df.to_string(index=False))

# 20. 수정된 자료만 확인
modified_df = personal_df[
    personal_df["분류수정여부"] == "Y"
].copy()

print("\n===== 수정된 자료 최종 확인 =====")

print(
    modified_df[
        [
            "서비스ID",
            "서비스명",
            "자동분류후보",
            "복지분야후보",
            "분류상태",
            "검증상태"
        ]
    ].to_string(index=False)
)

# 21. 원본 22개 컬럼 보존 여부 확인
original_columns = [
    "등록일시",
    "부서명",
    "사용자구분",
    "상세조회URL",
    "서비스ID",
    "서비스명",
    "서비스목적요약",
    "서비스분야",
    "선정기준",
    "소관기관명",
    "소관기관유형",
    "소관기관코드",
    "수정일시",
    "신청기한",
    "신청기한유형",
    "신청방법",
    "전화문의",
    "접수기관",
    "조회수",
    "지원내용",
    "지원대상",
    "지원유형"
]

original_equal = before_df[
    original_columns
].equals(
    personal_df[original_columns]
)

# 22. 수정 대상 외 자료 변경 여부 확인
modified_ids = history_df["서비스ID"].tolist()

before_unchanged = before_df[
    ~before_df["서비스ID"].isin(modified_ids)
]

after_unchanged = personal_df[
    ~personal_df["서비스ID"].isin(modified_ids)
]

unchanged_equal = before_unchanged.equals(
    after_unchanged[before_df.columns]
)

# 23. 자동 분류 결과 보존 여부 확인
auto_category_equal = (
    before_df["복지분야후보"]
    .equals(personal_df["자동분류후보"])
)

auto_reason_equal = (
    before_df["분류근거"]
    .equals(personal_df["분류근거"])
)

auto_score_equal = (
    before_df["분류점수"]
    .equals(personal_df["분류점수"])
)

# 24. 분류 분야 수 검증
actual_category_counts = (
    personal_df["복지분야후보"]
    .apply(
        lambda text: len([
            category.strip()
            for category in text.split("|")
            if category.strip()
        ])
    )
)

category_count_equal = (
    actual_category_counts
    == personal_df["분류분야수"]
).all()

# 25. 전체 분류 후보 수 계산
before_classified = (
    before_df["분류분야수"] > 0
).sum()

after_classified = (
    personal_df["분류분야수"] > 0
).sum()

before_ratio = (
    before_classified / len(before_df) * 100
)

after_ratio = (
    after_classified / len(personal_df) * 100
)

# 26. 최종 검증 결과
print("\n===== 최종 검증 결과 =====")

print("수정 전 전체 자료 수:", len(before_df))
print("수정 후 전체 자료 수:", len(personal_df))

print(
    "전체 자료 수 일치:",
    len(before_df) == len(personal_df)
)

print(
    "서비스ID 중복 수:",
    personal_df["서비스ID"].duplicated().sum()
)

print("원본 22개 컬럼 일치:", original_equal)

print(
    "수정 대상 외 자료 일치:",
    unchanged_equal
)

print(
    "자동 분류 결과 보존:",
    auto_category_equal
)

print(
    "자동 분류 근거 보존:",
    auto_reason_equal
)

print(
    "자동 분류 점수 보존:",
    auto_score_equal
)

print(
    "분류 분야 수 일치:",
    category_count_equal
)

print("수정 전 분류 후보 수:", before_classified)
print("수정 후 분류 후보 수:", after_classified)

print(
    "수정 전 분야 연결 수:",
    before_df["분류분야수"].sum()
)

print(
    "수정 후 분야 연결 수:",
    personal_df["분류분야수"].sum()
)

print(
    f"수정 전 분류 후보 비율: {before_ratio:.2f}%"
)

print(
    f"수정 후 분류 후보 비율: {after_ratio:.2f}%"
)

# 27. 최종 정상 처리 여부
final_check = all([

    len(before_df) == len(personal_df),

    personal_df["서비스ID"].duplicated().sum() == 0,

    original_equal,

    unchanged_equal,

    auto_category_equal,

    auto_reason_equal,

    auto_score_equal,

    category_count_equal,

    len(failed_corrections) == 0,

    len(history_df) == len(correction_rules)
])

print("최종 검증 결과:", final_check)

if final_check:

    print("\n개별 복지 분야 수정 작업 정상 완료")

else:

    print("\n검증 오류 발생: 자료 확인 필요")