# eval_retrieval.py - run from your RAG project folder (next to common.py)
# usage: python eval_retrieval.py [k] [path/to/test-questions.csv]
import csv, sys
from common import retrieve

k = int(sys.argv[1]) if len(sys.argv) > 1 else 6
path = sys.argv[2] if len(sys.argv) > 2 else "test-questions.csv"

hits_n = top1 = 0
rows = list(csv.DictReader(open(path, encoding="utf-8")))
for i, r in enumerate(rows, 1):
    got = [h["source"] for h in retrieve(r["question"], k=k)]
    exp = r["expected_source"]
    ok = exp in got
    hits_n += ok
    top1 += got[:1] == [exp]
    print(f"{i:>2} {'PASS' if ok else 'MISS'} rank={got.index(exp)+1 if ok else '-'}  {r['question'][:70]}")
    if not ok:
        print(f"     expected {exp}\n     got      {sorted(set(got))}")
print(f"\nk={k}: {hits_n}/{len(rows)} in top-k, {top1}/{len(rows)} ranked first")
