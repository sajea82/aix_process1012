
import requests
import pandas as pd
import os
import math
from dotenv import load_dotenv
from pathlib import Path

# 1. 인증키 불러오기
load_dotenv(Path(__file__).resolve().parent / ".env")
service_key = os.getenv("SERVICE_KEY")

if not service_key:
    raise ValueError("인증키를 확인하세요.")

# 2. 공공데이터 API 주소
url = "https://api.odcloud.kr/api/gov24/v3/serviceList"

# 3. 기본 요청 조건
params = {
    "page": 1,
    "perPage": 1000,
    "returnType": "JSON",
    "serviceKey": service_key.strip()
}

# 4. 첫 번째 페이지 요청
response = requests.get(url, params=params, timeout=60)

if response.status_code != 200:
    raise RuntimeError("첫 번째 페이지 요청 실패")

result = response.json()

# 5. 전체 자료 수와 페이지 수 계산
total_count = result["totalCount"]
total_pages = math.ceil(total_count / 1000)

print("전체 자료 수:", total_count)
print("전체 페이지 수:", total_pages)

# 6. 수집한 자료를 저장할 리스트
all_data = []

# 첫 번째 페이지 자료 추가
all_data.extend(result["data"])

print(f"1/{total_pages} 페이지 수집 완료")

# 7. 나머지 페이지 반복 수집
for page in range(2, total_pages + 1):

    params["page"] = page

    response = requests.get(url, params=params, timeout=60)

    if response.status_code != 200:
        raise RuntimeError(f"{page}페이지 요청 실패")

    result = response.json()

    all_data.extend(result["data"])

    print(f"{page}/{total_pages} 페이지 수집 완료")

# 8. Pandas 데이터프레임으로 변환
df = pd.DataFrame(all_data)

# 9. 수집 결과 확인
print("전체 자료 수:", total_count)
print("수집한 자료 수:", len(df))
print("컬럼 수:", len(df.columns))
print("중복 서비스ID 수:", df["서비스ID"].duplicated().sum())

if len(df) == total_count:
    print("전체 자료 수 일치")
else:
    print("자료 수 불일치 - 확인 필요")

# 10. 원본 데이터 CSV 파일 저장
save_path = Path(__file__).resolve().parent / "serviceList_original.csv"

if len(df) == total_count and df["서비스ID"].duplicated().sum() == 0:
    df.to_csv(save_path, index=False, encoding="utf-8-sig")
    print("CSV 파일 저장 완료")
    print("저장 위치:", save_path)
else:
    print("자료 검증 실패 - 저장하지 않았습니다.")