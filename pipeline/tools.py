from ddgs import DDGS

def web_search(query:str, max_results:int=4) -> list[dict]:
  """Return a list of {title,url, snippet} dictionaries"""
  try:
    results = DDGS().text(query,max_results=max_results)
  except Exception as e:
    print(f"Search failed for {query!r}: {e}")
    return []
  return [{"title":r["title"], "url":r["href"],"snippet":r["body"]} for r in results if r.get("href", "").startswith("http")]

