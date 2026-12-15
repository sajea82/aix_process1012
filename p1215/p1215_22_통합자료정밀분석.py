import pandas as pd
import runpy
import io

from pathlib import Path
from contextlib import redirect_stdout

# 1. 기본 경로 설정
base_path = Path(__file__).resolve().parent

# 2. 21번 파일 경로
previous_file = (
    base_path
    / "p1215_21_공공데이터통합분석.py"
)

if not previous_file.exists():

    raise FileNotFoundError(
        "21번 Python 파일이 없습니다."
    )

# 3. 21번 실행 및 통합 자료 가져오기
with redirect_stdout(io.StringIO()):

    previous_result = runpy.run_path(
        str(previous_file)
    )

if not previous_result["final_check"]:

    raise SystemExit(
        "21번 통합 자료 검증 실패"
    )

merged_df = (
    previous_result["merged_df"].copy()
)

# 4. 기본 자료 확인
print("===== 통합 자료 기본 확인 =====")

print("전체 자료 수:", len(merged_df))
print("전체 컬럼 수:", len(merged_df.columns))

print(
    "서비스ID 중복 수:",
    merged_df["서비스ID"].duplicated().sum()
)

# 원본 비교용 복사본
before_df = merged_df.copy(deep=True)

# 5. 수정일시 날짜 변환
print("\n===== 수정일시 정밀 분석 =====")

basic_date = pd.to_datetime(
    merged_df["기본_수정일시"],
    format="%Y%m%d%H%M%S",
    errors="coerce"
)

detail_date = pd.to_datetime(
    merged_df["상세_수정일시"],
    format="%Y-%m-%d",
    errors="coerce"
)

# 6. 날짜 변환 오류 확인
basic_date_error = basic_date.isna()

detail_date_error = detail_date.isna()

valid_date = (
    ~basic_date_error
    & ~detail_date_error
)

# 7. 날짜 부분만 비교
date_same = (
    valid_date
    & basic_date.dt.normalize().eq(
        detail_date.dt.normalize()
    )
)

date_different = (
    valid_date
    & ~date_same
)

date_error = ~valid_date

print("전체 자료 수:", len(merged_df))

print(
    "기본정보 날짜 변환 불가:",
    basic_date_error.sum()
)

print(
    "상세정보 날짜 변환 불가:",
    detail_date_error.sum()
)

print("날짜 일치:", date_same.sum())

print(
    "날짜 불일치:",
    date_different.sum()
)

print("날짜 비교 불가:", date_error.sum())

date_check = (
    date_same.sum()
    + date_different.sum()
    + date_error.sum()
    == len(merged_df)
)

print("날짜 분석 수량 검증:", date_check)

# 8. 날짜 불일치 자료 확인
date_review_df = merged_df[
    date_different | date_error
]

print("\n날짜 추가 검토 자료:")

print(
    date_review_df[
        [
            "서비스ID",
            "기본_서비스명",
            "기본_수정일시",
            "상세_수정일시"
        ]
    ].head(20).to_string(index=False)
)

# 9. 줄바꿈 형식 통일 함수
def normalize_text(value):

    value = str(value)

    value = value.replace(
        "\r\n", "\n"
    )

    value = value.replace(
        "\r", "\n"
    )

    return value


# 10. 지원내용 및 지원대상 비교
print("\n===== 줄바꿈 정밀 분석 =====")

text_results = []

for column in [
    "지원내용",
    "지원대상"
]:

    left = merged_df[
        f"기본_{column}"
    ]

    right = merged_df[
        f"상세_{column}"
    ]

    # 가공 전 비교
    before_same = left.eq(right)

    # 줄바꿈 형식 통일
    left_normalized = left.map(
        normalize_text
    )

    right_normalized = right.map(
        normalize_text
    )

    # 가공 후 비교
    after_same = (
        left_normalized.eq(
            right_normalized
        )
    )

    # 줄바꿈 통일로 해결된 자료
    resolved = (
        ~before_same & after_same
    )

    # 여전히 다른 자료
    remaining = ~after_same

    text_results.append({
        "컬럼명": column,
        "가공전동일": int(before_same.sum()),
        "가공전불일치": int((~before_same).sum()),
        "줄바꿈차이해결": int(resolved.sum()),
        "가공후동일": int(after_same.sum()),
        "남은불일치": int(remaining.sum()),
        "검증": (
            after_same.sum()
            + remaining.sum()
            == len(merged_df)
        )
    })

    print(f"\n[{column}]")

    print(
        "가공 전 불일치:",
        (~before_same).sum()
    )

    print(
        "줄바꿈 통일 후 불일치:",
        remaining.sum()
    )

    remaining_df = merged_df[
        remaining
    ]

    for _, row in (
        remaining_df.head(5).iterrows()
    ):

        print("-" * 50)

        print(
            "서비스ID:",
            row["서비스ID"]
        )

        print(
            "서비스명:",
            row["기본_서비스명"]
        )

        print(
            "기본정보:",
            repr(row[f"기본_{column}"])
        )

        print(
            "상세정보:",
            repr(row[f"상세_{column}"])
        )

text_result_df = pd.DataFrame(
    text_results
)

print("\n===== 줄바꿈 분석 요약 =====")

print(
    text_result_df.to_string(index=False)
)

# 11. 지원유형 분리 함수
def split_types(value):

    return {
        item.strip()
        for item in value.split("||")
        if item.strip()
    }


# 12. 지원유형 정밀 분석
print("\n===== 지원유형 정밀 분석 =====")

type_results = []

for _, row in merged_df.iterrows():

    basic_types = split_types(
        row["기본_지원유형"]
    )

    detail_types = split_types(
        row["상세_지원유형"]
    )

    # 양쪽 모두 빈값
    if not basic_types and not detail_types:

        status = "양쪽 빈값"

    # 기본정보만 존재
    elif basic_types and not detail_types:

        status = "기본정보만 존재"

    # 상세정보만 존재
    elif detail_types and not basic_types:

        status = "상세정보만 존재"

    # 지원유형이 동일
    elif basic_types == detail_types:

        status = "지원유형 동일"

    # 기본정보가 상세정보를 모두 포함
    elif detail_types.issubset(basic_types):

        status = "기본정보가 상세정보 포함"

    # 상세정보가 기본정보를 모두 포함
    elif basic_types.issubset(detail_types):

        status = "상세정보가 기본정보 포함"

    # 일부 유형만 동일
    elif basic_types & detail_types:

        status = "일부 지원유형만 일치"

    # 완전히 다른 지원유형
    else:

        status = "지원유형 완전 불일치"

    type_results.append({
        "서비스ID": row["서비스ID"],
        "서비스명": row["기본_서비스명"],
        "기본지원유형": row["기본_지원유형"],
        "상세지원유형": row["상세_지원유형"],
        "비교결과": status
    })

type_result_df = pd.DataFrame(
    type_results
)

type_counts = (
    type_result_df["비교결과"]
    .value_counts()
)

print(type_counts.to_string())

print(
    "지원유형 분석 수량 검증:",
    type_counts.sum() == len(merged_df)
)

# 13. 지원유형 추가 검토 자료
type_review_df = type_result_df[
    type_result_df["비교결과"].isin([
        "상세정보만 존재",
        "상세정보가 기본정보 포함",
        "일부 지원유형만 일치",
        "지원유형 완전 불일치"
    ])
]

print(
    "\n지원유형 추가 검토 자료 수:",
    len(type_review_df)
)

print(
    type_review_df.head(20)
    .to_string(index=False)
)

# 14. 신청방법 유형 분석
print("\n===== 기본정보 신청방법 분석 =====")

application_counts = (
    merged_df["기본_신청방법"]
    .replace("", "(빈값)")
    .value_counts()
)

print(
    application_counts.to_string()
)

# 15. 신청방법 빈값 확인
basic_application_empty = (
    merged_df["기본_신청방법"]
    .str.strip()
    .eq("")
)

detail_application_empty = (
    merged_df["상세_신청방법"]
    .str.strip()
    .eq("")
)

print(
    "\n기본정보 신청방법 빈값:",
    basic_application_empty.sum()
)

print(
    "상세정보 신청방법 빈값:",
    detail_application_empty.sum()
)

# 16. 상세 신청방법으로 보완 가능
application_fill = (
    basic_application_empty
    & ~detail_application_empty
)

print(
    "상세 신청방법만 존재:",
    application_fill.sum()
)

print(
    merged_df.loc[
        application_fill,
        [
            "서비스ID",
            "기본_서비스명",
            "기본_신청방법",
            "상세_신청방법"
        ]
    ].to_string(index=False)
)

# 17. 접수기관 비교
print("\n===== 접수기관 정밀 분석 =====")

basic_office = (
    merged_df["기본_접수기관"]
    .str.strip()
)

detail_office = (
    merged_df["상세_접수기관명"]
    .str.strip()
)

basic_office_empty = basic_office.eq("")

detail_office_empty = detail_office.eq("")

office_both_empty = (
    basic_office_empty
    & detail_office_empty
)

office_basic_only = (
    ~basic_office_empty
    & detail_office_empty
)

office_detail_only = (
    basic_office_empty
    & ~detail_office_empty
)

office_same = (
    ~basic_office_empty
    & ~detail_office_empty
    & basic_office.eq(detail_office)
)

office_different = (
    ~basic_office_empty
    & ~detail_office_empty
    & basic_office.ne(detail_office)
)

print(
    "양쪽 모두 빈값:",
    office_both_empty.sum()
)

print(
    "기본정보만 존재:",
    office_basic_only.sum()
)

print(
    "상세정보만 존재:",
    office_detail_only.sum()
)

print(
    "양쪽 내용 동일:",
    office_same.sum()
)

print(
    "양쪽 내용 불일치:",
    office_different.sum()
)

office_check = (
    office_both_empty.sum()
    + office_basic_only.sum()
    + office_detail_only.sum()
    + office_same.sum()
    + office_different.sum()
    == len(merged_df)
)

print(
    "접수기관 분석 수량 검증:",
    office_check
)

# 18. 접수기관 불일치 예시
print("\n접수기관 불일치 예시:")

print(
    merged_df.loc[
        office_different,
        [
            "서비스ID",
            "기본_서비스명",
            "기본_접수기관",
            "상세_접수기관명"
        ]
    ].head(10).to_string(index=False)
)

# 19. 관악구 자체 사업 추출
gwanak_df = merged_df[
    merged_df["기본_소관기관명"]
    .eq("서울특별시 관악구")
].copy()

print("\n===== 관악구 정밀 분석 =====")

print("관악구 자체 사업 수:", len(gwanak_df))

# 20. 내용 상태 구분 함수
def information_status(value):

    value = str(value).strip()

    # 공백 제거 후 단순 표시값 확인
    compact = "".join(value.split())

    compact = compact.rstrip(".")

    if compact == "":

        return "빈값"

    elif compact in [
        "해당없음",
        "없음",
        "해당사항없음"
    ]:

        return "없음 표시"

    elif compact in [
        "-",
        "미정",
        "미입력",
        "확인필요"
    ]:

        return "추가 확인 표시"

    else:

        return "내용 존재"


# 21. 관악구 주요 정보 상태 분석
check_columns = [
    "기본_지원대상",
    "기본_선정기준",
    "기본_접수기관",
    "상세_접수기관명",
    "상세_구비서류",
    "상세_공무원확인구비서류",
    "상세_본인확인필요구비서류",
    "상세_신청방법",
    "상세_온라인신청사이트URL",
    "상세_문의처"
]

information_results = []

for column in check_columns:

    status = gwanak_df[column].map(
        information_status
    )

    information_results.append({
        "컬럼명": column,
        "내용존재": int(
            status.eq("내용 존재").sum()
        ),
        "없음표시": int(
            status.eq("없음 표시").sum()
        ),
        "빈값": int(
            status.eq("빈값").sum()
        ),
        "추가확인표시": int(
            status.eq("추가 확인 표시").sum()
        )
    })

information_df = pd.DataFrame(
    information_results
)

print("\n===== 관악구 정보 상태 분석 =====")

print(
    information_df.to_string(index=False)
)

# 22. 관악구 접수기관 및 신청방법 확인
print("\n===== 관악구 접수기관 확인 =====")

print(
    gwanak_df[
        [
            "기본_서비스명",
            "기본_접수기관",
            "상세_접수기관명",
            "기본_신청방법"
        ]
    ].to_string(index=False)
)

# 23. 관악구 구비서류 실제 내용 확인
print("\n===== 관악구 구비서류 실제 내용 =====")

for _, row in gwanak_df.iterrows():

    print("-" * 60)

    print(
        "서비스ID:",
        row["서비스ID"]
    )

    print(
        "서비스명:",
        row["기본_서비스명"]
    )

    print(
        "구비서류:",
        row["상세_구비서류"]
    )

    print(
        "공무원 확인 구비서류:",
        row["상세_공무원확인구비서류"]
    )

    print(
        "본인 확인 필요 구비서류:",
        row["상세_본인확인필요구비서류"]
    )

# 24. 관악구 온라인 신청 정보 확인
online_df = gwanak_df[
    gwanak_df["상세_온라인신청사이트URL"]
    .str.strip()
    .ne("")
]

print("\n===== 관악구 온라인 신청 정보 =====")

print(
    "온라인 신청 URL 존재:",
    len(online_df)
)

print(
    online_df[
        [
            "기본_서비스명",
            "상세_온라인신청사이트URL"
        ]
    ].to_string(index=False)
)

# 25. 통합 가능 컬럼 분석
print("\n===== 통합 가능 컬럼 분석 =====")

integration_results = [
    {
        "컬럼명": "서비스ID",
        "처리방향": "통합 완료"
    },
    {
        "컬럼명": "서비스명",
        "처리방향": "통합 가능 후보"
    },
    {
        "컬럼명": "소관기관명",
        "처리방향": "통합 가능 후보"
    },
    {
        "컬럼명": "선정기준",
        "처리방향": "통합 가능 후보"
    },
    {
        "컬럼명": "신청기한",
        "처리방향": "통합 가능 후보"
    },
    {
        "컬럼명": "신청기한유형",
        "처리방향": "통합 가능 후보"
    },
    {
        "컬럼명": "수정일시",
        "처리방향": (
            "날짜 통합 검토"
            if date_same.all()
            else "별도 유지 및 추가 검토"
        )
    },
    {
        "컬럼명": "신청방법",
        "처리방향": "유형과 상세 설명 분리"
    },
    {
        "컬럼명": "지원내용",
        "처리방향": (
            "줄바꿈 통일 후 통합 검토"
            if text_result_df.loc[
                text_result_df["컬럼명"]
                .eq("지원내용"),
                "남은불일치"
            ].iloc[0] == 0
            else "추가 검토"
        )
    },
    {
        "컬럼명": "지원대상",
        "처리방향": (
            "줄바꿈 통일 후 통합 검토"
            if text_result_df.loc[
                text_result_df["컬럼명"]
                .eq("지원대상"),
                "남은불일치"
            ].iloc[0] == 0
            else "추가 검토"
        )
    },
    {
        "컬럼명": "지원유형",
        "처리방향": (
            "기본정보 활용 검토"
            if len(type_review_df) == 0
            else "추가 검토"
        )
    },
    {
        "컬럼명": "접수기관",
        "처리방향": "내용 비교 후 결정"
    }
]

integration_df = pd.DataFrame(
    integration_results
)

print(
    integration_df.to_string(index=False)
)

# 26. 예상 통합 컬럼 수 계산
# 현재 91개 컬럼에서 완전히 동일한
# 중복 컬럼 6개를 통합하는 경우

estimated_columns = (
    len(merged_df.columns) - 6
)

# 날짜 통합 후보
if date_same.all():

    estimated_columns -= 1

# 줄바꿈 통일 후 동일한 컬럼
for _, row in text_result_df.iterrows():

    if row["남은불일치"] == 0:

        estimated_columns -= 1

# 지원유형 통합 후보
if len(type_review_df) == 0:

    estimated_columns -= 1

print("\n===== 예상 통합 컬럼 수 =====")

print(
    "현재 통합 컬럼 수:",
    len(merged_df.columns)
)

print(
    "예상 통합 컬럼 수:",
    estimated_columns
)

print("신청방법은 2개 컬럼으로 유지")

print("접수기관은 현재 별도 유지")

print("최종 컬럼 수는 검토 후 확정")

# 27. 분석 전후 자료 비교
original_equal = (
    before_df.equals(merged_df)
)

information_check = (
    information_df[
        [
            "내용존재",
            "없음표시",
            "빈값",
            "추가확인표시"
        ]
    ].sum(axis=1)
    .eq(len(gwanak_df))
    .all()
)

# 28. 최종 검증
final_check = all([
    len(merged_df) == 10870,
    len(merged_df.columns) == 91,
    merged_df["서비스ID"].duplicated().sum() == 0,
    date_check,
    text_result_df["검증"].all(),
    len(type_result_df) == len(merged_df),
    office_check,
    information_check,
    original_equal
])

print("\n===== 최종 검증 결과 =====")

print("전체 자료 수:", len(merged_df))

print(
    "현재 통합 컬럼 수:",
    len(merged_df.columns)
)

print(
    "예상 통합 컬럼 수:",
    estimated_columns
)

print("날짜 분석 검증:", date_check)

print(
    "줄바꿈 분석 검증:",
    text_result_df["검증"].all()
)

print(
    "지원유형 분석 검증:",
    len(type_result_df) == len(merged_df)
)

print("접수기관 분석 검증:", office_check)

print(
    "관악구 정보 상태 분석 검증:",
    information_check
)

print(
    "분석 전후 통합 자료 일치:",
    original_equal
)

print("최종 검증 결과:", final_check)

if final_check:

    print("\n통합 자료 정밀 분석 정상 완료")

else:

    print("\n정밀 분석 결과 추가 확인 필요")

print("\n원본 파일 변경 없음")
print("새로운 CSV 파일 생성 없음")