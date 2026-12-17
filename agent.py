# agent.py
import ollama
from common import CHAT_MODEL, NUM_CTX, retrieve

MAX_STEPS = 5
SYSTEM = (
    "You are a research assistant with access to a private document index via the "
    "search_docs tool. For any question about the documents, call search_docs first. "
    "If results are weak or incomplete, search again with different wording. "
    "Answer only from retrieved text and cite sources as [file:chunk]. "
    "If nothing relevant is found, say you don't know. "
    "The index covers only the Group 2 school event system. If a question is not about those documents, reply that you can only answer questions about those documents, and stop. Never use outside knowledge. and if it is greetings[hello,hi, or other greetings] reply without searching"
)

def search_docs(query: str, k: int = 4) -> str:
    """Search the private document index for passages relevant to a query.

    Args:
        query: A focused search phrase, not a full conversation.
        k: Number of passages to return.

    Returns:
        Matching passages, each labelled with its source file and chunk number.
    """
    hits = retrieve(query, k=int(k))
    if not hits:
        return "No results."
    return "\n\n".join(
        f"[{h['source']}:{h['chunk']}] (distance {h['distance']:.2f})\n{h['text']}" for h in hits
    )

TOOLS = {"search_docs": search_docs}

def run_agent(messages: list[dict]) -> str:
    for _ in range(MAX_STEPS):
        resp = ollama.chat(
            model=CHAT_MODEL,
            messages=messages,
            tools=list(TOOLS.values()),
            options={"num_ctx": NUM_CTX, "temperature": 0.2},
        )
        msg = resp.message
        messages.append(msg)
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            fn = TOOLS.get(call.function.name)
            args = call.function.arguments
            print(f"  -> {call.function.name}({args})")
            result = fn(**args) if fn else f"Unknown tool {call.function.name}"
            messages.append(
                {"role": "tool", "tool_name": call.function.name, "content": result}
            )
    return "Stopped: too many search steps without a final answer."

if __name__ == "__main__":
    history = [{"role": "system", "content": SYSTEM}]
    while True:
        q = input("\nYou (blank to quit): ").strip()
        if not q:
            break
        history.append({"role": "user", "content": q})
        print("\nAgent:", run_agent(history))
