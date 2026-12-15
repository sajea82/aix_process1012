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
file_path = classified_path / "지방출자_출연기관.csv"

# 3. CSV 자료 불러오기
df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

# 4. 기본 자료 확인
print("===== 지방출자·출연기관 자료 확인 =====")
print("전체 자료 수:", len(df))
print("컬럼 수:", len(df.columns))
print("서비스ID 중복 수:", df["서비스ID"].duplicated().sum())
print("전체 소관기관 수:", df["소관기관명"].nunique())

# 5. 서울지역 기관 목록
seoul_orgs = [
    "서울신용보증재단",
    "서울문화재단",
    "(재)서울특별시평생교육진흥원",
    "서울특별시50플러스재단",
    "서울시복지재단",
    "재단법인세종문화회관",
    "재단법인영등포구미래교육재단",
    "재단법인영등포문화재단",
    "구로문화재단",
    "(재)노원문화재단",
    "재단법인용산복지재단",
    "강북문화재단",
    "재단법인동대문문화재단",
    "재단법인은평구민장학재단",
    "재단법인종로복지재단",
    "마포복지재단",
    "재단법인강동문화재단",
    "재단법인관악문화재단",
    "구로구장학회",
    "재단법인구로희망복지재단",
    "재단법인노원환경재단",
    "재단법인동작문화재단",
    "재단법인마포인재육성장학재단",
    "재단법인송파문화재단",
    "재단법인양천문화재단"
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
save_folder = classified_path / "지방출자_출연기관"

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