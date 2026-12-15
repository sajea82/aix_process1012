import pandas as pd
from pathlib import Path

# 1. 기본 경로 설정
base_path = Path(__file__).resolve().parent

classified_path = (
    base_path
    / "file"
    / "classified (분류 자료)"
)

# 2. 불러올 폴더 목록
folders = [
    "서울특별시",
    "중앙행정기관",
    "공공기관",
    "지방출자_출연기관",
    "지방공기업",
    "교육청"
]

# 3. 자료를 담을 리스트 생성
all_data = []
total_files = 0

# 4. 기관별 CSV 파일 불러오기
for folder_name in folders:

    folder_path = classified_path / folder_name

    csv_files = sorted(folder_path.glob("*.csv"))

    for csv_file in csv_files:

        df = pd.read_csv(
            csv_file,
            encoding="utf-8-sig",
            dtype=str,
            keep_default_na=False
        )

        all_data.append(df)
        total_files += 1

# 5. 전체 자료 통합
combined_df = pd.concat(
    all_data,
    ignore_index=True
)

# 6. 개인·가구 대상 자료 선별
personal_df = combined_df[
    combined_df["사용자구분"].str.contains(
        "개인|가구",
        na=False
    )
].copy()

# 7. 기본 자료 확인
print("===== 전체 자료 확인 =====")
print("불러온 파일 수:", total_files)
print("전체 자료 수:", len(combined_df))
print("개인·가구 대상 자료 수:", len(personal_df))
print("원본 컬럼 수:", len(personal_df.columns))
print("서비스ID 중복 수:",
      personal_df["서비스ID"].duplicated().sum())

# 8. 6개 복지 분야별 검색 키워드 설정
category_keywords = {

    "공과금·통신비": [
        "전기요금", "전기료", "수도요금",
        "수도료", "상하수도", "하수도사용료",
        "가스요금", "도시가스", "가스비",
        "통신요금", "통신비", "이동통신",
        "난방비", "난방요금", "냉방비",
        "에너지바우처", "에너지효율",
        "에너지복지", "공과금",
        "태양광", "연료비"
    ],

    "주거·집수리": [
        "주거급여", "주거비", "주거안정",
        "주거환경", "주거지원", "월세",
        "전세", "임대주택", "임대료",
        "보증금", "주택구입", "집수리",
        "주택개량", "주택개조", "주택수리",
        "수선유지", "이사비", "주택보증"
    ],

    "식료품·생활지원": [
        "생계급여", "생계비", "생활비",
        "생활지원금", "생활안정자금",
        "기초연금", "장애인연금", "장애수당",
        "식료품", "식품지원", "푸드뱅크",
        "푸드마켓", "밑반찬", "도시락",
        "무료급식", "식사제공", "급식비",
        "결식", "쌀지원", "양곡",
        "생활용품", "생필품", "세탁서비스",
        "명절위문금", "명절위문품",
        "근로장려금", "자녀장려금",
        "근로·자녀장려금"
    ],

    "출산·자녀교육": [
        "임신", "임산부", "난임", "출산",
        "산후조리", "산후건강", "입양",
        "양육", "보육", "어린이집",
        "유치원", "부모급여", "아동수당",
        "교육급여", "교육비", "학자금",
        "장학금", "입학준비금", "입학축하금",
        "교복", "학습지원", "검정고시",
        "방과후", "육아휴직", "유축기",
        "장난감도서관", "자녀장려금"
    ],

    "의료·건강·돌봄": [
        "의료급여", "의료비", "치료비",
        "진료비", "병원비", "약제비",
        "건강보험료", "건강검진", "건강관리",
        "예방접종", "구강보건", "치과",
        "치매", "간병", "요양", "돌봄",
        "활동지원", "방문진료", "방문간호",
        "보조기기", "보장구", "휠체어",
        "보행기", "재활", "심리상담",
        "정신건강", "발달검사", "보청기"
    ],

    "긴급위기·빚조정": [
        "긴급복지", "긴급지원", "긴급생계",
        "긴급의료", "긴급주거", "위기가구",
        "위기상황", "긴급구호", "재난지원",
        "채무조정", "채무감면", "채무상담",
        "신용회복", "개인회생", "개인파산",
        "금융복지", "금융상담",
        "전세사기", "전세피해",
        "법률구조", "법률상담"
    ]
}

# 9. 검색용 문자열 생성
# 원본 컬럼은 변경하지 않음
personal_df["검색문자열"] = (
    personal_df["서비스명"] + " " +
    personal_df["서비스목적요약"] + " " +
    personal_df["지원내용"]
)

# 검색용 문자열의 공백 및 줄바꿈 제거
personal_df["검색문자열"] = (
    personal_df["검색문자열"]
    .str.replace(r"\s+", "", regex=True)
)

# 10. 복지 분야 분류 함수 생성
def classify_service(text):

    matched_categories = []
    matched_keywords = []

    for category, keywords in category_keywords.items():

        found_keywords = []

        for keyword in keywords:

            search_keyword = keyword.replace(" ", "")

            if search_keyword in text:
                found_keywords.append(keyword)

        if found_keywords:

            matched_categories.append(category)

            keyword_text = (
                category + ": " +
                ", ".join(found_keywords)
            )

            matched_keywords.append(keyword_text)

    return pd.Series({
        "복지분야후보": " | ".join(matched_categories),
        "분류근거": " / ".join(matched_keywords),
        "분류분야수": len(matched_categories)
    })

# 11. 전체 자료에 분류 함수 적용
classification_result = (
    personal_df["검색문자열"]
    .apply(classify_service)
)

# 12. 기존 자료와 분류 결과 연결
personal_df = pd.concat(
    [personal_df, classification_result],
    axis=1
)

# 13. 단일 분야 / 복수 분야 / 미분류 구분
single_df = personal_df[
    personal_df["분류분야수"] == 1
].copy()

multiple_df = personal_df[
    personal_df["분류분야수"] >= 2
].copy()

unclassified_df = personal_df[
    personal_df["분류분야수"] == 0
].copy()

# 14. 전체 분류 결과 확인
print("\n===== 전체 복지 분야 분류 결과 =====")
print("전체 대상 자료 수:", len(personal_df))
print("단일 분야 후보:", len(single_df))
print("복수 분야 후보:", len(multiple_df))
print("미분류 자료:", len(unclassified_df))

# 15. 복지 분야별 자료 수 확인
print("\n===== 복지 분야별 후보 자료 수 =====")

category_total = 0

for category in category_keywords:

    category_df = personal_df[
        personal_df["복지분야후보"]
        .str.contains(
            category,
            regex=False,
            na=False
        )
    ]

    count = len(category_df)
    category_total += count

    print(f"{category}: {count}건")

print("전체 분야 연결 수:", category_total)
print("※ 복수 분야 자료는 중복 집계됩니다.")

# 16. 복지 분야별 자료 예시 확인
print("\n===== 복지 분야별 자료 예시 =====")

for category in category_keywords:

    category_df = personal_df[
        personal_df["복지분야후보"]
        .str.contains(
            category,
            regex=False,
            na=False
        )
    ]

    print(f"\n[{category}]")
    print("전체 후보 자료 수:", len(category_df))

    print(
        category_df[
            ["서비스명", "소관기관명", "분류근거"]
        ].head(5).to_string(index=False)
    )

# 17. 복수 분야 자료 예시 확인
print("\n===== 복수 분야 자료 예시 =====")

print(
    multiple_df[
        ["서비스명", "복지분야후보", "분류근거"]
    ].head(20).to_string(index=False)
)

# 18. 미분류 자료의 기존 서비스분야 확인
print("\n===== 미분류 자료 분야별 현황 =====")

print(
    unclassified_df["서비스분야"]
    .value_counts()
    .to_string()
)

# 19. 미분류 자료 예시 확인
print("\n===== 미분류 자료 예시 =====")

for field, group in unclassified_df.groupby("서비스분야"):

    print(f"\n[{field}]")
    print("미분류 자료 수:", len(group))

    print(
        group[
            ["서비스명", "소관기관명"]
        ].head(5).to_string(index=False)
    )

# 20. 관악구 분류 결과 별도 확인
gwanak_df = personal_df[
    personal_df["소관기관명"] == "서울특별시 관악구"
]

print("\n===== 관악구 복지사업 분류 결과 =====")
print("관악구 개인·가구 후보 자료 수:", len(gwanak_df))

print(
    gwanak_df[
        ["서비스명", "복지분야후보", "분류분야수"]
    ].to_string(index=False)
)

# 21. 최종 검증
classified_count = len(single_df) + len(multiple_df)

total_count = (
    len(single_df)
    + len(multiple_df)
    + len(unclassified_df)
)

classification_ratio = (
    classified_count / len(personal_df) * 100
)

print("\n===== 최종 분류 결과 =====")
print("전체 대상 자료 수:", len(personal_df))
print("단일 분야 후보:", len(single_df))
print("복수 분야 후보:", len(multiple_df))
print("미분류 자료:", len(unclassified_df))
print("전체 분류 후보 자료 수:", classified_count)
print("전체 자료 합계:", total_count)
print("전체 분야 연결 수:", category_total)

print(
    "자료 수 일치 여부:",
    len(personal_df) == total_count
)

print(
    "분야 연결 수 일치 여부:",
    category_total == personal_df["분류분야수"].sum()
)

print(f"분류 후보 생성 비율: {classification_ratio:.2f}%")