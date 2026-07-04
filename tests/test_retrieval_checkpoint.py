"""Checkpoint: verify retrieval returns relevant chunks."""
from rag.retrieve import retrieve

results = retrieve("child has fever and is not drinking", k=4)
print(f"Query: child has fever and is not drinking")
print(f"Results ({len(results)}):")
for r in results:
    print(f"  [{r['id']}] ({r['section']}) score={r['score']:.3f}")
    print(f"    {r['text'][:120]}...")
