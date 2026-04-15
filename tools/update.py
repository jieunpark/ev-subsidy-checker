#!/usr/bin/env python3
"""
JSON → index.html 데이터 업데이트 스크립트
사용법: python3 tools/update.py <json파일> [html파일] [--type 승용|화물]
예시:
  python3 tools/update.py data/승용.json
  python3 tools/update.py data/화물.json --type 화물
  python3 tools/update.py data/승용.json preview/index.html
  cat data/승용.json | python3 tools/update.py - --type 화물
"""
import sys
import json
import re
import argparse
from pathlib import Path
from datetime import date

HTML_PATH = Path(__file__).parent.parent / 'preview' / 'index.html'

MARKERS = {
    '승용': ('// ==DATA_START==',       '// ==DATA_END==',       'const DATA = '),
    '화물': ('// ==DATA_CARGO_START==', '// ==DATA_CARGO_END==', 'const DATA_CARGO = '),
}


def update_html(data: list, html_path: Path = HTML_PATH, vehicle_type: str = '승용'):
    marker_start, marker_end, var_name = MARKERS[vehicle_type]
    content = html_path.read_text(encoding='utf-8')

    new_block = (
        f'{marker_start}\n'
        # </script> 문자열이 있으면 스크립트 태그가 조기 종료되므로 이스케이프
        f'{var_name}{json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</script>", "<\\/script>")};'
        f'\n{marker_end}'
    )

    pattern = re.compile(
        re.escape(marker_start) + r'.*?' + re.escape(marker_end),
        re.DOTALL
    )

    if not pattern.search(content):
        print(f"오류: HTML 파일에서 DATA 마커({marker_start})를 찾을 수 없습니다.")
        sys.exit(1)

    # lambda 사용: re.sub 대체 문자열에서 \n 등이 리터럴로 변환되는 것 방지
    updated = pattern.sub(lambda m: new_block, content)

    # 업데이트 날짜 교체
    today = date.today().strftime('%Y-%m-%d')
    updated = re.sub(
        r'(<span class="data-updated">업데이트 : )[\d-]+(</span>)',
        rf'\g<1>{today}\g<2>',
        updated
    )

    html_path.write_text(updated, encoding='utf-8')
    print(f"업데이트 완료: {html_path}  ({len(data)}개 지역, 차종={vehicle_type})")


def main():
    parser = argparse.ArgumentParser(description='JSON → index.html 데이터 교체')
    parser.add_argument('json', help='JSON 파일 경로 (또는 - 로 stdin)')
    parser.add_argument('html', nargs='?', default=str(HTML_PATH), help='HTML 파일 경로')
    parser.add_argument('--type', choices=['승용', '화물'], default='승용', help='차종 (기본: 승용)')
    args = parser.parse_args()

    if args.json == '-':
        raw = sys.stdin.read()
    else:
        raw = Path(args.json).read_text(encoding='utf-8')

    data = json.loads(raw)
    update_html(data, Path(args.html), args.type)


if __name__ == '__main__':
    main()
