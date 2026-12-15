
import pandas as pd
from pathlib import Path

# 1. 기본 폴더 위치
base_path = Path(__file__).resolve().parent

# 2. 분류 자료 폴더
classified_path = base_path / "file" / "classified (분류 자료)"

# 3. 시군구 CSV 파일 위치
file_path = classified_path / "시군구.csv"

# 4. 서울특별시 저장 폴더
save_folder = classified_path / "서울특별시"

# 5. 저장 폴더 생성
save_folder.mkdir(parents=True, exist_ok=True)

# 6. 시군구 자료 불러오기
df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 7. 서울시 자치구 자료 추출
seoul = df[
    df["소관기관명"].str.startswith("서울특별시 ")
].copy()

# 8. 기본 자료 확인
print("===== 서울시 자료 확인 =====")
print("전국 시군구 자료 수:", len(df))
print("서울시 자치구 자료 수:", len(seoul))
print("서울시 자치구 수:", seoul["소관기관명"].nunique())

# 9. 서울시 자치구 전체 자료 저장
seoul.to_csv(
    save_folder / "서울시_자치구_전체.csv",
    index=False,
    encoding="utf-8-sig"
)

# 10. 자치구별 자료 분류 및 저장
print("\n===== 자치구별 자료 저장 =====")

total_saved = 0
file_count = 0

for name, group in seoul.groupby("소관기관명"):

    # 서울특별시를 제외한 자치구 이름
    district_name = name.replace("서울특별시 ", "", 1)

    # 저장할 파일 위치
    save_path = save_folder / f"{district_name}.csv"

    # CSV 파일 저장
    group.to_csv(
        save_path,
        index=False,
        encoding="utf-8-sig"
    )

    total_saved += len(group)
    file_count += 1

    print(f"{district_name}: {len(group)}건 저장 완료")

# 11. 최종 결과 확인
print("\n===== 최종 결과 =====")
print("서울시 자치구 전체 자료 수:", len(seoul))
print("자치구별 저장 자료 수:", total_saved)
print("자치구별 생성 파일 수:", file_count)
print("전체 생성 파일 수:", file_count + 1)

if len(seoul) == total_saved and file_count == 25:
    print("서울시 25개 자치구 분류 완료")
else:
    print("분류 결과 확인 필요")

print("저장 폴더:", save_folder)
