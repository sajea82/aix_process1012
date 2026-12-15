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

service_key = os.getenv("SERVICE_KEY", "").strip()

if not service_key:

    raise ValueError(
        ".env 파일의 SERVICE_KEY를 확인하세요."
    )

# 3. API 주소 설정
url = (
    "https://api.odcloud.kr"
    "/api/gov24/v3/serviceDetail"
)

# 4. 페이지당 수집 자료 수
per_page = 1000

# 5. 예상 컬럼 목록
expected_columns = [
    "공무원확인구비서류",
    "구비서류",
    "문의처",
    "법령",
    "본인확인필요구비서류",
    "서비스ID",
    "서비스명",
    "서비스목적",
    "선정기준",
    "소관기관명",
    "수정일시",
    "신청기한",
    "신청기한유형",
    "신청방법",
    "온라인신청사이트URL",
    "자치법규",
    "접수기관명",
    "지원내용",
    "지원대상",
    "지원유형",
    "행정규칙"
]

# 6. API 호출 함수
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
            f"{page}페이지 연결 오류"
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


# 7. 첫 번째 페이지 호출
print("===== 상세정보 전체 수집 시작 =====")

first_result = get_api_data(1)

total_count = first_result["totalCount"]

total_pages = math.ceil(
    total_count / per_page
)

print("API 전체 자료 수:", total_count)
print("페이지당 수집 수:", per_page)
print("전체 페이지 수:", total_pages)

# 8. 전체 자료 저장용 리스트
all_data = []

# 9. 페이지별 자료 수집
for page in range(1, total_pages + 1):

    # 첫 페이지는 이미 수집한 자료 사용
    if page == 1:

        result = first_result

    else:

        result = get_api_data(page)

    # 전체 자료 수 변경 여부 확인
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

    # 예상 페이지 자료 수 계산
    expected_count = min(
        per_page,
        total_count - (page - 1) * per_page
    )

    # 페이지별 자료 수 검증
    if len(page_data) != expected_count:

        raise SystemExit(
            f"{page}페이지 자료 수 불일치"
        )

    if len(page_data) != result.get("currentCount"):

        raise SystemExit(
            f"{page}페이지 응답 자료 수 불일치"
        )

    # 각 자료의 컬럼 구조 확인
    for row in page_data:

        if set(row.keys()) != set(expected_columns):

            raise SystemExit(
                f"{page}페이지 컬럼 구조 불일치"
            )

    # 전체 자료에 추가
    all_data.extend(page_data)

    print(
        f"{page}/{total_pages}페이지 수집 완료"
        f" | 현재 {len(page_data):,}건"
        f" | 누적 {len(all_data):,}건"
    )

# 10. 데이터프레임 생성
df = pd.DataFrame(all_data)

# 컬럼 순서 통일
df = df[expected_columns]

# 11. 전체 수집 결과 확인
print("\n===== 전체 상세정보 수집 결과 =====")

print("API 전체 자료 수:", total_count)
print("실제 수집 자료 수:", len(df))
print("컬럼 수:", len(df.columns))

# 12. 서비스ID 검증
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

# 13. 기본 검증
count_equal = len(df) == total_count

column_equal = (
    list(df.columns) == expected_columns
)

collection_check = all([
    count_equal,
    column_equal,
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

# 14. 컬럼별 빈 자료 분석
print("\n===== 전체 컬럼별 빈 자료 분석 =====")

empty_results = []

for column in df.columns:

    empty_count = (
        df[column]
        .fillna("")
        .astype(str)
        .str.strip()
        .eq("")
        .sum()
    )

    empty_ratio = (
        empty_count / len(df) * 100
    )

    empty_results.append({
        "컬럼명": column,
        "전체자료수": len(df),
        "정보존재수": len(df) - empty_count,
        "빈자료수": empty_count,
        "빈자료비율": round(empty_ratio, 2)
    })

empty_df = pd.DataFrame(empty_results)

print(empty_df.to_string(index=False))

# 15. 기본정보 원본 파일 경로
list_file = (
    original_path
    / "serviceList_original.csv"
)

# 16. 기본정보 파일 확인
if not list_file.exists():

    raise FileNotFoundError(
        "serviceList_original.csv 파일이 없습니다."
    )

# 17. 기본정보 불러오기
list_df = pd.read_csv(
    list_file,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 18. 서비스ID 집합 생성
list_ids = set(
    list_df["서비스ID"]
)

detail_ids = set(
    df["서비스ID"].astype(str)
)

# 19. 기본정보와 상세정보 비교
common_ids = list_ids & detail_ids

list_only_ids = list_ids - detail_ids

detail_only_ids = detail_ids - list_ids

print("\n===== 기본정보와 상세정보 비교 =====")

print("기본정보 자료 수:", len(list_df))
print("상세정보 자료 수:", len(df))

print(
    "기본정보 서비스ID 중복 수:",
    list_df["서비스ID"].duplicated().sum()
)

print("공통 서비스ID 수:", len(common_ids))
print("기본정보에만 존재:", len(list_only_ids))
print("상세정보에만 존재:", len(detail_only_ids))

print(
    "전체 서비스ID 일치:",
    list_ids == detail_ids
)

# 20. 불일치 자료 확인
if list_only_ids:

    print("\n===== 기본정보에만 존재하는 자료 =====")

    print(
        list_df[
            list_df["서비스ID"].isin(list_only_ids)
        ][
            [
                "서비스ID",
                "서비스명",
                "소관기관명"
            ]
        ].head(20).to_string(index=False)
    )

if detail_only_ids:

    print("\n===== 상세정보에만 존재하는 자료 =====")

    print(
        df[
            df["서비스ID"].isin(detail_only_ids)
        ][
            [
                "서비스ID",
                "서비스명",
                "소관기관명"
            ]
        ].head(20).to_string(index=False)
    )

# 21. 상세정보 저장 경로
original_path.mkdir(
    parents=True,
    exist_ok=True
)

save_path = (
    original_path
    / "serviceDetail_original.csv"
)

# 기존 원본 파일 덮어쓰기 방지
if save_path.exists():

    raise SystemExit(
        "기존 상세정보 원본 파일이 존재합니다. "
        "덮어쓰지 않고 작업을 중단합니다."
    )

# 22. 상세정보 원본 저장
df.to_csv(
    save_path,
    index=False,
    encoding="utf-8-sig"
)

print("\n===== 상세정보 원본 저장 =====")

print("저장 파일:", save_path)

# 23. 저장된 파일 다시 불러오기
saved_df = pd.read_csv(
    save_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 24. 저장 전후 자료 비교
# CSV 비교를 위해 결측값을 빈 문자열로 통일
# 실제 df의 내용은 변경하지 않음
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

# 25. 최종 저장 검증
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

print("저장 전후 전체 내용 일치:", saved_equal)

# 26. 최종 결과
final_check = all([
    collection_check,
    len(df) == len(saved_df),
    len(saved_df.columns) == 21,
    saved_df["서비스ID"].duplicated().sum() == 0,
    saved_equal
])

print("최종 검증 결과:", final_check)

if final_check:

    print("\n상세정보 전체 수집 및 저장 정상 완료")

else:

    print("\n저장 자료 검증 오류: 확인 필요")

if list_ids != detail_ids:

    print(
        "\n주의: 기본정보와 상세정보의 "
        "서비스ID 차이를 추가 확인해야 합니다."
    )