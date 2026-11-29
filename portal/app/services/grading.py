"""Non-executing answer comparison helpers for fill-in questions.

Execution-based grading belongs in a restricted worker (not this Portal/service module). AST parsing
never evaluates student expressions; it only compares syntax trees for supported expression answers.
"""
import ast


def ast_expression_key(source: str):
    try:
        tree=ast.parse(source.strip(),mode="eval")
    except (SyntaxError,ValueError,TypeError):
        return None
    return ast.dump(tree,annotate_fields=True,include_attributes=False)


def equivalent_expression(student: str, expected: str) -> bool:
    """Compare two expressions by parsed structure; never call eval/compile/exec."""
    a,b=ast_expression_key(student),ast_expression_key(expected)
    return a is not None and b is not None and a==b


def accepted_blank(student: str, accepted: list[str]) -> bool:
    """AST equality for valid expressions; conservative normalized exact fallback otherwise."""
    student_source=(student or "").strip()
    if not student_source:
        return False
    student_ast=ast_expression_key(student_source)
    if student_ast is not None:
        return any(ast_expression_key(str(candidate))==student_ast for candidate in accepted)
    # For non-expression fragments retain legacy exact-text semantics conservatively; do not
    # collapse whitespace inside a possible string literal.
    fragment=student_source.rstrip(";").strip()
    return bool(fragment) and any(fragment==str(candidate).strip().rstrip(";").strip() for candidate in accepted)
