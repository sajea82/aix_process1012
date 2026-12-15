import pandas as pd
from pathlib import Path

# 1. 기본 경로 설정
base_path = Path(__file__).resolve().parent

classified_path = (
    base_path
    / "file"
    / "classified (분류 자료)"
)

# 2. 불러올 파일 경로
file_path = classified_path / "공공기관.csv"

# 3. CSV 자료 불러오기
df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 4. 기본 자료 확인
print("===== 공공기관 자료 확인 =====")
print("전체 자료 수:", len(df))
print("컬럼 수:", len(df.columns))
print("서비스ID 중복 수:", df["서비스ID"].duplicated().sum())
print("소관기관 수:", df["소관기관명"].nunique())

# 5. 기관별 자료 수 확인
print("\n===== 기관별 자료 수 =====")
print(df["소관기관명"].value_counts().to_string())

# 6. 저장 폴더 생성
save_folder = classified_path / "공공기관"

save_folder.mkdir(parents=True, exist_ok=True)

# 7. 저장 건수 초기화
total_saved = 0
file_count = 0

# 8. 소관기관명별 분류 및 저장
print("\n===== 기관별 파일 저장 =====")

for name, group in df.groupby("소관기관명"):

    save_path = save_folder / f"{name}.csv"

    group.to_csv(
        save_path,
        index=False,
        encoding="utf-8-sig"
    )

    total_saved += len(group)
    file_count += 1

    print(f"{name}: {len(group)}건 저장 완료")

# 9. 최종 결과 확인
print("\n===== 최종 분류 결과 =====")
print("분류 전 자료 수:", len(df))
print("분류 후 자료 수:", total_saved)
print("생성된 파일 수:", file_count)
print("자료 수 일치 여부:", len(df) == total_saved)
print("저장 폴더:", save_folder)