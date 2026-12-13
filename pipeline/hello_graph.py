from typing import TypedDict
from langgraph.graph import StateGraph,START, END

class State(TypedDict):
  topic:str
  notes:str
  draft:str

def researcher(state: State) ->dict:
  return {"notes": f"(pretend research about {state['topic']})"}

def writer(state:State) -> dict:
  return {"draft": f"Blog post draft based on: {state['notes']}"}

graph =StateGraph(State)
graph.add_node("researcher", researcher)
graph.add_node("writer", writer)

graph.add_edge(START,"researcher")
graph.add_edge("researcher", "writer")
graph.add_edge("writer", END)

app= graph.compile()

if __name__=="__main__":
  print(app.invoke({"topic":"RAG"}))

  for step in app.stream({"topic":"RAG"}):
    print(step)
    


