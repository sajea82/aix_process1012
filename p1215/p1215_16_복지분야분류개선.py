import pandas as pd
from pathlib import Path
import re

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

# 3. 전체 자료 불러오기
all_data = []
total_files = 0

for folder_name in folders:

    folder_path = classified_path / folder_name

    for csv_file in sorted(folder_path.glob("*.csv")):

        df = pd.read_csv(
            csv_file,
            encoding="utf-8-sig",
            dtype=str,
            keep_default_na=False
        )

        all_data.append(df)
        total_files += 1

combined_df = pd.concat(
    all_data,
    ignore_index=True
)

# 4. 개인·가구 대상 자료 선별
personal_df = combined_df[
    combined_df["사용자구분"].str.contains(
        "개인|가구",
        na=False
    )
].copy()

# 5. 기본 자료 확인
print("===== 전체 자료 확인 =====")
print("불러온 파일 수:", total_files)
print("전체 자료 수:", len(combined_df))
print("개인·가구 대상 자료 수:", len(personal_df))
print("원본 컬럼 수:", len(personal_df.columns))
print("서비스ID 중복 수:",
      personal_df["서비스ID"].duplicated().sum())

# 6. 복지 분야별 키워드 설정
category_keywords = {

    "공과금·통신비": [
        "전기요금", "전기료", "수도요금",
        "수도료", "상하수도", "하수도사용료",
        "가스요금", "도시가스", "가스비",
        "통신요금", "통신비", "이동통신",
        "난방비", "난방요금", "냉방비",
        "에너지바우처", "에너지효율",
        "에너지복지", "공과금", "태양광",
        "연료비", "전기요금복지할인",
        "에너지캐시백", "고효율조명",
        "에너지비용"
    ],

    "주거·집수리": [
        "주거급여", "주거비", "주거안정",
        "주거환경", "주거지원", "월세",
        "전세자금", "전세보증금",
        "전세사기", "전세피해",
        "임대주택", "임대료",
        "보증금", "주택구입", "집수리",
        "주택개량", "주택개조", "주택수리",
        "수선유지", "이사비", "주택보증",
        "주택지원", "공공임대",
        "주거복지", "주택개선"
    ],

    "식료품·생활지원": [
        "생계급여", "생계비", "생활비",
        "생활지원금", "생활안정자금",
        "기초연금", "장애인연금", "장애수당",
        "식료품", "식품지원", "푸드뱅크",
        "푸드마켓", "밑반찬", "도시락",
        "무료급식", "무료식당", "식사제공",
        "급식비", "결식", "쌀지원", "양곡",
        "생활용품", "생필품", "세탁서비스",
        "명절위문금", "명절위문품",
        "명절격려금", "근로장려금",
        "자녀장려금", "근로·자녀장려금",
        "보훈수당", "보훈예우수당",
        "위문금", "사망위로금",
        "효도지원금", "장수축하금",
        "장수축하물품", "폐지수집",
        "자립정착금", "생활안정지원",
        "생계지원", "식사지원"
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
        "장난감도서관", "자녀장려금",
        "출생축하", "출생아", "신생아",
        "백일상", "돌상", "백일(돌)상",
        "수능방송", "인터넷수능",
        "학습비", "교육참여활동비",
        "교육정보화", "아동교육",
        "다자녀특별장려금"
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
        "정신건강", "발달검사", "보청기",
        "치아홈메우기", "암표지자",
        "감염병관리", "결핵관리",
        "인플루엔자", "백신접종",
        "이동기기수리", "안부확인",
        "장기요양보험료", "치료지원",
        "건강보험", "의료지원"
    ],

    "긴급위기·빚조정": [
        "긴급복지", "긴급지원", "긴급생계",
        "긴급의료", "긴급주거", "위기가구",
        "위기상황", "긴급구호", "재난지원",
        "채무조정", "채무감면", "채무상담",
        "신용회복", "개인회생", "개인파산",
        "금융복지", "금융상담",
        "전세사기", "전세피해",
        "법률구조", "법률상담",
        "위기지원", "채무자지원",
        "부채상담"
    ]
}

# 7. 서비스 범위 외 검토 키워드
# 서비스명에 대해서만 적용
outside_keywords = [
    "유기동물",
    "반려동물",
    "동물등록",
    "광견병",
    "가축방역",
    "유기질비료",
    "양봉농가",
    "농업자재",
    "농기계",
    "화훼농가",
    "수산종자",
    "어업장비",
    "창업지원센터"
]

# 8. 분야별 제외 키워드
# 해당 분야의 잘못된 분류를 방지하기 위한 조건
category_exclusions = {

    "주거·집수리": [
        "구민안전보험",
        "시민안전보험",
        "자전거보험",
        "개별공시지가"
    ],

    "출산·자녀교육": [
        "유기동물",
        "반려동물",
        "전동보장구안전교육"
    ],

    "의료·건강·돌봄": [
        "유기동물",
        "반려동물",
        "광견병",
        "가축방역"
    ]
}

# 9. 컬럼별 점수 설정
column_weights = {
    "서비스명": 5,
    "지원내용": 3,
    "서비스목적요약": 2
}

# 10. 문자열 공백 제거 함수
def normalize_text(text):

    return re.sub(
        r"\s+",
        "",
        str(text)
    )

# 11. 일치 키워드 검색 함수
def find_keywords(text, keywords):

    normalized_text = normalize_text(text)

    return [
        keyword
        for keyword in keywords
        if normalize_text(keyword) in normalized_text
    ]

# 12. 개선된 복지 분야 분류 함수
def classify_service(row):

    service_name = normalize_text(row["서비스명"])

    matched_categories = []
    matched_reasons = []
    matched_scores = []

    review_reasons = []

    # 서비스 범위 외 키워드 확인
    outside_matches = find_keywords(
        service_name,
        outside_keywords
    )

    if outside_matches:

        return pd.Series({
            "복지분야후보": "",
            "분류근거": ", ".join(outside_matches),
            "분류점수": "",
            "분류분야수": 0,
            "분류상태": "범위 외 후보",
            "검토사항": "서비스 범위 확인 필요"
        })

    # 6개 복지 분야 분석
    for category, keywords in category_keywords.items():

        score = 0
        reasons = []

        # 분야별 제외 조건 확인
        exclusions = category_exclusions.get(
            category,
            []
        )

        excluded_matches = find_keywords(
            service_name,
            exclusions
        )

        if excluded_matches:

            review_reasons.append(
                category + " 제외 후보: " +
                ", ".join(excluded_matches)
            )

            continue

        # 컬럼별 키워드 검색 및 점수 계산
        for column, weight in column_weights.items():

            found = find_keywords(
                row[column],
                keywords
            )

            if found:

                # 컬럼별 점수는 한 번만 부여
                score += weight

                reasons.append(
                    column + ": " +
                    ", ".join(found)
                )

        # 5점 이상이면 분야 후보로 지정
        if score >= 5:

            matched_categories.append(category)

            matched_scores.append(
                f"{category}: {score}점"
            )

            matched_reasons.append(
                category + " [" +
                " / ".join(reasons) + "]"
            )

        # 낮은 점수는 검토사항에 보존
        elif score > 0:

            review_reasons.append(
                f"{category}: {score}점 "
                + "(" + " / ".join(reasons) + ")"
            )

    category_count = len(matched_categories)

    # 분류 상태 설정
    if category_count == 1:
        status = "단일 분야 후보"

    elif category_count >= 2:
        status = "복수 분야 후보"

    else:
        status = "추가 검토"

    return pd.Series({
        "복지분야후보": " | ".join(matched_categories),
        "분류근거": " / ".join(matched_reasons),
        "분류점수": " | ".join(matched_scores),
        "분류분야수": category_count,
        "분류상태": status,
        "검토사항": " / ".join(review_reasons)
    })

# 13. 전체 자료에 분류 함수 적용
classification_result = personal_df.apply(
    classify_service,
    axis=1
)

# 14. 기존 자료와 분석 결과 연결
personal_df = pd.concat(
    [personal_df, classification_result],
    axis=1
)

# 15. 분류 상태별 자료 구분
single_df = personal_df[
    personal_df["분류상태"] == "단일 분야 후보"
].copy()

multiple_df = personal_df[
    personal_df["분류상태"] == "복수 분야 후보"
].copy()

review_df = personal_df[
    personal_df["분류상태"] == "추가 검토"
].copy()

outside_df = personal_df[
    personal_df["분류상태"] == "범위 외 후보"
].copy()

# 16. 전체 분류 결과 확인
print("\n===== 개선된 전체 분류 결과 =====")
print("전체 대상 자료 수:", len(personal_df))
print("단일 분야 후보:", len(single_df))
print("복수 분야 후보:", len(multiple_df))
print("추가 검토 자료:", len(review_df))
print("범위 외 후보:", len(outside_df))

# 17. 분야별 후보 자료 수 확인
print("\n===== 복지 분야별 후보 자료 수 =====")

category_total = 0

for category in category_keywords:

    category_df = personal_df[
        personal_df["복지분야후보"].str.contains(
            category,
            regex=False,
            na=False
        )
    ]

    count = len(category_df)
    category_total += count

    print(f"{category}: {count}건")

print("전체 분야 연결 수:", category_total)

# 18. 기존 문제 사례 개선 여부 확인
print("\n===== 기존 분류 문제 사례 확인 =====")

test_keywords = [
    "유기동물 입양",
    "구민안전보험",
    "성인용 보행기",
    "명절위문금",
    "출생축하용품",
    "치아홈메우기",
    "암표지자",
    "전동보장구 안전교육",
    "인플루엔자"
]

for keyword in test_keywords:

    result = personal_df[
        personal_df["서비스명"].str.contains(
            keyword,
            regex=False,
            na=False
        )
    ]

    print(f"\n[{keyword}]")
    print("검색 자료 수:", len(result))

    print(
        result[
            [
                "서비스명",
                "복지분야후보",
                "분류점수",
                "분류상태"
            ]
        ].head(5).to_string(index=False)
    )

# 19. 복수 분야 후보 예시
print("\n===== 복수 분야 후보 예시 =====")

print(
    multiple_df[
        [
            "서비스명",
            "복지분야후보",
            "분류점수"
        ]
    ].head(20).to_string(index=False)
)

# 20. 추가 검토 자료 분야별 현황
print("\n===== 추가 검토 자료 분야별 현황 =====")

print(
    review_df["서비스분야"]
    .value_counts()
    .to_string()
)

# 21. 추가 검토 자료 예시
print("\n===== 추가 검토 자료 예시 =====")

for field, group in review_df.groupby("서비스분야"):

    print(f"\n[{field}]")
    print("자료 수:", len(group))

    print(
        group[
            ["서비스명", "소관기관명", "검토사항"]
        ].head(5).to_string(index=False)
    )

# 22. 범위 외 후보 자료 확인
print("\n===== 범위 외 후보 자료 현황 =====")

print(
    outside_df["서비스분야"]
    .value_counts()
    .to_string()
)

print("\n===== 범위 외 후보 자료 예시 =====")

print(
    outside_df[
        ["서비스명", "소관기관명", "분류근거"]
    ].head(20).to_string(index=False)
)

# 23. 관악구 자료 별도 확인
gwanak_df = personal_df[
    personal_df["소관기관명"] == "서울특별시 관악구"
]

print("\n===== 관악구 분류 결과 =====")
print("관악구 자료 수:", len(gwanak_df))

print(
    gwanak_df[
        [
            "서비스명",
            "복지분야후보",
            "분류점수",
            "분류상태"
        ]
    ].to_string(index=False)
)

print("\n===== 관악구 분류 상태별 자료 수 =====")

print(
    gwanak_df["분류상태"]
    .value_counts()
    .to_string()
)

# 24. 최종 검증
classified_count = len(single_df) + len(multiple_df)

total_count = (
    len(single_df)
    + len(multiple_df)
    + len(review_df)
    + len(outside_df)
)

classification_ratio = (
    classified_count / len(personal_df) * 100
)

print("\n===== 최종 분류 결과 =====")
print("전체 대상 자료 수:", len(personal_df))
print("단일 분야 후보:", len(single_df))
print("복수 분야 후보:", len(multiple_df))
print("추가 검토 자료:", len(review_df))
print("범위 외 후보:", len(outside_df))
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

# 25. 15번 결과와 비교
print("\n===== 15번과 16번 결과 비교 =====")

comparison_df = pd.DataFrame({
    "구분": [
        "전체 대상",
        "단일 분야 후보",
        "복수 분야 후보",
        "미분류 및 검토 대상",
        "전체 분류 후보",
        "전체 분야 연결 수"
    ],

    "15번": [
        2230,
        863,
        260,
        1107,
        1123,
        1441
    ],

    "16번": [
        len(personal_df),
        len(single_df),
        len(multiple_df),
        len(review_df) + len(outside_df),
        classified_count,
        category_total
    ]
})

comparison_df["증감"] = (
    comparison_df["16번"]
    - comparison_df["15번"]
)

print(comparison_df.to_string(index=False))

print("\n15번 분류 후보 생성 비율: 50.36%")
print(f"16번 분류 후보 생성 비율: {classification_ratio:.2f}%")