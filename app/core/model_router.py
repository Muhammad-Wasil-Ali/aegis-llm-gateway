# Model Routing - heuristic based (koi extra LLM call nahi, near-zero latency overhead)

SIMPLE_MODEL = "openai/gpt-oss-20b"      # chhota, fast, cheap Groq model
COMPLEX_MODEL = "openai/gpt-oss-120b"   # bada, capable Groq model

# Signal 1: yeh words hon to query ko "sochne" ki zaroorat hai
COMPLEX_KEYWORDS = [
    "explain", "analyze", "compare", "write a", "summarize", "design",
    "prove", "derive", "debug", "optimize", "architecture", "why does",
    "how does", "step by step", "in detail"
]

# Signal 2: yeh words greeting/trivial queries mein hote hain
SIMPLE_KEYWORDS = ["hi", "hello", "hey", "thanks", "thank you", "bye", "ok", "okay"]

WORD_COUNT_THRESHOLD = 20  # itne se zyada words ho to "complex" maano


def classify_query(query_text: str) -> str:
    text_lower = query_text.lower().strip()
    word_count = len(text_lower.split())

    # Rule 1: bohot chhota, greeting jaisa -> simple, turant decide
    if word_count <= 4 and any(kw in text_lower for kw in SIMPLE_KEYWORDS):
        return "simple"

    # Rule 2: complexity-indicating keyword mila -> complex
    if any(kw in text_lower for kw in COMPLEX_KEYWORDS):
        return "complex"

    # Rule 3: lambi query -> proxy signal, complex maano
    if word_count > WORD_COUNT_THRESHOLD:
        return "complex"

    # Default: chhoti, koi complex keyword nahi -> simple
    return "simple"


def route_model(query_text: str) -> str:
    category = classify_query(query_text)
    
    print(f"Category : {category}")
    return SIMPLE_MODEL if category == "simple" else COMPLEX_MODEL


if __name__ == "__main__":
    tests = [
        "hi",
        "What is the capital of Pakistan?",
        "Explain in detail how transformers work in deep learning",
        "thanks!",
    ]
    for t in tests:
        print(f"{t!r:60} -> {classify_query(t):8} -> {route_model(t)}")