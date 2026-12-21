"""연구 수집기의 소스 선별과 Item 생성을 로컬 예제로 재현한다."""

from pathlib import Path

import scrapy

from contractCodeGetter.items import SourceCodeGetterItem
from contractCodeGetter.matching import match_source


EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "Identity.html"


class CodegetterSpider(scrapy.Spider):
    name = "codeGetter"
    start_urls = [EXAMPLE.as_uri()]

    def parse(self, response):
        source = response.xpath("//pre[@id='editor']/text()").get()
        if source is None:
            raise ValueError("예제 페이지에서 Solidity 본문을 찾을 수 없습니다.")
        # 연구용 ZIP에서 선택되어 있던 기본 유형을 사용한다.
        if match_source(source)["integeroverflow"]:
            yield SourceCodeGetterItem(filename=EXAMPLE.stem, sourceCode=source)
