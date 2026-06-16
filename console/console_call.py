import subprocess

OLLAMA_MODEL = "llama3.2:1b"


def run(cmd, input_text=None):
    result = subprocess.run(
        cmd,
        input=input_text,
        text=True,
        capture_output=True
    )

    if result.returncode != 0:
        print("ERROR:", result.stderr)

    return result.stdout.strip()


def ask_llama(user_text):
    prompt = f"""
You are a helpful assistant.
Answer naturally and shortly.

User: {user_text}
Assistant:
"""

    return run([
        "ollama",
        "run",
        OLLAMA_MODEL,
        prompt
    ])


def main():
    print("Chat started.")
    print("Type 'exit', 'quit', or 'stop' to quit.\n")

    while True:
        user_text = input("You: ").strip()

        if not user_text:
            continue

        if user_text.lower() in ["exit", "quit", "stop"]:
            print("Assistant: Goodbye.")
            break

        answer = ask_llama(user_text)
        print(f"Assistant: {answer}\n")


if __name__ == "__main__":
    main()
