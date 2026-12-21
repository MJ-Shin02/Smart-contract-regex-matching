# 스마트 컨트랙트 정규식 패턴매칭 프레임워크

**정규식이 고른 Solidity 코드를 분석 도구도 취약하다고 판단할까?** 이 연구는 이더리움에 공개된 컨트랙트에서 네 가지 코드 패턴을 수집하고, 사람이 검토한 결과와 분석 도구의 판정을 비교했다. 재진입 패턴으로 선별한 24건 가운데 VaaS가 탐지한 건수는 18건, Mythril이 탐지한 건수는 3건이었다.

성신여자대학교 융합보안공학과 · **신미진**(제1저자), 유민정, 강서연, 최서우, 김성민 · 한국정보통신학회논문지, 2024년 4월. [논문 DOI](https://doi.org/10.6109/jkiice.2024.28.4.454)

## 빠른 실행

저장소 최상위 폴더에서 실행한다. 기본 예제에는 Python 3.12 또는 3.13만 있으면 된다. 동봉한 `Identity.sol`은 입력값을 그대로 반환하는 함수 하나로 구성되어 있다.

```bash
python -m contractCodeGetter examples/Identity.sol
```

```text
Identity.sol
reentrancy                MATCH
integeroverflow           MATCH
publictoexternal          NO_MATCH
uncheckedcallreturnvalue  NO_MATCH
```

**외부 호출도 산술 연산도 없는 함수에서 왜 두 규칙이 매칭될까?** 연구 구현의 두 정규식은 바깥 대괄호를 문자 클래스로 해석한다. 재진입 규칙은 공백 한 칸에도 반응한다. 정수 오버플로우 규칙에서는 여는 중괄호(`{`) 한 글자만으로도 조건이 성립한다. 여기서 `MATCH`는 그 규칙의 **수집 조건을 통과했다**는 뜻이다. 이 예제에서는 함수 본문을 읽으면 두 후보를 모두 기각할 수 있다. [예제 소스](examples/Identity.sol) · [네 가지 규칙의 구현](contractCodeGetter/matching.py)

## 연구 방법

연구 당시에는 Scrapy로 Etherscan의 토큰·공개 컨트랙트 소스를 수집했다. 각 유형에서 선별한 표본을 사람이 읽어 비교 기준을 마련한 뒤, 같은 표본에 Securify2, Mythril, VaaS를 적용했다. 컴파일러 지원 범위에 따라 일부 정적 분석에는 Slither를 사용했다.

```mermaid
flowchart TD
    A["공개 Solidity 소스"] --> B["유형별 정규식 매칭"]
    B --> C["후속 검토 표본 선정"]
    C --> D["사람이 코드 문맥 검토"]
    C --> E["분석 도구로 검사"]
    D --> F["판정과 실행 가능 여부 대조"]
    E --> F
```

## 논문에서 얼마나 매칭됐나

아래 수치는 2024년 논문 표 3의 **수집 단계** 결과다. 각 행의 매칭률은 해당 규칙의 후보 수를 매칭 시도 수로 나눈 값이다.

| 검토 항목 | 매칭 시도 | 선별된 후보 | 매칭률 |
| --- | ---: | ---: | ---: |
| 재진입 | 1,211 | 24 | 1.98% |
| `public` 함수의 `external` 전환 가능성 | 1,317 | 615 | 46.70% |
| 저수준 호출 반환값 미확인 | 1,120 | 173 | 15.45% |
| 정수 오버플로우 | 1,270 | 43 | 3.39% |

정수 오버플로우는 수집 단계에서 43건이 매칭됐다. 후속 분석 표본에서 도구가 해당 취약점을 탐지한 건수는 0건이었다. 논문은 수동 검토에서 라이브러리 함수와 예외 처리 코드도 산술 패턴에 포함됐다고 보고한다. [표 3 집계 CSV](research/table-3.csv) · [표 4 도구별 결과와 해석](research/README.md)

## 이 저장소에서 실행할 수 있는 범위

| 구성 | 확인할 수 있는 내용 |
| --- | --- |
| [로컬 매칭](contractCodeGetter/matching.py) | 연구용 ZIP에서 분리한 정규식 네 개와 매칭 후 키워드 조건. 로컬 `.sol` 파일 하나에 네 규칙을 각각 적용한다. |
| [Scrapy 예제](contractCodeGetter/spiders/codeGetter.py) | 예제 HTML에서 원래 XPath로 소스를 추출하고, 기본 규칙인 `integeroverflow`를 통과하면 `SourceCodeGetterItem`을 생성한다. |
| [HuangGai 저장 파이프라인](research/original_scrapy/pipelines.py) | 연구에 사용한 HuangGai의 수집기가 이름·주소 대응표를 JSON에, 선별한 소스를 `.sol` 파일에 기록한 방식을 읽을 수 있다. |
| [연구 노트](research/README.md) | 원래 수집기의 구성, 네 규칙의 해석, 논문에 보고된 도구별 비교 결과를 정리했다. |

공개용 예제의 입력은 로컬 파일이다. 실데이터 수집과 외부 분석 도구 비교는 논문의 실험 범위이며, 저장소에는 집계 결과를 수록했다.

### Scrapy로 결과 내보내기

가상환경에서 아래 명령을 실행하면 예제 한 건으로 `sample-result.json`을 갱신한다. 출력 레코드의 `filename`은 `Identity`, `sourceCode`는 예제의 Solidity 원문이다.

```bash
python -m pip install -r requirements.txt
python -m scrapy crawl codeGetter -O sample-result.json
```

### 테스트

```bash
python -m unittest discover -s tests -v
```

기본 테스트는 예제와 빈 입력의 결과, 매칭 뒤에 적용하는 키워드 조건을 확인한다. Scrapy가 설치된 환경에서는 JSON 내보내기도 검사한다. GitHub Actions에서도 같은 테스트를 실행하도록 구성했다.

## 코드 출처와 라이선스

크롤러와 정규식 구현에는 xf97의 HuangGai를 참고했다. 배포본의 `contractCodeGetter/items.py`와 `research/original_scrapy/pipelines.py`는 HuangGai의 ContractSpider에서 가져온 파일이며 원본과 내용이 같다. 논문은 정규식 매칭 방법의 선행연구로 SolidityCheck를, 비교 실험에 사용한 데이터셋으로 HuangGai를 인용한다. [HuangGai](https://github.com/xf97/HuangGai) · [SolidityCheck 논문](https://arxiv.org/abs/1911.09425)

HuangGai에서 재사용한 코드에는 MIT License가 적용된다. 원저작권 표기는 `Copyright (c) 2021 HuangGai's author`이며, 배포본에 원문을 함께 수록했다. [HuangGai 라이선스 원문](LICENSES/HuangGai-MIT.txt)

## 인용

신미진, 유민정, 강서연, 최서우, 김성민. 「정규식 패턴매칭 기반 스마트 컨트랙트 수집 및 탐지 자동화 프레임워크 제안」. 『한국정보통신학회논문지』, 28권 4호, 454–466쪽, 2024. [DOI](https://doi.org/10.6109/jkiice.2024.28.4.454) · [CITATION.cff](CITATION.cff)
