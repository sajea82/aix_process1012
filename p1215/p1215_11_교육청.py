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
file_path = classified_path / "교육청.csv"

# 3. CSV 자료 불러오기
df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 4. 기본 자료 확인
print("===== 교육청 자료 확인 =====")
print("전체 자료 수:", len(df))
print("컬럼 수:", len(df.columns))
print("서비스ID 중복 수:", df["서비스ID"].duplicated().sum())
print("전체 소관기관 수:", df["소관기관명"].nunique())

# 5. 서울특별시교육청 자료 선별
seoul = df[
    df["소관기관명"] == "서울특별시교육청"
].copy()

# 6. 서울지역 자료 확인
print("\n===== 서울지역 자료 확인 =====")
print("서울지역 자료 수:", len(seoul))
print("서울지역 기관 수:", seoul["소관기관명"].nunique())
print("기타 자료 수:", len(df) - len(seoul))

# 7. 서비스명 확인
print("\n===== 서울특별시교육청 서비스 목록 =====")

print(
    seoul[
        ["서비스ID", "서비스명", "소관기관명"]
    ].to_string(index=False)
)

# 8. 저장 폴더 생성
save_folder = classified_path / "교육청"

save_folder.mkdir(parents=True, exist_ok=True)

# 9. CSV 파일 저장
save_path = save_folder / "서울특별시교육청.csv"

seoul.to_csv(
    save_path,
    index=False,
    encoding="utf-8-sig"
)

# 10. 저장된 파일 다시 불러오기
saved_df = pd.read_csv(
    save_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 11. 최종 결과 확인
print("\n===== 최종 분류 결과 =====")
print("전체 원본 자료 수:", len(df))
print("서울지역 선별 자료 수:", len(seoul))
print("저장된 자료 수:", len(saved_df))
print("서비스ID 중복 수:", saved_df["서비스ID"].duplicated().sum())
print("자료 수 일치 여부:", len(seoul) == len(saved_df))
print("전체 내용 일치 여부:", seoul.reset_index(drop=True).equals(saved_df))
print("저장 파일:", save_path)