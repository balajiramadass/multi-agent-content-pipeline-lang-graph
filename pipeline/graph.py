from langgraph.graph import StateGraph, START, END

from pipeline.state import State
from pipeline.nodes import researcher, writer, editor, finalize

MAX_REVISIONS=2

def route_after_editor(state:State) ->str:
  """Return the Name of the next node"""
  if state["verdict"]=="approve":
    return "finalize"
  if state["revisions"] > MAX_REVISIONS:
    return "finalize"
  return "writer"


graph= StateGraph(State)
graph.add_node("researcher", researcher)
graph.add_node("writer", writer)
graph.add_node("editor", editor)
graph.add_node("finalize", finalize)

graph.add_edge(START,"researcher")
graph.add_edge("researcher","writer")
graph.add_edge("writer", "editor")
graph.add_conditional_edges("editor", route_after_editor,{"writer":"writer","finalize":"finalize"})
graph.add_edge("finalize", END)

app= graph.compile()

