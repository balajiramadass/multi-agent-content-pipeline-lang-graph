from langgraph.graph import StateGraph, START, END

from pipeline.state import State
from pipeline.nodes import researcher, writer, editor

graph= StateGraph(State)
graph.add_node("researcher", researcher)
graph.add_node("writer", writer)
graph.add_node("editor", editor)

graph.add_edge(START,"researcher")
graph.add_edge("researcher","writer")
graph.add_edge("writer", "editor")
graph.add_edge("editor", END)

app= graph.compile()

