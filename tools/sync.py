#!/usr/bin/env python3
"""
Excel → JSON → index.html 한 번에 처리
사용법: python3 tools/sync.py <엑셀파일> [html파일] [--type 승용|화물] [--save-json <경로>]
예시:
  python3 tools/sync.py ~/Downloads/총괄현황(전기자동차\ 승용).xls
  python3 tools/sync.py ~/Downloads/총괄현황(전기자동차\ 화물).xls --type 화물
  python3 tools/sync.py ~/Downloads/총괄현황(전기자동차\ 승용).xls --save-json data/승용.json
"""
import sys
import json
import argparse
from pathlib import Path

# 같은 tools/ 폴더의 모듈 import
sys.path.insert(0, str(Path(__file__).parent))
from convert import excel_to_json
from update  import update_html, HTML_PATH


def main():
    parser = argparse.ArgumentParser(description='Excel → index.html 동기화')
    parser.add_argument('excel',       help='엑셀 파일 경로')
    parser.add_argument('html',        nargs='?', default=str(HTML_PATH), help='HTML 파일 경로 (기본값: preview/index.html)')
    parser.add_argument('--type',      choices=['승용', '화물'], default='승용', help='차종 (기본: 승용)')
    parser.add_argument('--save-json', metavar='PATH', help='JSON 파일로도 저장할 경로')
    args = parser.parse_args()

    special_key = 'taxi' if args.type == '승용' else 'delivery'
    print(f"1) 엑셀 변환 중: {args.excel}")
    data = excel_to_json(args.excel, special_key=special_key)
    print(f"   → {len(data)}개 지역 파싱 완료")

    if args.save_json:
        out = Path(args.save_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f"   → JSON 저장: {out}")

    print(f"2) HTML 업데이트 중: {args.html}  (차종={args.type})")
    update_html(data, Path(args.html), args.type)
    print("완료!")


if __name__ == '__main__':
    main()
