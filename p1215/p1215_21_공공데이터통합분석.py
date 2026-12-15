import pandas as pd

from pathlib import Path

# 1. 기본 경로 설정
base_path = Path(__file__).resolve().parent

original_path = (
    base_path
    / "file"
    / "original (원본 자료)"
)

# 2. 원본 파일 경로
list_file = (
    original_path
    / "serviceList_original.csv"
)

detail_file = (
    original_path
    / "serviceDetail_original.csv"
)

support_file = (
    original_path
    / "supportConditions_original.csv"
)

# 3. 원본 파일 불러오기
list_df = pd.read_csv(
    list_file,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

detail_df = pd.read_csv(
    detail_file,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

support_df = pd.read_csv(
    support_file,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 4. 원본 자료 확인
print("===== 원본 자료 확인 =====")

source_data = {
    "기본정보": list_df,
    "상세정보": detail_df,
    "지원조건": support_df
}

expected_counts = {
    "기본정보": 22,
    "상세정보": 21,
    "지원조건": 50
}

for name, df in source_data.items():

    print(f"\n[{name}]")
    print("자료 수:", len(df))
    print("컬럼 수:", len(df.columns))

    duplicate_count = (
        df["서비스ID"].duplicated().sum()
    )

    empty_count = (
        df["서비스ID"]
        .str.strip()
        .eq("")
        .sum()
    )

    print("서비스ID 중복 수:", duplicate_count)
    print("서비스ID 빈값 수:", empty_count)

    if (
        duplicate_count != 0
        or empty_count != 0
        or len(df.columns) != expected_counts[name]
    ):

        raise SystemExit(
            f"{name} 원본 자료 검증 실패"
        )

# 5. 서비스ID 집합 비교
list_ids = set(list_df["서비스ID"])

detail_ids = set(detail_df["서비스ID"])

support_ids = set(support_df["서비스ID"])

all_ids_equal = (
    list_ids == detail_ids == support_ids
)

print("\n===== 서비스ID 비교 =====")

print("기본정보 ID 수:", len(list_ids))
print("상세정보 ID 수:", len(detail_ids))
print("지원조건 ID 수:", len(support_ids))

print("전체 서비스ID 일치:", all_ids_equal)

if not all_ids_equal:

    raise SystemExit(
        "서비스ID 불일치: 통합 중단"
    )

# 6. 전체 컬럼명 수집
all_columns = (
    list(list_df.columns)
    + list(detail_df.columns)
    + list(support_df.columns)
)

unique_columns = set(all_columns)

print("\n===== 전체 컬럼 구조 =====")

print("기본정보 컬럼:", len(list_df.columns))
print("상세정보 컬럼:", len(detail_df.columns))
print("지원조건 컬럼:", len(support_df.columns))

print("전체 컬럼 합계:", len(all_columns))

print(
    "중복 제외 컬럼 수:",
    len(unique_columns)
)

print(
    "중복된 컬럼 개수:",
    len(all_columns) - len(unique_columns)
)

# 7. 중복 컬럼 확인
column_results = []

for column in sorted(unique_columns):

    in_list = column in list_df.columns

    in_detail = column in detail_df.columns

    in_support = column in support_df.columns

    source_count = sum([
        in_list,
        in_detail,
        in_support
    ])

    if source_count >= 2:

        column_results.append({
            "컬럼명": column,
            "기본정보": in_list,
            "상세정보": in_detail,
            "지원조건": in_support,
            "존재파일수": source_count
        })

duplicate_columns_df = pd.DataFrame(
    column_results
)

print("\n===== 중복 컬럼 목록 =====")

print(
    duplicate_columns_df.to_string(index=False)
)

# 8. 출처 구분을 위한 컬럼명 변경
# 서비스ID는 연결 기준이므로 변경하지 않음

list_rename = {
    column: f"기본_{column}"
    for column in list_df.columns
    if column != "서비스ID"
}

detail_rename = {
    column: f"상세_{column}"
    for column in detail_df.columns
    if column != "서비스ID"
}

support_rename = {
    column: f"조건_{column}"
    for column in support_df.columns
    if column != "서비스ID"
}

list_temp = list_df.rename(
    columns=list_rename
)

detail_temp = detail_df.rename(
    columns=detail_rename
)

support_temp = support_df.rename(
    columns=support_rename
)

# 9. 기본정보와 상세정보 연결
merged_df = pd.merge(
    list_temp,
    detail_temp,
    on="서비스ID",
    how="inner",
    validate="one_to_one"
)

print("\n===== 1차 자료 통합 =====")

print("기본정보 + 상세정보")

print("통합 자료 수:", len(merged_df))

print("통합 컬럼 수:", len(merged_df.columns))

# 10. 지원조건 자료 연결
merged_df = pd.merge(
    merged_df,
    support_temp,
    on="서비스ID",
    how="inner",
    validate="one_to_one"
)

print("\n===== 2차 자료 통합 =====")

print("기본정보 + 상세정보 + 지원조건")

print("통합 자료 수:", len(merged_df))

print("통합 컬럼 수:", len(merged_df.columns))

print(
    "서비스ID 중복 수:",
    merged_df["서비스ID"].duplicated().sum()
)

# 11. 중복 컬럼 비교 함수
def compare_columns(
    left_column,
    right_column,
    column_name,
    source_name
):

    left = merged_df[left_column]

    right = merged_df[right_column]

    left_empty = left.str.strip().eq("")

    right_empty = right.str.strip().eq("")

    # 양쪽 모두 빈값
    both_empty = (
        left_empty & right_empty
    )

    # 왼쪽에만 정보 존재
    left_only = (
        ~left_empty & right_empty
    )

    # 오른쪽에만 정보 존재
    right_only = (
        left_empty & ~right_empty
    )

    # 양쪽 모두 정보 존재
    both_exist = (
        ~left_empty & ~right_empty
    )

    # 양쪽 내용이 동일
    same = (
        both_exist & left.eq(right)
    )

    # 양쪽 내용이 다름
    different = (
        both_exist & left.ne(right)
    )

    total = (
        both_empty.sum()
        + left_only.sum()
        + right_only.sum()
        + same.sum()
        + different.sum()
    )

    return {
        "비교대상": source_name,
        "컬럼명": column_name,
        "동일": int(same.sum()),
        "불일치": int(different.sum()),
        "왼쪽만존재": int(left_only.sum()),
        "오른쪽만존재": int(right_only.sum()),
        "양쪽빈값": int(both_empty.sum()),
        "합계": int(total),
        "검증": total == len(merged_df)
    }


# 12. 기본정보와 상세정보 공통 컬럼
common_columns = sorted(
    (
        set(list_df.columns)
        & set(detail_df.columns)
    )
    - {"서비스ID"}
)

comparison_results = []

for column in common_columns:

    result = compare_columns(
        f"기본_{column}",
        f"상세_{column}",
        column,
        "기본-상세"
    )

    comparison_results.append(result)

# 13. 기본정보와 지원조건 비교
comparison_results.append(
    compare_columns(
        "기본_서비스명",
        "조건_서비스명",
        "서비스명",
        "기본-조건"
    )
)

# 14. 상세정보와 지원조건 비교
comparison_results.append(
    compare_columns(
        "상세_서비스명",
        "조건_서비스명",
        "서비스명",
        "상세-조건"
    )
)

# 15. 중복 컬럼 비교 결과
comparison_df = pd.DataFrame(
    comparison_results
)

print("\n===== 중복 컬럼 비교 결과 =====")

print(
    comparison_df.to_string(index=False)
)

# 16. 불일치 자료 예시 확인
print("\n===== 컬럼별 불일치 자료 예시 =====")

for column in common_columns:

    left_column = f"기본_{column}"

    right_column = f"상세_{column}"

    left = merged_df[left_column]

    right = merged_df[right_column]

    different_condition = (
        left.str.strip().ne("")
        & right.str.strip().ne("")
        & left.ne(right)
    )

    different_df = merged_df[
        different_condition
    ]

    print(f"\n[{column}]")

    print("불일치 자료 수:", len(different_df))

    # 컬럼별 최대 3건 출력
    for _, row in different_df.head(3).iterrows():

        print("-" * 50)

        print("서비스ID:", row["서비스ID"])

        print(
            "서비스명:",
            row["기본_서비스명"]
        )

        print(
            "기본정보:",
            repr(row[left_column][:300])
        )

        print(
            "상세정보:",
            repr(row[right_column][:300])
        )

# 17. 관악구 자료 연결 확인
gwanak_df = merged_df[
    merged_df["기본_소관기관명"]
    .eq("서울특별시 관악구")
]

print("\n===== 관악구 통합 자료 확인 =====")

print("관악구 자료 수:", len(gwanak_df))

print(
    gwanak_df[
        [
            "서비스ID",
            "기본_서비스명",
            "기본_소관기관명"
        ]
    ].to_string(index=False)
)

# 18. 관악구 주요 상세정보 빈값 분석
print("\n===== 관악구 주요 상세정보 분석 =====")

check_columns = [
    "상세_선정기준",
    "상세_구비서류",
    "상세_공무원확인구비서류",
    "상세_본인확인필요구비서류",
    "상세_신청방법",
    "상세_접수기관명",
    "상세_온라인신청사이트URL",
    "상세_문의처"
]

for column in check_columns:

    empty_count = (
        gwanak_df[column]
        .str.strip()
        .eq("")
        .sum()
    )

    print(
        f"{column}: "
        f"정보 존재 {len(gwanak_df) - empty_count}건"
        f" / 빈값 {empty_count}건"
    )

# 19. 최종 검증
expected_column_count = (
    len(all_columns) - 2
)

count_equal = (
    len(merged_df)
    == len(list_df)
    == len(detail_df)
    == len(support_df)
)

column_equal = (
    len(merged_df.columns)
    == expected_column_count
)

merged_ids_equal = (
    set(merged_df["서비스ID"]) == list_ids
)

duplicate_count = (
    merged_df["서비스ID"].duplicated().sum()
)

comparison_check = (
    comparison_df["검증"].all()
)

final_check = all([
    all_ids_equal,
    count_equal,
    column_equal,
    merged_ids_equal,
    duplicate_count == 0,
    comparison_check
])

print("\n===== 최종 검증 결과 =====")

print("통합 자료 수:", len(merged_df))

print("통합 컬럼 수:", len(merged_df.columns))

print("전체 자료 수 일치:", count_equal)

print("예상 컬럼 수 일치:", column_equal)

print("통합 서비스ID 일치:", merged_ids_equal)

print("서비스ID 중복 수:", duplicate_count)

print("중복 컬럼 비교 검증:", comparison_check)

print("최종 검증 결과:", final_check)

if final_check:

    print("\n공공데이터 3종 통합 분석 정상 완료")

else:

    print("\n통합 자료 추가 확인 필요")

print("\n원본 파일 변경 없음")
print("새로운 CSV 파일 생성 없음")