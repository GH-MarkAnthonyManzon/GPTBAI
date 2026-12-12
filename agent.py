# agent.py
import ollama
from common import CHAT_MODEL, NUM_CTX, retrieve

MAX_STEPS = 5
NO_RESULTS = "No relevant results in the documents."
DONT_KNOW = "I don't know. The documents don't cover that."
SYSTEM = (
    "You are a research assistant for a private index of documents about Eventer, the "
    "High School Event Management System (HSEMS) built by Group 2 of BSIT 3-2, PUP San Pedro "
    "for the Database Administration course. When the user says 'the system', 'the app' or "
    "'the project', they mean Eventer. "
    "For any question about the documents, call search_docs first, using specific keywords "
    "such as 'Eventer'. If results are weak or incomplete, search again with different wording. "
    "Answer ONLY what the user asked, in a few sentences. Do not add limitations, "
    "extra background or related topics unless asked. "
    "Use only facts that appear in the retrieved text; never guess. "
    "Never mention tool names or how you searched. "
    "Cite each fact once, inline, as [filename:chunk], and do not add a separate sources list. "
    "If nothing relevant is found, say you don't know. "
    "For greetings or general chat, answer directly without searching."
)

def search_docs(query: str, k: int = 6) -> str:
    """Search the private document index for passages relevant to a query.

    Args:
        query: A focused search phrase, not a full conversation.
        k: Number of passages to return.

    Returns:
        Matching passages, each labelled with its source file and chunk number.
    """
    hits = retrieve(query, k=max(4, min(int(k), 10)))
    if not hits:
        return NO_RESULTS
    return "\n\n".join(
        f"[{h['source']}:{h['chunk']}] (distance {h['distance']:.2f})\n{h['text']}" for h in hits
    ) + "\n\nCite only passages that actually answer the question, as [file:chunk]."

TOOLS = {"search_docs": search_docs}

GREETINGS = {"hi", "hello", "hey", "thanks", "thank you", "ok", "okay"}

def run_agent(messages: list[dict]) -> str:
    searched = False
    question = messages[-1]["content"]
    for _ in range(MAX_STEPS):
        resp = ollama.chat(
            model=CHAT_MODEL,
            messages=messages,
            tools=list(TOOLS.values()),
            options={"num_ctx": NUM_CTX, "temperature": 0.2},
        )
        msg = resp.message
        if not msg.tool_calls:
            if not searched and question.lower().strip(" ?!.") not in GREETINGS:
                # The model tried to answer without searching: discard it and force a search.
                searched = True
                context = search_docs(question, k=6)
                if context == NO_RESULTS:
                    # Nothing relevant: don't let the model answer from its own knowledge.
                    messages.append({"role": "assistant", "content": DONT_KNOW})
                    return DONT_KNOW
                messages.append({
                    "role": "user",
                    "content": f"Context:\n{context}\n\nAnswer my previous question using ONLY this "
                               "context. If it does not contain the answer, say you don't know."
                })
                continue
            messages.append(msg)
            return msg.content
        messages.append(msg)
        searched = True
        results = []
        for call in msg.tool_calls:
            fn = TOOLS.get(call.function.name)
            args = call.function.arguments
            print(f"  -> {call.function.name}({args})")
            result = fn(**args) if fn else f"Unknown tool {call.function.name}"
            results.append(result)
            messages.append({"role": "tool", "tool_name": call.function.name, "content": result})
        if results and all(r == NO_RESULTS for r in results):
            # Every search came back empty: answer "don't know" instead of letting the model improvise.
            messages.append({"role": "assistant", "content": DONT_KNOW})
            return DONT_KNOW
    return "Stopped: too many search steps without a final answer."

if __name__ == "__main__":
    history = [{"role": "system", "content": SYSTEM}]
    while True:
        q = input("\nYou (blank to quit): ").strip()
        if not q:
            break
        history.append({"role": "user", "content": q})
        print("\nAgent:", run_agent(history))