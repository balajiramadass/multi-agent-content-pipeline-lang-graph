from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

load_dotenv()

def get_llm(max_tokens:int =1500) -> ChatAnthropic:
  return ChatAnthropic(model="claude-sonnet-5-5", max_tokens=max_tokens
                       )

def text_of(message) -> str:
    """Return just the text from a model reply, whether it is a string or a list of blocks."""
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(
        b.get("text", "") for b in content
        if isinstance(b, dict) and b.get("type") == "text"
    )