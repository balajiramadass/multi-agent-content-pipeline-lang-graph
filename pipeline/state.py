from typing import TypedDict

class State(TypedDict):
  topic:str
  queries:list[str]
  sources: list[dict]
  notes:str
  draft:str
  verdict:str
  feedback:str
  revisions: int
  status:str
  