
import requests
import pandas as pd
import os
from dotenv import load_dotenv
from pathlib import Path

# 1. 같은 폴더의 .env 파일 불러오기
load_dotenv(Path(__file__).resolve().parent / ".env")

# 2. 인증키 불러오기
service_key = os.getenv("SERVICE_KEY")

# 인증키 확인
if not service_key:
    raise ValueError(".env 파일의 인증키를 확인하세요.")

# 3. 공공데이터 API 주소
url = "https://api.odcloud.kr/api/gov24/v3/serviceList"

# 4. 데이터 요청 조건
params = {
    "page": 1,
    "perPage": 1000,
    "returnType": "JSON",
    "serviceKey": service_key.strip()
}

# 5. API 데이터 요청
response = requests.get(url, params=params, timeout=30)

# 6. 연결 상태 확인
print("응답 상태:", response.status_code)

# 7. 데이터 불러오기
if response.status_code == 200:
    result = response.json()

    df = pd.DataFrame(result["data"])

    print("전체 자료 수:", result["totalCount"])
    print("수집한 자료 수:", len(df))
    print("컬럼 수:", len(df.columns))

    print(df[["서비스ID", "서비스명", "소관기관명"]])

else:
    print("데이터 요청 실패")
