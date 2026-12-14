"""Rewrite a text file of any length.
The API takes up to 10,000 characters a request, so this splits the file on
paragraph breaks into chunks under that limit and rewrites them in order.
Usage: python rewrite_file.py draft.txt [style] > rewritten.txt"""
import sys

from polyscribe import PolyscribeError, me, rewrite

LIMIT = 10_000


def chunks(text, limit=LIMIT):
    current = ""
    for para in text.split("\n\n"):
        while len(para) > limit:  # A single paragraph over the limit: cut it at a sentence end.
            cut = para.rfind(". ", 0, limit) + 1 or limit
            if current:
                yield current
                current = ""
            yield para[:cut]
            para = para[cut:].lstrip()
        if current and len(current) + 2 + len(para) > limit:
            yield current
            current = para
        else:
            current = f"{current}\n\n{para}" if current else para
    if current:
        yield current


if len(sys.argv) < 2:
    sys.exit(__doc__)
style = sys.argv[2] if len(sys.argv) > 2 else "casual"
parts = [c for c in chunks(open(sys.argv[1], encoding="utf-8").read()) if c.strip()]

try:
    account = me()
    per = account.get("chars_per_credit", 500)
    cost = sum(-(-len(p) // per) for p in parts)  # 1 credit per 500 characters, rounded up
    print(f"{len(parts)} chunk(s), about {cost} credits; you have {account['credits_remaining']}.", file=sys.stderr)
    if cost > account["credits_remaining"]:
        sys.exit("Not enough credits for the whole file.")
    out = [rewrite(p, style)["text"] for p in parts]
except PolyscribeError as err:
    sys.exit(f"Polyscribe error: {err}")

print("\n\n".join(out))
