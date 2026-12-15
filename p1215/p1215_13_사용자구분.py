import pandas as pd
from pathlib import Path

# 1. 기본 경로 설정
base_path = Path(__file__).resolve().parent

classified_path = (
    base_path
    / "file"
    / "classified (분류 자료)"
)

# 2. 불러올 폴더 목록
folders = [
    "서울특별시",
    "중앙행정기관",
    "공공기관",
    "지방출자_출연기관",
    "지방공기업",
    "교육청"
]

# 3. 자료를 담을 리스트 생성
all_data = []
total_files = 0

# 4. 폴더별 CSV 파일 불러오기
for folder_name in folders:

    folder_path = classified_path / folder_name

    csv_files = sorted(folder_path.glob("*.csv"))

    for csv_file in csv_files:

        df = pd.read_csv(
            csv_file,
            encoding="utf-8-sig",
            dtype=str,
            keep_default_na=False
        )

        all_data.append(df)
        total_files += 1

# 5. 전체 자료 통합
combined_df = pd.concat(
    all_data,
    ignore_index=True
)

# 6. 기본 자료 확인
print("===== 전체 자료 확인 =====")
print("불러온 파일 수:", total_files)
print("전체 자료 수:", len(combined_df))
print("컬럼 수:", len(combined_df.columns))
print("서비스ID 중복 수:",
      combined_df["서비스ID"].duplicated().sum())

# 7. 사용자구분별 자료 수 확인
print("\n===== 전체 사용자구분별 자료 수 =====")

print(
    combined_df["사용자구분"]
    .value_counts(dropna=False)
    .to_string()
)

# 8. 개인 또는 가구가 포함된 자료 선별
personal_condition = (
    combined_df["사용자구분"].str.contains(
        "개인|가구",
        na=False
    )
)

personal_df = combined_df[
    personal_condition
].copy()

# 9. 개인 및 가구가 포함되지 않은 자료
other_df = combined_df[
    ~personal_condition
].copy()

# 10. 개인·가구 대상 자료 확인
print("\n===== 개인·가구 대상 후보 자료 =====")
print("자료 수:", len(personal_df))

print(
    personal_df["사용자구분"]
    .value_counts(dropna=False)
    .to_string()
)

# 11. 기타 대상 자료 확인
print("\n===== 기타 대상 자료 =====")
print("자료 수:", len(other_df))

print(
    other_df["사용자구분"]
    .value_counts(dropna=False)
    .to_string()
)

# 12. 기관유형별 개인·가구 대상 자료 확인
print("\n===== 기관유형별 개인·가구 대상 자료 =====")

print(
    personal_df["소관기관유형"]
    .value_counts()
    .to_string()
)

# 13. 기관유형별 사용자구분 교차 분석
print("\n===== 기관유형별 사용자구분 교차 분석 =====")

cross_table = pd.crosstab(
    combined_df["소관기관유형"],
    combined_df["사용자구분"]
)

print(cross_table.to_string())

# 14. 빈값 확인
empty_df = combined_df[
    combined_df["사용자구분"].str.strip() == ""
]

print("\n===== 사용자구분 빈값 확인 =====")
print("빈값 자료 수:", len(empty_df))

# 15. 최종 선별 결과
print("\n===== 최종 선별 결과 =====")
print("전체 자료 수:", len(combined_df))
print("개인·가구 대상 후보 자료 수:", len(personal_df))
print("기타 대상 자료 수:", len(other_df))

print(
    "자료 수 일치 여부:",
    len(combined_df) == len(personal_df) + len(other_df)
)

personal_ratio = (
    len(personal_df) / len(combined_df) * 100
)

print(f"개인·가구 대상 후보 비율: {personal_ratio:.2f}%")