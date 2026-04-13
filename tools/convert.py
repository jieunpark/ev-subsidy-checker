#!/usr/bin/env python3
"""
Excel → JSON 변환 스크립트
사용법: python3 tools/convert.py <엑셀파일> [출력JSON파일]
예시:
  python3 tools/convert.py ~/Downloads/총괄현황(전기자동차\ 승용).xls
  python3 tools/convert.py ~/Downloads/총괄현황(전기자동차\ 승용).xls data/승용.json
"""
import sys
import json
import pandas as pd
from pathlib import Path


def excel_to_json(excel_path: str) -> list:
    df = pd.read_excel(excel_path, sheet_name=0, header=None)

    data_rows = df[
        df.iloc[:, 0].notna() &
        (df.iloc[:, 0] != '시도') &
        (df.iloc[:, 0] != '총괄현황(전기차)') &
        df.iloc[:, 1].notna()
    ]

    result = []
    for _, row in data_rows.iterrows():
        try:
            def num(col):
                v = row.iloc[col]
                return float(v) if pd.notna(v) else 0.0

            def num_multiline(col):
                v = row.iloc[col]
                if pd.notna(v):
                    try:
                        return float(str(v).split('\n')[0].strip())
                    except Exception:
                        return 0.0
                return 0.0

            announced  = num(5)
            applied    = num(11)
            delivered  = num(19)
            remaining  = num(16)
            delivery_remaining = num_multiline(20)
            rate = round(applied / announced * 100) if announced > 0 else 0

            result.append({
                "sido":              str(row.iloc[0]),
                "region":            str(row.iloc[1]),
                "announced":         int(announced),
                "applied":           int(applied),
                "delivered":         int(delivered),
                "deliveryRemaining": int(delivery_remaining),
                "remaining":         int(remaining),
                "rate":              rate,
            })
        except Exception:
            pass

    return result


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 tools/convert.py <엑셀파일> [출력JSON파일]")
        sys.exit(1)

    excel_path = sys.argv[1]
    data = excel_to_json(excel_path)

    if len(sys.argv) >= 3:
        out_path = Path(sys.argv[2])
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding='utf-8'
        )
        print(f"저장 완료: {out_path}  ({len(data)}개 지역)")
    else:
        # stdout 으로 출력 (update.py 파이프 연결용)
        print(json.dumps(data, ensure_ascii=False, separators=(',', ':')))


if __name__ == '__main__':
    main()
