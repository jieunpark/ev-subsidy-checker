#!/usr/bin/env python3
"""
JSON → index.html 데이터 업데이트 스크립트
사용법: python3 tools/update.py <json파일> [html파일]
예시:
  python3 tools/update.py data/승용.json
  python3 tools/update.py data/승용.json preview/index.html
  cat data/승용.json | python3 tools/update.py -
"""
import sys
import json
import re
from pathlib import Path

HTML_PATH = Path(__file__).parent.parent / 'preview' / 'index.html'
MARKER_START = '// ==DATA_START=='
MARKER_END   = '// ==DATA_END=='


def update_html(data: list, html_path: Path = HTML_PATH):
    content = html_path.read_text(encoding='utf-8')

    new_block = (
        f'{MARKER_START}\n'
        f'const DATA = {json.dumps(data, ensure_ascii=False, separators=(",", ":"))};'
        f'\n{MARKER_END}'
    )

    pattern = re.compile(
        re.escape(MARKER_START) + r'.*?' + re.escape(MARKER_END),
        re.DOTALL
    )

    if not pattern.search(content):
        print("오류: HTML 파일에서 DATA 마커를 찾을 수 없습니다.")
        sys.exit(1)

    updated = pattern.sub(new_block, content)
    html_path.write_text(updated, encoding='utf-8')
    print(f"업데이트 완료: {html_path}  ({len(data)}개 지역)")


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 tools/update.py <json파일 또는 -> [html파일]")
        sys.exit(1)

    json_arg  = sys.argv[1]
    html_path = Path(sys.argv[2]) if len(sys.argv) >= 3 else HTML_PATH

    if json_arg == '-':
        raw = sys.stdin.read()
    else:
        raw = Path(json_arg).read_text(encoding='utf-8')

    data = json.loads(raw)
    update_html(data, html_path)


if __name__ == '__main__':
    main()
