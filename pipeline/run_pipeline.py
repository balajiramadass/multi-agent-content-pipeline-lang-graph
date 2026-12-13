import sys
from pipeline.graph import app
topic= sys.argv[1] if len(sys.argv)>1 else "How retrival augnment genration reduces hallucination"

final={}

for step in app.stream({"topic": topic}):
  for node, update in step.items():
    print(f"\n=== {node} finished ===")
    for key,value in update.items():
      print(f"{key}: {str(value)[:200]!r}")
    final.update(update)

print("\n\n########## FINAL DRAFT ##########\n")
print(final["draft"])
print(f"\n########## EDITOR: {final['verdict']} ##########")
print(final["feedback"] or "(no feedback)")