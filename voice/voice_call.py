import subprocess
import tempfile
import os
import textwrap

WHISPER_MODEL = "tiny"
OLLAMA_MODEL = "llama3.2:1b"

PIPER_MODEL = "/home/song/Work/TTS/en_US-lessac-medium.onnx"

RECORD_SECONDS = 5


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

MIC_DEVICE = "plughw:1,0"
SPEAKER_DEVICE = "plughw:1,0"

def record_wav(path):
    print("\nPress ENTER to start recording.")
    input()

    print("Recording... Press ENTER to stop.")

    proc = subprocess.Popen([
        "arecord",
        "-D", MIC_DEVICE,
        "-f", "S16_LE",
        "-r", "16000",
        "-c", "2",
        path
    ])

    input()
    proc.terminate()
    proc.wait()

    print("Recording saved.")


def whisper_to_text(path):
    print("Transcribing...")
    out = run([
        "whisper",
        path,
        "--model", WHISPER_MODEL,
        "--language", "English",
        "--fp16", "False",
        "--output_format", "txt",
        "--output_dir", "/tmp"
    ])

    txt_path = "/tmp/" + os.path.basename(path).replace(".wav", ".txt")
    if os.path.exists(txt_path):
        with open(txt_path, "r", encoding="utf-8") as f:
            return f.read().strip()

    return out.strip()


def ask_llama(user_text):
    print("Thinking...")

    prompt = f"""
You are a helpful voice assistant.
Answer naturally and shortly.
Do not ask unnecessary follow-up questions.
User said: {user_text}
Assistant:
"""

    return run([
        "ollama",
        "run",
        OLLAMA_MODEL,
        prompt
    ])


def speak(text):
    print("Speaking:", text)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        wav_out = f.name

    subprocess.run([
        "piper",
        "--model", PIPER_MODEL,
        "--output_file", wav_out
    ], input=text, text=True)

    subprocess.run([
        "aplay",
        "-D", SPEAKER_DEVICE,
        wav_out
    ])

    os.remove(wav_out)


def main():
    print("Voice call started.")
    print("Press Ctrl+C to stop.")

    while True:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            input_wav = f.name

        record_wav(input_wav)
        user_text = whisper_to_text(input_wav)
        os.remove(input_wav)

        if not user_text:
            print("No speech detected.")
            continue

        print("You:", user_text)

        if user_text.lower() in ["exit", "quit", "stop"]:
            speak("Goodbye.")
            break

        answer = ask_llama(user_text)
        print("Llama:", answer)

        speak(answer)


if __name__ == "__main__":
    main()
