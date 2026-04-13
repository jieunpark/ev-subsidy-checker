#!/usr/bin/env python3
"""
Excel → JSON 변환 스크립트
사용법: python3 tools/convert.py <엑셀파일> [출력JSON파일] [--type 승용|화물]
예시:
  python3 tools/convert.py ~/Downloads/총괄현황(전기자동차\ 승용).xls
  python3 tools/convert.py ~/Downloads/총괄현황(전기자동차\ 화물).xls data/화물.json --type 화물
"""
import sys
import json
import argparse
import pandas as pd
from pathlib import Path


def _num(v):
    """셀 값을 float으로 변환 (NA → 0)"""
    if pd.isna(v):
        return 0.0
    try:
        return float(str(v).strip())
    except Exception:
        return 0.0


def _parse_multiline(v):
    """
    멀티라인 셀을 파싱하여 [전체, 우선순위, 법인, 택시/택배, 일반] 리스트로 반환.
    예: "5050\n (1518)\n (160)\n (494)\n (2878)" → [5050, 1518, 160, 494, 2878]
    """
    if pd.isna(v):
        return [0, 0, 0, 0, 0]
    lines = [l.strip().lstrip('(').rstrip(')').replace(',', '').strip()
             for l in str(v).split('\n') if l.strip()]
    result = []
    for l in lines:
        try:
            result.append(int(float(l)))
        except Exception:
            pass
    # 부족한 경우 0 패딩
    while len(result) < 5:
        result.append(0)
    return result[:5]


def excel_to_json(excel_path: str, special_key: str = 'taxi') -> list:
    """
    엑셀 파일을 읽어 지역별 보조금 데이터 리스트로 변환.
    special_key: 승용='taxi', 화물='delivery'
    컬럼 구조:
      col0=시도, col1=지역명
      col5=공고전체, col6=우선순위, col7=법인기관, col8=택시/택배, col9=일반
      col11=접수전체, col12=우선순위, col13=법인, col14=택시/택배, col15=일반
      col16=접수잔여전체, col17=일반잔여
      col18=출고(멀티라인: 전체\n우선\n법인\n특수\n일반)
      col19=출고전체(단일)
      col20=출고잔여(멀티라인: 전체\n우선\n법인\n특수\n일반)
    """
    df = pd.read_excel(excel_path, sheet_name=0, header=None)

    data_rows = df[
        df.iloc[:, 0].notna() &
        (~df.iloc[:, 0].astype(str).str.strip().isin(['시도', '총괄현황(전기차)', '합계', '계'])) &
        df.iloc[:, 1].notna()
    ]

    result = []
    for _, row in data_rows.iterrows():
        try:
            r = row.tolist()

            # 공고대수
            ann_total    = int(_num(r[5]))
            ann_priority = int(_num(r[6]))
            ann_corp     = int(_num(r[7]))
            ann_special  = int(_num(r[8]))
            ann_general  = int(_num(r[9]))

            # 접수대수
            app_total    = int(_num(r[11]))
            app_priority = int(_num(r[12]))
            app_corp     = int(_num(r[13]))
            app_special  = int(_num(r[14]))
            app_general  = int(_num(r[15]))

            # 출고대수 (멀티라인)
            dlv = _parse_multiline(r[18])
            dlv_total, dlv_priority, dlv_corp, dlv_special, dlv_general = dlv

            # 출고잔여 (멀티라인)
            dlvr = _parse_multiline(r[20])
            dlvr_total, dlvr_priority, dlvr_corp, dlvr_special, dlvr_general = dlvr

            # 접수잔여
            rem_total   = int(_num(r[16]))
            rem_general = int(_num(r[17]))

            # 비고 (V열 = col21) — 제어문자 제거
            note_raw = r[21] if len(r) > 21 else None
            if pd.notna(note_raw) and str(note_raw).strip() not in ('', 'nan'):
                import re as _re
                # 제어문자 및 백틱 제거 (JS 템플릿 리터럴 오염 방지)
                note = _re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f`]', '', str(note_raw).strip())
            else:
                note = ''

            rate = round(app_total / ann_total * 100) if ann_total > 0 else 0

            result.append({
                "sido":   str(row.iloc[0]).strip(),
                "region": str(row.iloc[1]).strip(),
                "announced": {
                    "total":         ann_total,
                    "priority":      ann_priority,
                    "corp":          ann_corp,
                    special_key:     ann_special,
                    "general":       ann_general,
                },
                "applied": {
                    "total":         app_total,
                    "priority":      app_priority,
                    "corp":          app_corp,
                    special_key:     app_special,
                    "general":       app_general,
                },
                "delivered": {
                    "total":         dlv_total,
                    "priority":      dlv_priority,
                    "corp":          dlv_corp,
                    special_key:     dlv_special,
                    "general":       dlv_general,
                },
                "deliveryRemaining": {
                    "total":         dlvr_total,
                    "priority":      dlvr_priority,
                    "corp":          dlvr_corp,
                    special_key:     dlvr_special,
                    "general":       dlvr_general,
                },
                "remaining": {
                    "total":   rem_total,
                    "general": rem_general,
                },
                "rate": rate,
                "note": note,
            })
        except Exception:
            pass

    return result


def main():
    parser = argparse.ArgumentParser(description='Excel → JSON 변환')
    parser.add_argument('excel',    help='엑셀 파일 경로')
    parser.add_argument('output',   nargs='?', help='출력 JSON 파일 경로 (생략 시 stdout)')
    parser.add_argument('--type',   choices=['승용', '화물'], default='승용',
                        help='차종 (승용=택시키, 화물=택배키, 기본: 승용)')
    args = parser.parse_args()

    special_key = 'taxi' if args.type == '승용' else 'delivery'
    data = excel_to_json(args.excel, special_key=special_key)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding='utf-8'
        )
        print(f"저장 완료: {out_path}  ({len(data)}개 지역)")
    else:
        print(json.dumps(data, ensure_ascii=False, separators=(',', ':')))


if __name__ == '__main__':
    main()
