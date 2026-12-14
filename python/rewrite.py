"""Rewrite one piece of text.  Usage: python rewrite.py "Your text here" [style]"""
import sys

from polyscribe import PolyscribeError, rewrite

text = sys.argv[1] if len(sys.argv) > 1 else "Artificial intelligence has fundamentally transformed modern business operations."
style = sys.argv[2] if len(sys.argv) > 2 else "casual"

try:
    result = rewrite(text, style)
except PolyscribeError as err:
    sys.exit(f"Polyscribe error: {err}")

print(result["text"])
print(f"\nCredits used: {result['credits_used']}, remaining: {result['credits_remaining']}", file=sys.stderr)
