"""Non-executing, formatting-tolerant comparisons for online practice answers.

Output answers ignore whitespace and punctuation but retain ordered word/number tokens. Code blanks
prefer AST structure equality so whitespace/quote formatting may vary without accepting different
Python operators or expressions. No student input is ever evaluated or executed.
"""
import ast
import re
import unicodedata

_TOKEN=re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[\w]+",re.UNICODE)


def normalized_tokens(text: str) -> tuple[str,...]:
    value=unicodedata.normalize("NFKC",str(text or ""))
    value=value.replace("\r\n","\n").replace("\r","\n")
    return tuple(_TOKEN.findall(value))


def practice_answer_matches(student: str, accepted: list[str]) -> bool:
    """Ignore output whitespace/punctuation, but not reordered content, numbers, or typos."""
    got=normalized_tokens(student)
    return bool(got) and any(got==normalized_tokens(choice) for choice in accepted)


def normalized_code_tokens(text: str) -> tuple[str,...]:
    """Ignore code layout whitespace while retaining operators and delimiters."""
    value=unicodedata.normalize("NFKC",str(text or "")).replace("\r\n","\n").replace("\r","\n")
    return tuple(re.findall(r"\w+|[^\w\s]",value,re.UNICODE))


def ast_expression_key(source: str):
    try:
        tree=ast.parse(source.strip(),mode="eval")
    except (SyntaxError,ValueError,TypeError):
        return None
    return ast.dump(tree,annotate_fields=True,include_attributes=False)


def equivalent_expression(student: str, expected: str) -> bool:
    """Structural helper for curated graders only; never call eval/compile/exec."""
    a,b=ast_expression_key(student),ast_expression_key(expected)
    return a is not None and b is not None and a==b


def accepted_blank(student: str, accepted: list[str]) -> bool:
    """Curated blank helper: AST equality first, then formatting-tolerant token comparison."""
    student_source=(student or "").strip()
    if not student_source:
        return False
    student_ast=ast_expression_key(student_source)
    if student_ast is not None:
        candidate_asts=[ast_expression_key(str(candidate)) for candidate in accepted]
        if student_ast in candidate_asts:
            return True
        # Both sides parse as Python: do not let punctuation-insensitive text matching erase operators.
        if any(candidate_ast is not None for candidate_ast in candidate_asts):
            return False
    got=normalized_code_tokens(student_source)
    return bool(got) and any(got==normalized_code_tokens(candidate) for candidate in accepted)
