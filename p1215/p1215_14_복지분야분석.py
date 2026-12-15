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

# 4. 기관별 CSV 파일 불러오기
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

# 6. 개인·가구 대상 자료 선별
personal_df = combined_df[
    combined_df["사용자구분"].str.contains(
        "개인|가구",
        na=False
    )
].copy()

# 7. 기본 자료 확인
print("===== 전체 자료 확인 =====")
print("불러온 파일 수:", total_files)
print("전체 자료 수:", len(combined_df))
print("개인·가구 대상 자료 수:", len(personal_df))
print("컬럼 수:", len(personal_df.columns))
print("서비스ID 중복 수:",
      personal_df["서비스ID"].duplicated().sum())

# 8. 기존 서비스분야별 자료 수 확인
print("\n===== 기존 서비스분야별 자료 수 =====")

field_counts = personal_df["서비스분야"].value_counts(
    dropna=False
)

print(field_counts.to_string())

print("\n서비스분야 종류 수:", len(field_counts))

# 9. 기관유형별 서비스분야 교차 분석
print("\n===== 기관유형별 서비스분야 교차 분석 =====")

cross_table = pd.crosstab(
    personal_df["소관기관유형"],
    personal_df["서비스분야"],
    margins=True,
    margins_name="합계"
)

print(cross_table.to_string())

# 10. 서비스분야별 자료 비율 확인
print("\n===== 서비스분야별 자료 비율 =====")

for field, count in field_counts.items():

    ratio = count / len(personal_df) * 100

    print(f"{field}: {count}건 ({ratio:.2f}%)")

# 11. 서비스분야별 대표 자료 확인
print("\n===== 서비스분야별 자료 예시 =====")

for field, group in personal_df.groupby("서비스분야"):

    print(f"\n[{field}]")
    print("전체 자료 수:", len(group))

    print(
        group[
            ["서비스ID", "서비스명", "소관기관명"]
        ].head(10).to_string(index=False)
    )

# 12. 재분류에 필요한 컬럼의 빈값 확인
print("\n===== 주요 컬럼 빈값 확인 =====")

check_columns = [
    "서비스명",
    "서비스분야",
    "서비스목적요약",
    "지원내용",
    "지원대상",
    "선정기준"
]

for column in check_columns:

    empty_count = (
        personal_df[column].str.strip() == ""
    ).sum()

    print(f"{column}: {empty_count}건")

# 13. 최종 분석 결과
print("\n===== 최종 분석 결과 =====")
print("전체 검토 자료 수:", len(combined_df))
print("개인·가구 대상 자료 수:", len(personal_df))
print("서비스분야 종류 수:", len(field_counts))
print("서비스분야별 자료 합계:", field_counts.sum())

print(
    "자료 수 일치 여부:",
    len(personal_df) == field_counts.sum()
)