# ⚡ 전기자동차 보조금 소진 현황

지역별 전기자동차 보조금 접수 소진율을 조회할 수 있는 단일 HTML 페이지입니다.  
워드프레스 Custom HTML 블록에 바로 붙여넣어 사용합니다.

---

## 폴더 구조

```
ev-subsidy-checker/
├── preview/
│   └── index.html       ← 워드프레스에 붙여넣을 최종 파일
├── tools/
│   ├── convert.py       ← 엑셀 → JSON 변환
│   ├── update.py        ← JSON → index.html 데이터 교체
│   └── sync.py          ← 엑셀 → index.html 한 번에 처리 (권장)
└── data/                ← JSON 파일 저장 폴더 (선택)
```

---

## 데이터 업데이트 방법

### 사전 준비

```bash
pip3 install pandas xlrd
```

---

### 방법 1 — 엑셀을 받으면 바로 HTML 업데이트 (가장 편함)

엑셀 파일을 `downloads/ev-money-data.xls`로 저장 후:

**승용차:**
```bash
python3 tools/sync.py downloads/ev-money-data.xls
```

**화물차:**
```bash
python3 tools/sync.py downloads/ev-money-data.xls --type 화물
```

완료되면 `preview/index.html` 안의 데이터가 자동으로 교체됩니다.

JSON 파일도 함께 저장하고 싶다면:

```bash
python3 tools/sync.py downloads/ev-money-data.xls --save-json data/승용.json
python3 tools/sync.py downloads/ev-money-data.xls --type 화물 --save-json data/화물.json
```

---

### 방법 2 — 단계별로 나눠서 처리

**① 엑셀 → JSON 변환**

```bash
# 승용차
python3 tools/convert.py downloads/ev-money-data.xls data/승용.json --type 승용

# 화물차
python3 tools/convert.py downloads/ev-money-data.xls data/화물.json --type 화물
```

**② JSON → index.html 업데이트**

```bash
# 승용차
python3 tools/update.py data/승용.json

# 화물차
python3 tools/update.py data/화물.json --type 화물
```

---

### 방법 3 — JSON을 직접 전달받은 경우

Claude로부터 JSON 데이터를 받은 경우, 파일로 저장 후 아래 명령어를 실행하세요.

```bash
# 승용차
python3 tools/update.py data/승용.json

# 화물차
python3 tools/update.py data/화물.json --type 화물
```

---

## 워드프레스 적용 방법

1. `preview/index.html` 파일을 텍스트 에디터로 열기
2. 전체 내용 복사 (`Cmd+A` → `Cmd+C`)
3. 워드프레스 에디터 → **Custom HTML 블록** 추가
4. 복사한 내용 붙여넣기
5. 페이지 저장 및 게시

---

## 소진율 색상 기준

| 색상 | 기준 | 의미 |
|------|------|------|
| 🔴 빨강 | 90% 이상 | 거의 마감 |
| 🟡 노랑 | 60~89% | 보통 |
| 🟢 초록 | 60% 미만 | 여유 있음 |

> **소진율** = 접수대수 ÷ 민간공고대수 × 100

---

## 차종 확장 예정

| 차종 | 상태 |
|------|------|
| 승용차 | ✅ 운영 중 |
| 화물차 | 🔜 준비중 |
| 승합차 | 🔜 준비중 |
