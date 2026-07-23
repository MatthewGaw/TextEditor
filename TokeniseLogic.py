import tokenize
import io
import keyword
from Constants import TOKEN_COLORS, KEYWORD_COLOR, DEFAULT_COLOR


def get_line_starts(text):
    lines = text.split("\n")
    starts = [0]

    for line in lines[:-1]:
        starts.append(starts[-1] + len(line) + 1)

    return starts


def tokenize_text(text):
    line_starts = get_line_starts(text)
    tokens_out = []

    try:
        readline = io.StringIO(text).readline
        for tok in tokenize.generate_tokens(readline):
            toktype, tok_string, start, end, _ = tok

            if toktype in (tokenize.ENCODING, tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.ENDMARKER):
                continue

            start_row, start_col = start
            end_row, end_col = end
            start_flat = line_starts[start_row - 1] + start_col
            end_flat = line_starts[end_row - 1] + end_col

            if toktype == tokenize.NAME and keyword.iskeyword(tok_string):
                color = KEYWORD_COLOR
            else:
                color = TOKEN_COLORS.get(toktype, DEFAULT_COLOR)

            tokens_out.append((start_flat, end_flat, color))

    except (tokenize.TokenError, IndentationError, SyntaxError):
        pass

    return tokens_out