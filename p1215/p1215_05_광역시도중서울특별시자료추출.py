
import pandas as pd
from pathlib import Path

# 1. 기본 폴더 위치
base_path = Path(__file__).resolve().parent

# 2. 분류 자료 폴더
classified_path = base_path / "file" / "classified (분류 자료)"

# 3. 광역시도 CSV 파일 위치
file_path = classified_path / "광역시도.csv"

# 4. 서울특별시 저장 폴더
save_folder = classified_path / "서울특별시"

# 5. 저장 폴더 확인 및 생성
save_folder.mkdir(parents=True, exist_ok=True)

# 6. 광역시도 자료 불러오기
df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 7. 서울특별시 자료 추출
seoul = df[
    df["소관기관명"] == "서울특별시"
].copy()

# 8. 추출 자료 확인
print("===== 서울특별시 자료 확인 =====")
print("광역시도 전체 자료 수:", len(df))
print("서울특별시 자료 수:", len(seoul))
print("컬럼 수:", len(seoul.columns))
print("중복 서비스ID 수:", seoul["서비스ID"].duplicated().sum())

# 9. 서울특별시 자료 저장
save_path = save_folder / "서울특별시.csv"

seoul.to_csv(
    save_path,
    index=False,
    encoding="utf-8-sig"
)

# 10. 최종 결과 확인
print("\n===== 최종 결과 =====")
print("서울특별시 자료 저장 완료")
print("저장 자료 수:", len(seoul))
print("저장 위치:", save_path)
