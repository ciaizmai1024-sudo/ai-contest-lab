"""Strict text matching for the online special-practice bank.

Notebook AST grading lives in `notebook_grading.py` and is deliberately separate. The online
practice contract requires punctuation and whitespace to match an accepted answer exactly.
"""


def exact_answer_match(student: str, accepted: list[str]) -> bool:
    """Compare exact answer text; canonicalize only CRLF transport into LF."""
    got=(student or "").replace("\r\n","\n").replace("\r","\n")
    if not got:return False
    choices={str(value if value is not None else "").replace("\r\n","\n").replace("\r","\n")
             for value in accepted}
    return got in choices
