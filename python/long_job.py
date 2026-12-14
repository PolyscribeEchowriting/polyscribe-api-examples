"""Submit a rewrite without waiting, then poll until it is ready.
Useful for long text, batch jobs, or anywhere a minute-long request is awkward.
Usage: python long_job.py "Your text here" [style]"""
import sys

from polyscribe import PolyscribeError, submit, wait_for

text = sys.argv[1] if len(sys.argv) > 1 else "Artificial intelligence has fundamentally transformed modern business operations."
style = sys.argv[2] if len(sys.argv) > 2 else "casual"

try:
    job = submit(text, style)
    print(f"Submitted {job['id']} (status: {job['status']})", file=sys.stderr)
    result = wait_for(job["id"])
except PolyscribeError as err:
    sys.exit(f"Polyscribe error: {err}")

print(result["text"])
