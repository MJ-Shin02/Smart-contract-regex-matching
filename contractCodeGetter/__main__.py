"""로컬 Solidity 파일 하나에 연구용 매칭 규칙을 적용한다."""

import argparse
from pathlib import Path

from .matching import match_source


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, metavar="FILE.sol", help="UTF-8 Solidity 파일")
    args = parser.parse_args()
    path = args.source
    if path.suffix.lower() != ".sol" or not path.is_file():
        parser.error(f"읽을 .sol 파일을 찾을 수 없습니다: {path}")
    try:
        source = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        parser.error(f"파일을 읽을 수 없습니다: {error}")

    print(path.name)
    results = match_source(source)
    width = max(map(len, results))
    for rule, matched in results.items():
        status = "MATCH" if matched else "NO_MATCH"
        print(f"{rule:<{width}}  {status}")


if __name__ == "__main__":
    main()
