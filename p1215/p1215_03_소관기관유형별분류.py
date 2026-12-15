
import pandas as pd
from pathlib import Path

# 1. 기본 폴더 위치
base_path = Path(__file__).resolve().parent

# 2. 원본 CSV 파일 위치
file_path = base_path / "file" / "original (원본 자료)" / "serviceList_original.csv"

# 3. 분류 자료 저장 폴더
save_folder = base_path / "file" / "classified (분류 자료)"

# 4. 저장 폴더 확인 및 생성
save_folder.mkdir(parents=True, exist_ok=True)

# 5. 원본 CSV 파일 불러오기
df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 6. 원본 데이터 확인
print("===== 원본 데이터 확인 =====")
print("전체 자료 수:", len(df))
print("컬럼 수:", len(df.columns))
print("중복 서비스ID 수:", df["서비스ID"].duplicated().sum())

# 7. 소관기관유형별 자료 수 확인
print("\n===== 소관기관유형별 자료 수 =====")
print(df["소관기관유형"].value_counts())

# 8. 소관기관유형별 자료 분류 및 저장
print("\n===== 분류 자료 저장 =====")

total_saved = 0
file_count = 0

for name, group in df.groupby("소관기관유형"):

    # 기관유형이 비어 있는 경우 미분류로 저장
    if name == "":
        name = "미분류"

    # 저장할 파일 위치 및 이름
    save_path = save_folder / f"{name}.csv"

    # CSV 파일 저장
    group.to_csv(
        save_path,
        index=False,
        encoding="utf-8-sig"
    )

    # 저장한 자료 수 누적
    total_saved += len(group)

    # 저장한 파일 수 누적
    file_count += 1

    print(f"{name}: {len(group)}건 저장 완료")

# 9. 전체 분류 결과 확인
print("\n===== 최종 결과 =====")
print("원본 자료 수:", len(df))
print("분류 저장 자료 수:", total_saved)
print("생성한 파일 수:", file_count)

if len(df) == total_saved:
    print("전체 자료 분류 완료")
else:
    print("자료 수 불일치 - 확인 필요")

print("저장 폴더:", save_folder)
