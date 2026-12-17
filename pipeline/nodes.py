from typing import Literal
from pydantic import BaseModel, Field

from pipeline.llm import get_llm,text_of
from pipeline.state import State
from pipeline.tools import web_search

class SearchPlan(BaseModel):
  queries: list[str]=Field(description="2 to 3 distinct web search queries")

class Verdict(BaseModel):
    decision: Literal["approve", "revise"]
    feedback: str = Field(
        default="",
        description="Specific, actionable comments for the writer. Required when decision is 'revise'; empty if approved.",
    )

def researcher(state:State) -> dict:
  llm=get_llm()
  plan = llm.with_structured_output(SearchPlan,method="json_schema").invoke(f"topic for a blog post: {state['topic']}\n"
                                                       "Write 2 to 3 web search queries that would find accurate, current information")
  sources,seen =[],set()
  for q in plan.queries[:3]:
    for item in web_search(q):
      if item["url"] not in seen:
        seen.add(item["url"])
        sources.append(item)

  if not sources:
    return {"queries": plan.queries, "sources":[],"notes": "No search results were found. Say so: do not invent facts."}

  context="\n\n".join(f"[{i+1}] {s['title']} ({s['url']}) \n {s['snippet']}" for i,s in enumerate(sources))

  notes =text_of(llm.invoke("you are a research assistant. Using Only the search results below, write concise"
                    "research notes(bullet points) on the topic. Cite sources as [1],[2]."
                    "Do not add facts that are not in the results.\n\n"
                    f"Topic: {state['topic']}\n\n Search results:\n{context}"))
  return{"queries": plan.queries, "sources":sources,"notes":notes}

def writer(state:State) -> dict:
  llm=get_llm(max_tokens=2000)
  feedback=state.get("feedback","")
  revision_part=(f"\n\n The editor reviewed your prvious draft and asked for these chagnes:\n {feedback} \n"
                 f"Previous draft:\n {state.get('draft','')}"
  if feedback else ""
  )

  draft =text_of(llm.invoke(
    "You are a blog writer. write a clear, engaging blog post(400-600 words, with title"
    "and short sections) on the topic , using Only the research notes. Keep the [n] citations"
    "and end with Sources list.\n\n"
    f"Topic:{state['topic']}\n\nResearch notes:\n{state['notes']}{revision_part}"))
  return {"draft":draft}

def editor(state: State) -> dict:
    llm = get_llm()

    verdict = llm.with_structured_output(Verdict,method="json_schema").invoke(
        "You are a strict editor. Review the draft against the research notes. Check: every claim "
        "is supported by the notes, the structure is clear, and there is a title and sources list. "
        "Choose 'approve' only if it is ready to publish; otherwise choose 'revise' and give specific "
        "feedback.\n\n"
        f"Research notes:\n{state['notes']}\n\nDraft:\n{state['draft']}"
        "If you choose 'revise', you MUST fill in the feedback field with specific changes.\n\n"
    )
    feedback = verdict.feedback.strip()
    if verdict.decision == "revise" and not feedback:
        feedback = "The editor asked for a revision but gave no details. Re-check every claim against the research notes and improve the structure."
    revisions= state.get("revisions",0)+(1 if verdict.decision =="revise" else 0)
    return {"verdict": verdict.decision, "feedback": feedback,"revisions":revisions}

def finalize(state:State) -> dict:
   status="approved" if state["verdict"]=="approve" else "needs_human_review"
   return {"status":status}



  





  
  


  
  