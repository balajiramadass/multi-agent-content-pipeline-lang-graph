import sys
from pathlib import Path
from pipeline.graph import app
from shared.logger import StepLogger

topic= sys.argv[1] if len(sys.argv)>1 else "How retrival augnment genration reduces hallucination"
logger= StepLogger()
inputs = {"topic": topic, "revisions": 0}
final=dict(inputs)

for step in app.stream(inputs, config={"configurable": {"logger":logger}}):
  for node, update in step.items():   
    final.update(update)
# ---------- 1. Timeline ----------
print("\n########## TIMELINE ##########\n")
for e in logger.get_events():
    print(f"{e['timestamp']}  {e['stage']:<11} {e['detail']}")

print("\n\n########## FINAL DRAFT ##########\n")
print(final["draft"])
print(f"\n########## STATUS: {final['status']} | revision requests:{final['revisions']}")#######")
if final["verdict"] =="revise":
  print("Last editor feedback\n", final["feedback"])

Path("docs").mkdir(exist_ok=True)
Path("docs/graph.mmd").write_text(app.get_graph().draw_mermaid(), encoding="utf-8")
try:
    Path("docs/graph.png").write_bytes(app.get_graph().draw_mermaid_png())
    print("\nGraph saved to docs/graph.png")
except Exception as e:
    print(f"\nCould not create PNG ({e}). The Mermaid text is in docs/graph.mmd")