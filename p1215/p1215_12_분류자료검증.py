import pandas as pd
from pathlib import Path

# 1. 기본 경로 설정
base_path = Path(__file__).resolve().parent

original_path = (
    base_path
    / "file"
    / "original (원본 자료)"
    / "serviceList_original.csv"
)

classified_path = (
    base_path
    / "file"
    / "classified (분류 자료)"
)

# 2. 원본 자료 불러오기
original_df = pd.read_csv(
    original_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 3. 원본 자료 확인
print("===== 원본 자료 확인 =====")
print("전체 원본 자료 수:", len(original_df))
print("원본 컬럼 수:", len(original_df.columns))
print("원본 서비스ID 중복 수:",
      original_df["서비스ID"].duplicated().sum())

# 4. 검증 대상 폴더 및 기대 자료 수
folders = {
    "서울특별시": 916,
    "중앙행정기관": 1049,
    "공공기관": 596,
    "지방출자_출연기관": 54,
    "지방공기업": 165,
    "교육청": 10
}

# 5. 자료를 담을 리스트 생성
all_data = []
total_files = 0
folder_errors = []
column_errors = []

# 6. 폴더별 CSV 파일 불러오기
print("\n===== 폴더별 자료 확인 =====")

for folder_name, expected_count in folders.items():

    folder_path = classified_path / folder_name

    # 폴더 존재 여부 확인
    if not folder_path.is_dir():
        folder_errors.append(folder_name)
        print(f"{folder_name}: 폴더 없음")
        continue

    # 폴더 안의 CSV 파일 찾기
    csv_files = sorted(folder_path.glob("*.csv"))

    folder_count = 0

    for csv_file in csv_files:

        df = pd.read_csv(
            csv_file,
            encoding="utf-8-sig",
            dtype=str,
            keep_default_na=False
        )

        # 원본과 컬럼 구성 비교
        if list(df.columns) != list(original_df.columns):
            column_errors.append(str(csv_file))

        all_data.append(df)

        folder_count += len(df)
        total_files += 1

    # 폴더별 자료 수 비교
    count_match = folder_count == expected_count

    if not count_match:
        folder_errors.append(folder_name)

    print(f"\n[{folder_name}]")
    print("파일 수:", len(csv_files))
    print("기대 자료 수:", expected_count)
    print("실제 자료 수:", folder_count)
    print("자료 수 일치 여부:", count_match)

# 7. 전체 분류 자료 통합
if not all_data:
    raise SystemExit("불러온 분류 자료가 없습니다.")

combined_df = pd.concat(
    all_data,
    ignore_index=True
)

# 8. 전체 통합 자료 확인
print("\n===== 전체 통합 자료 확인 =====")
print("불러온 파일 수:", total_files)
print("전체 통합 자료 수:", len(combined_df))
print("통합 컬럼 수:", len(combined_df.columns))

# 9. 서비스ID 중복 검사
duplicate_count = combined_df["서비스ID"].duplicated().sum()

print("\n===== 서비스ID 중복 검사 =====")
print("서비스ID 중복 수:", duplicate_count)

if duplicate_count > 0:
    duplicates = combined_df[
        combined_df["서비스ID"].duplicated(keep=False)
    ]

    print(
        duplicates[
            ["서비스ID", "서비스명", "소관기관명"]
        ].to_string(index=False)
    )

# 10. 원본에 존재하지 않는 자료 확인
missing_df = combined_df[
    ~combined_df["서비스ID"].isin(
        original_df["서비스ID"]
    )
]

print("\n===== 원본 서비스ID 비교 =====")
print("원본에 없는 자료 수:", len(missing_df))

# 11. 원본과 실제 내용 비교
print("\n===== 원본과 실제 내용 비교 =====")

content_match = False

if (
    duplicate_count == 0
    and len(missing_df) == 0
    and len(column_errors) == 0
    and original_df["서비스ID"].is_unique
):

    # 통합 자료의 서비스ID에 해당하는 원본 추출
    original_selected = original_df[
        original_df["서비스ID"].isin(
            combined_df["서비스ID"]
        )
    ].copy()

    # 서비스ID 기준으로 정렬
    original_sorted = (
        original_selected
        .sort_values("서비스ID")
        .reset_index(drop=True)
    )

    combined_sorted = (
        combined_df
        .sort_values("서비스ID")
        .reset_index(drop=True)
    )

    # 행별 실제 내용 비교
    different_rows = (
        original_sorted != combined_sorted
    ).any(axis=1)

    different_count = different_rows.sum()

    content_match = original_sorted.equals(
        combined_sorted
    )

    print("비교 대상 원본 자료 수:", len(original_sorted))
    print("내용이 다른 자료 수:", different_count)
    print("전체 내용 일치 여부:", content_match)

    if different_count > 0:
        print(
            combined_sorted.loc[
                different_rows,
                ["서비스ID", "서비스명", "소관기관명"]
            ].to_string(index=False)
        )

else:
    print("중복 또는 컬럼 오류로 내용 비교를 보류합니다.")

# 12. 선별 자료 비율 계산
selected_ratio = (
    len(combined_df) / len(original_df) * 100
)

# 13. 최종 검증 결과
print("\n===== 최종 검증 결과 =====")
print("전체 원본 자료 수:", len(original_df))
print("전체 선별 자료 수:", len(combined_df))
print("기대 선별 자료 수:", sum(folders.values()))
print("기타 보존 자료 수:",
      len(original_df) - combined_df["서비스ID"].nunique())

print("불러온 파일 수:", total_files)
print("폴더 오류 수:", len(folder_errors))
print("컬럼 오류 수:", len(column_errors))
print("서비스ID 중복 수:", duplicate_count)
print("원본에 없는 자료 수:", len(missing_df))
print("전체 내용 일치 여부:", content_match)
print(f"원본 대비 선별 비율: {selected_ratio:.2f}%")

# 14. 오류 위치 확인
if folder_errors:
    print("폴더 오류 목록:", folder_errors)

if column_errors:
    print("컬럼 오류 파일:", column_errors)

# 15. 최종 정상 여부 판단
if (
    len(original_df) == 10870
    and len(original_df.columns) == 22
    and len(combined_df) == sum(folders.values())
    and len(folder_errors) == 0
    and len(column_errors) == 0
    and duplicate_count == 0
    and len(missing_df) == 0
    and content_match
):
    print("\n최종 검증 결과: 정상")
    print("전체 분류 자료 검증 완료")

else:
    print("\n최종 검증 결과: 확인 필요")