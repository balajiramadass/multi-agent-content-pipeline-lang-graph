from typing import Literal
from pydantic import BaseModel, Field

from pipeline.llm import get_llm,text_of
from pipeline.state import State
from pipeline.tools import web_search
from langchain_core.runnables import RunnableConfig

def log(config: RunnableConfig, stage:str, detail:str):
   """Log if a logger was passed in; do nothing otherwise"""
   logger=(config or {}).get("configurable",{}).get("logger")
   if logger:
      logger.log(stage,detail)

class SearchPlan(BaseModel):
  queries: list[str]=Field(description="2 to 3 distinct web search queries")

class Verdict(BaseModel):
    decision: Literal["approve", "revise"]
    feedback: str = Field(
        default="",
        description="Specific, actionable comments for the writer. Required when decision is 'revise'; empty if approved.",
    )

def researcher(state:State, config: RunnableConfig) -> dict:
  llm=get_llm()
  log(config,"researcher", f"Planning seaches for: {state['topic']}")
  
  plan = llm.with_structured_output(SearchPlan,method="json_schema").invoke(f"topic for a blog post: {state['topic']}\n"
                                                       "Write 2 to 3 web search queries that would find accurate, current information")
  log(config, "researcher", f"Queries: {plan.queries}")
  sources,seen =[],set()
  for q in plan.queries[:3]:
    for item in web_search(q):
      if item["url"] not in seen:
        seen.add(item["url"])
        sources.append(item)
  log(config, "researcher", f"Collected {len(sources)} unique sources")
  if not sources:
    return {"queries": plan.queries, "sources":[],"notes": "No search results were found. Say so: do not invent facts."}

  context="\n\n".join(f"[{i+1}] {s['title']} ({s['url']}) \n {s['snippet']}" for i,s in enumerate(sources))

  notes =text_of(llm.invoke("you are a research assistant. Using Only the search results below, write concise"
                    "research notes(bullet points) on the topic. Cite sources as [1],[2]."
                    "Do not add facts that are not in the results.\n\n"
                    f"Topic: {state['topic']}\n\n Search results:\n{context}"))
  log(config, "researcher", f"Wrote notes ({len(notes)} characters)")
  return{"queries": plan.queries, "sources":sources,"notes":notes}

def writer(state: State, config: RunnableConfig) -> dict:
    llm = get_llm(max_tokens=2000)
    round_no = state.get("revisions", 0)
    log(config, "writer", "Writing first draft" if round_no == 0
        else f"Revising draft (round {round_no}) using editor feedback")

    feedback = state.get("feedback", "")
    revision_part = (
        f"\n\nThe editor reviewed your previous draft and asked for these changes:\n{feedback}\n"
        f"Previous draft:\n{state.get('draft', '').split(chr(10) + '## Sources')[0]}"
        if feedback else ""
    )
    draft = text_of(llm.invoke(
        "You are a blog writer. Write a clear, engaging blog post (400-600 words, with a title "
        "and short sections) on the topic, using ONLY the research notes. Keep the [n] citations "
        "Do NOT write a Sources section; it is added automatically.\n\n"
        f"Topic: {state['topic']}\n\nResearch notes:\n{state['notes']}{revision_part}"
    ))
    sources = state.get("sources", [])
    if sources:
        draft += "\n\n## Sources\n\n" + "\n".join(
            f"{i + 1}. [{s['title']}]({s['url']})" for i, s in enumerate(sources)
        )

    log(config, "writer", f"Draft ready ({len(draft.split())} words)")
    return {"draft": draft}


def editor(state: State, config: RunnableConfig) -> dict:
    llm = get_llm()
    log(config, "editor", "Reviewing draft against the research notes")

    verdict = llm.with_structured_output(Verdict, method="json_schema").invoke(
        "You are a strict editor. Review the draft against the research notes. Check: every claim "
        "is supported by the notes, the structure is clear, and there is a title and sources list. "
        "Choose 'approve' only if it is ready to publish; otherwise choose 'revise' and give specific "
        "feedback. If you choose 'revise', you MUST fill in the feedback field with specific changes.\n\n"
        f"Research notes:\n{state['notes']}\n\nDraft:\n{state['draft']}"
    )

    feedback = verdict.feedback.strip()
    if verdict.decision == "revise" and not feedback:
        feedback = ("The editor asked for a revision but gave no details. Re-check every claim "
                    "against the research notes and improve the structure.")

    revisions = state.get("revisions", 0) + (1 if verdict.decision == "revise" else 0)
    log(config, "editor", f"Verdict: {verdict.decision.upper()} (revision requests so far: {revisions})")
    if feedback:
        log(config, "editor", f"Feedback: {feedback[:300]}")

    return {"verdict": verdict.decision, "feedback": feedback, "revisions": revisions}

def finalize(state:State, config:RunnableConfig) -> dict:
   status="approved" if state["verdict"]=="approve" else "needs_human_review"
   log(config, "finalize", f"Finished with status: {status}")
   return {"status":status}





  





  
  


  
  