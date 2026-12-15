
import pandas as pd
from pathlib import Path

# 1. 기본 폴더 위치
base_path = Path(__file__).resolve().parent

# 2. 원본 자료 파일 위치
file_path = (
    base_path / "file"
    / "original (원본 자료)"
    / "serviceList_original.csv"
)

# 3. 원본 자료 불러오기
df = pd.read_csv(
    file_path,
    encoding="utf-8-sig",
    dtype=str,
    keep_default_na=False
)

print("전체 자료 수:", len(df))

# 4. 서비스명 반복 검색
while True:

    keyword = input("\n검색할 서비스명 (종료: 0): ").strip()

    if keyword == "0":
        print("검색을 종료합니다.")
        break

    if keyword == "":
        continue

    # 5. 서비스명 검색
    result = df[
        df["서비스명"].str.contains(
            keyword,
            na=False,
            regex=False
        )
    ]

    # 6. 검색 결과 확인
    print("\n===== 검색 결과 =====")
    print("검색어:", keyword)
    print("검색 자료 수:", len(result))

    # 7. 필요한 컬럼만 출력
    if result.empty:
        print("검색된 자료가 없습니다.")
    else:
        print(
            result[
                ["서비스ID", "서비스명", "소관기관명"]
            ].to_string(index=False)
        )
