"""연구 구현의 정규식과 매칭 후 조건을 Solidity 텍스트에 적용한다."""

import re


# 원본은 findall의 결과를 이어 붙인 뒤 유형마다 다른 조건으로 후보를 저장했다.
# 바깥 대괄호와 publictoexternal의 백스페이스는 원본의 실행 의미를 보존한다.
PATTERNS = {
    "reentrancy": re.compile(
        r"[(.)+(\.)(call)(\.)(value)(\s)*(\()(.)+(\))(\()(\))]"
    ),
    "integeroverflow": re.compile(
        r"[^(\s)*(\w)*(\s)+((\w)|(\()|(\))|(\[)|(\])|(\.))+(\s)*"
        r"(=)(\s)*((\w)|(\()|(\))|(\[)|(\])|(\.))+(\s)*"
        r"((\+)|(\-)|(\*)|(\/)|(\%))(\s)*((\w)|(\()|(\))|(\[)|(\])|(\.))+(\s)*(;)$]"
    ),
    "publictoexternal": re.compile(
        r"[(\s)*(function)(\s)+(\w)*(\()(.)*(\))(\s)+(.)*(\x08)(public)(\x08)(.)*({)$]"
    ),
    "uncheckedcallreturnvalue": re.compile(
        r"[(\s)*((if)|(require))(\s)*(\()(.)*((\w)|(\()|(\))|(\[)|(\])|(\.))+(\.)"
        r"((send)|(delegatecall)|(call)|(callcode))(.)*(\()(.)*(\))(.)*(\))]"
    ),
}


def match_source(source: str) -> dict[str, bool]:
    """규칙별로 원본 수집기가 이 소스를 후보로 저장했을지 반환한다."""
    matches = {}
    for name, pattern in PATTERNS.items():
        text = "".join(pattern.findall(source))
        if name == "publictoexternal":
            matched = all(token in text for token in (" function ", " public ", " public {"))
        elif name == "uncheckedcallreturnvalue":
            tokens = ("send.", "call.", "delegatecall.", "callcode.")
            matched = any(token in text for token in tokens)
        else:
            matched = bool(text)
        matches[name] = matched
    return matches
