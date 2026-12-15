import os
import math
import requests
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv

# 1. 기본 경로 설정
base_path = Path(__file__).resolve().parent

original_path = (
    base_path
    / "file"
    / "original (원본 자료)"
)

# 2. 환경변수 불러오기
load_dotenv(base_path / ".env")

service_key = os.getenv(
    "SERVICE_KEY", ""
).strip()

if not service_key:

    raise ValueError(
        ".env 파일의 SERVICE_KEY를 확인하세요."
    )

# 3. 지원조건 API 주소
url = (
    "https://api.odcloud.kr"
    "/api/gov24/v3/supportConditions"
)

# 4. 페이지당 수집 자료 수
per_page = 1000

# 5. 지원조건 코드 목록
condition_columns = [
    "JA0101",
    "JA0102",
    "JA0110",
    "JA0111",
    "JA0201",
    "JA0202",
    "JA0203",
    "JA0204",
    "JA0205",
    "JA0301",
    "JA0302",
    "JA0303",
    "JA0313",
    "JA0314",
    "JA0315",
    "JA0316",
    "JA0317",
    "JA0318",
    "JA0319",
    "JA0320",
    "JA0322",
    "JA0326",
    "JA0327",
    "JA0328",
    "JA0329",
    "JA0330",
    "JA0401",
    "JA0402",
    "JA0403",
    "JA0404",
    "JA0410",
    "JA0411",
    "JA0412",
    "JA0413",
    "JA0414",
    "JA1101",
    "JA1102",
    "JA1103",
    "JA1201",
    "JA1202",
    "JA1299",
    "JA2101",
    "JA2102",
    "JA2103",
    "JA2201",
    "JA2202",
    "JA2203",
    "JA2299"
]

# 6. 전체 예상 컬럼
expected_columns = condition_columns + [
    "서비스ID",
    "서비스명"
]

# 7. 원본 파일 경로
list_file = (
    original_path
    / "serviceList_original.csv"
)

detail_file = (
    original_path
    / "serviceDetail_original.csv"
)

save_path = (
    original_path
    / "supportConditions_original.csv"
)

# 8. 기존 파일 확인
if not list_file.exists():

    raise FileNotFoundError(
        "기본정보 원본 파일이 없습니다."
    )

if not detail_file.exists():

    raise FileNotFoundError(
        "상세정보 원본 파일이 없습니다."
    )

# 기존 원본 덮어쓰기 방지
if save_path.exists():

    raise SystemExit(
        "지원조건 원본 파일이 이미 존재합니다. "
        "덮어쓰지 않고 작업을 중단합니다."
    )

# 9. API 호출 함수
def get_api_data(page):

    params = {
        "page": page,
        "perPage": per_page,
        "returnType": "JSON",
        "serviceKey": service_key
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=60
        )

    except requests.RequestException:

        raise SystemExit(
            f"{page}페이지 API 연결 오류"
        )

    if response.status_code != 200:

        raise SystemExit(
            f"{page}페이지 호출 실패: "
            f"HTTP {response.status_code}"
        )

    try:

        result = response.json()

    except ValueError:

        raise SystemExit(
            f"{page}페이지 JSON 변환 실패"
        )

    return result


# 10. 첫 번째 페이지 호출
print("===== 지원조건 전체 수집 시작 =====")

first_result = get_api_data(1)

total_count = first_result["totalCount"]

if total_count <= 0:

    raise SystemExit(
        "수집할 자료가 없습니다."
    )

total_pages = math.ceil(
    total_count / per_page
)

print("API 전체 자료 수:", total_count)
print("페이지당 수집 수:", per_page)
print("전체 페이지 수:", total_pages)

# 11. 전체 자료 저장용 리스트
all_data = []

# 12. 페이지별 자료 수집
for page in range(1, total_pages + 1):

    if page == 1:

        result = first_result

    else:

        result = get_api_data(page)

    # 전체 자료 수 변경 확인
    if result.get("totalCount") != total_count:

        raise SystemExit(
            "수집 중 전체 자료 수가 변경되었습니다."
        )

    # 페이지 번호 확인
    if result.get("page") != page:

        raise SystemExit(
            f"{page}페이지 번호 불일치"
        )

    page_data = result.get("data", [])

    # 예상 수집 자료 수
    expected_count = min(
        per_page,
        total_count - (page - 1) * per_page
    )

    # 페이지별 자료 수 확인
    if len(page_data) != expected_count:

        raise SystemExit(
            f"{page}페이지 자료 수 불일치"
        )

    if len(page_data) != result.get("currentCount"):

        raise SystemExit(
            f"{page}페이지 응답 자료 수 불일치"
        )

    # 컬럼 구조 확인
    for row in page_data:

        if set(row.keys()) != set(expected_columns):

            raise SystemExit(
                f"{page}페이지 컬럼 구조 불일치"
            )

    all_data.extend(page_data)

    print(
        f"{page}/{total_pages}페이지 수집 완료"
        f" | 현재 {len(page_data):,}건"
        f" | 누적 {len(all_data):,}건"
    )

# 13. 데이터프레임 생성
# dtype=object로 원본 값의 자료형 유지
df = pd.DataFrame(
    all_data,
    columns=expected_columns,
    dtype=object
)

# 14. 전체 수집 결과
print("\n===== 전체 지원조건 수집 결과 =====")

print("API 전체 자료 수:", total_count)
print("실제 수집 자료 수:", len(df))
print("전체 컬럼 수:", len(df.columns))

print(
    "지원조건 코드 컬럼 수:",
    len(condition_columns)
)

# 15. 서비스ID 검증
duplicate_count = (
    df["서비스ID"].duplicated().sum()
)

empty_id_count = (
    df["서비스ID"]
    .fillna("")
    .astype(str)
    .str.strip()
    .eq("")
    .sum()
)

print("서비스ID 중복 수:", duplicate_count)
print("서비스ID 빈 자료 수:", empty_id_count)

# 16. 전체 수집 검증
count_equal = (
    len(df) == total_count
)

column_equal = (
    list(df.columns) == expected_columns
)

collection_check = all([
    count_equal,
    column_equal,
    len(df.columns) == 50,
    len(condition_columns) == 48,
    duplicate_count == 0,
    empty_id_count == 0
])

print("전체 자료 수 일치:", count_equal)
print("전체 컬럼 구조 일치:", column_equal)
print("수집 자료 검증 결과:", collection_check)

if not collection_check:

    raise SystemExit(
        "수집 자료 검증 실패: 저장 중단"
    )

# 17. 전체 지원조건 값 분석
print("\n===== 전체 지원조건 값 분석 =====")

condition_results = []

for column in condition_columns:

    original_values = [
        row[column]
        for row in all_data
    ]

    # Y 자료 수
    y_count = sum(
        value == "Y"
        for value in original_values
    )

    # N 자료 수
    n_count = sum(
        value == "N"
        for value in original_values
    )

    # None 자료 수
    none_count = sum(
        value is None
        for value in original_values
    )

    # 빈 문자열 자료 수
    blank_count = sum(
        isinstance(value, str)
        and value.strip() == ""
        for value in original_values
    )

    # 나머지 값의 자료 수
    other_count = (
        len(original_values)
        - y_count
        - n_count
        - none_count
        - blank_count
    )

    condition_results.append({
        "조건코드": column,
        "전체": len(original_values),
        "Y": y_count,
        "N": n_count,
        "None": none_count,
        "빈문자열": blank_count,
        "기타값": other_count
    })

condition_df = pd.DataFrame(
    condition_results
)

print(
    condition_df.to_string(index=False)
)

# 18. 지원조건별 실제 값 종류
print("\n===== 지원조건별 실제 값 종류 =====")

for column in condition_columns:

    display_values = pd.Series([
        f"{type(row[column]).__name__}: "
        f"{row[column]!r}"
        for row in all_data
    ])

    print(f"\n[{column}]")

    print(
        display_values
        .value_counts()
        .to_string()
    )

# 19. 연령 조건 분석
print("\n===== 연령 조건 분석 =====")

age_start = pd.to_numeric(
    df["JA0110"],
    errors="coerce"
)

age_end = pd.to_numeric(
    df["JA0111"],
    errors="coerce"
)

print(
    "대상연령 시작 빈 자료 수:",
    age_start.isna().sum()
)

print(
    "대상연령 종료 빈 자료 수:",
    age_end.isna().sum()
)

print(
    "대상연령 시작 0인 자료 수:",
    age_start.eq(0).sum()
)

print(
    "대상연령 종료 120인 자료 수:",
    age_end.eq(120).sum()
)

print(
    "대상연령 종료 200인 자료 수:",
    age_end.eq(200).sum()
)

print(
    "대상연령 종료 999인 자료 수:",
    age_end.eq(999).sum()
)

# 20. 연령 조건 검토 후보
age_review_condition = (
    (age_start > age_end)
    | (age_start < 0)
    | (age_end < 0)
    | (age_start > 120)
    | (age_end > 120)
    | (age_start.isna() != age_end.isna())
    | (
        df["JA0110"].notna()
        & age_start.isna()
    )
    | (
        df["JA0111"].notna()
        & age_end.isna()
    )
)

age_review_df = df[
    age_review_condition
].copy()

print(
    "\n연령 조건 추가 검토 후보 수:",
    len(age_review_df)
)

print(
    age_review_df[
        [
            "서비스ID",
            "서비스명",
            "JA0110",
            "JA0111"
        ]
    ].head(30).to_string(index=False)
)

# 21. 기존 원본 자료 불러오기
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

# 22. 서비스ID 집합 생성
list_ids = set(
    list_df["서비스ID"]
)

detail_ids = set(
    detail_df["서비스ID"]
)

support_ids = set(
    df["서비스ID"].astype(str)
)

# 23. 세 종류의 공통 서비스ID
common_ids = (
    list_ids
    & detail_ids
    & support_ids
)

all_ids_equal = (
    list_ids == detail_ids == support_ids
)

# 24. 전체 서비스ID 비교
print("\n===== 세 종류의 API 비교 =====")

print("기본정보 자료 수:", len(list_df))
print("상세정보 자료 수:", len(detail_df))
print("지원조건 자료 수:", len(df))

print(
    "기본정보 서비스ID 중복 수:",
    list_df["서비스ID"].duplicated().sum()
)

print(
    "상세정보 서비스ID 중복 수:",
    detail_df["서비스ID"].duplicated().sum()
)

print(
    "지원조건 서비스ID 중복 수:",
    duplicate_count
)

print(
    "기본정보에만 있고 지원조건에 없는 ID:",
    len(list_ids - support_ids)
)

print(
    "상세정보에만 있고 지원조건에 없는 ID:",
    len(detail_ids - support_ids)
)

print(
    "지원조건에 있고 기본정보에 없는 ID:",
    len(support_ids - list_ids)
)

print(
    "지원조건에 있고 상세정보에 없는 ID:",
    len(support_ids - detail_ids)
)

print(
    "세 종류의 공통 서비스ID 수:",
    len(common_ids)
)

print(
    "세 종류의 전체 서비스ID 일치:",
    all_ids_equal
)

# 25. 지원조건 원본 저장
original_path.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    save_path,
    index=False,
    encoding="utf-8-sig",
    mode="x"
)

print("\n===== 지원조건 원본 저장 =====")

print("저장 파일:", save_path)

# 26. 저장된 파일 다시 불러오기
saved_df = pd.read_csv(
    save_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 27. 저장 전후 전체 자료 비교
compare_df = (
    df.fillna("")
    .astype(str)
    .reset_index(drop=True)
)

saved_compare_df = (
    saved_df.reset_index(drop=True)
)

saved_equal = compare_df.equals(
    saved_compare_df
)

# 28. 최종 저장 검증
print("\n===== 최종 저장 검증 =====")

print("수집 자료 수:", len(df))
print("저장 자료 수:", len(saved_df))
print("저장 컬럼 수:", len(saved_df.columns))

print(
    "저장 자료 수 일치:",
    len(df) == len(saved_df)
)

print(
    "저장 서비스ID 중복 수:",
    saved_df["서비스ID"].duplicated().sum()
)

print(
    "저장 전후 전체 내용 일치:",
    saved_equal
)

print(
    "세 종류의 전체 서비스ID 일치:",
    all_ids_equal
)

# 29. 최종 검증
final_check = all([
    collection_check,
    len(df) == len(saved_df),
    list(saved_df.columns) == expected_columns,
    saved_df["서비스ID"].duplicated().sum() == 0,
    saved_equal
])

print("최종 검증 결과:", final_check)

if final_check:

    print(
        "\n지원조건 전체 수집 및 저장 정상 완료"
    )

else:

    print(
        "\n지원조건 저장 검증 오류: 확인 필요"
    )

if all_ids_equal and final_check:

    print(
        "\n공공데이터 API 3종 원본 수집 완료"
    )

else:

    print(
        "\n세 종류의 자료 연결 전 추가 검증 필요"
    )