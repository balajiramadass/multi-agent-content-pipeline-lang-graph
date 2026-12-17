import streamlit as st

ICONS = {
    "extraction": "📥", "chunking": "✂️", "embedding": "🧮",
    "vector_store": "🗄️", "retrieval": "🔍", "prompt": "📝",
    "llm_call": "🤖", "answer": "✅", "error": "❌",
    "agent": "🔁", "tool_call": "🛠️", "tool_result": "📦",
     "researcher": "🔬", "writer": "✍️", "editor": "🧐", "finalize": "🏁",
}

def render_log_panel(logger):
  st.subheader("What happened")
  events= logger.get_events()
  if not events:
    st.write("No Events yet.")
    return
  for e in events:
    icon= ICONS.get(e["stage"],"•")
    st.markdown(f"'{e['timestamp']}' {icon} **{e['stage']}**")
    st.caption(e['detail'])