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
file_path = classified_path / "지방공기업.csv"

# 3. CSV 자료 불러오기
df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 4. 기본 자료 확인
print("===== 지방공기업 자료 확인 =====")
print("전체 자료 수:", len(df))
print("컬럼 수:", len(df.columns))
print("서비스ID 중복 수:", df["서비스ID"].duplicated().sum())
print("전체 소관기관 수:", df["소관기관명"].nunique())

# 5. 서울지역 기관 목록
seoul_orgs = [
    "서울시설공단",
    "서울교통공사",
    "서울물재생시설공단",
    "서울에너지공사",
    "용산구시설관리공단",
    "광진구시설관리공단",
    "서울특별시서대문구도시관리공단",
    "동대문구시설관리공단",
    "서울특별시금천구시설관리공단",
    "강북구도시관리공단",
    "서울특별시노원구시설관리공단",
    "영등포구시설관리공단",
    "서울특별시관악구시설관리공단",
    "양천구시설관리공단",
    "종로구시설관리공단",
    "도봉구시설관리공단",
    "마포구시설관리공단",
    "송파구시설관리공단",
    "서울특별시강동구도시관리공단",
    "동작구시설관리공단",
    "서울특별시성동구도시관리공단",
    "서울특별시중구시설관리공단",
    "서울특별시은평구시설관리공단"
]

# 6. 서울지역 자료 선별
seoul = df[
    df["소관기관명"].isin(seoul_orgs)
].copy()

# 7. 서울지역 자료 확인
print("\n===== 서울지역 자료 확인 =====")
print("서울지역 자료 수:", len(seoul))
print("서울지역 기관 수:", seoul["소관기관명"].nunique())
print("기타 자료 수:", len(df) - len(seoul))

print("\n===== 서울지역 기관별 자료 수 =====")
print(seoul["소관기관명"].value_counts().to_string())

# 8. 저장 폴더 생성
save_folder = classified_path / "지방공기업"

save_folder.mkdir(parents=True, exist_ok=True)

# 9. 저장 건수 초기화
total_saved = 0
file_count = 0

# 10. 기관별 파일 저장
print("\n===== 기관별 파일 저장 =====")

for name, group in seoul.groupby("소관기관명"):

    save_path = save_folder / f"{name}.csv"

    group.to_csv(
        save_path,
        index=False,
        encoding="utf-8-sig"
    )

    total_saved += len(group)
    file_count += 1

    print(f"{name}: {len(group)}건 저장 완료")

# 11. 최종 결과 확인
print("\n===== 최종 분류 결과 =====")
print("전체 원본 자료 수:", len(df))
print("서울지역 선별 자료 수:", len(seoul))
print("분류 후 자료 수:", total_saved)
print("생성된 파일 수:", file_count)
print("자료 수 일치 여부:", len(seoul) == total_saved)
print("저장 폴더:", save_folder)