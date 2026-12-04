
import requests
import json
import time
import statistics

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"
REPETITIONS = 3

SYSTEM_PROMPT = (
    "You are TAAT, a friendly AI companion robot. "
    "Respond in simple, natural English. "
    "Keep your answers short and helpful."
)

QUESTION = "Explain artificial intelligence in two short sentences."

SAMPLE_HISTORY = [
    {"role": "user", "content": "Hello, how are you?"},
    {"role": "assistant", "content": "I am doing well. How can I help you?"},
    {"role": "user", "content": "My favourite colour is blue."},
    {"role": "assistant", "content": "I will keep that in mind."},
    {"role": "user", "content": "I am learning programming."},
    {"role": "assistant", "content": "Programming is a useful skill to learn."},
    {"role": "user", "content": "I am building an AI companion robot."},
    {"role": "assistant", "content": "That sounds like an interesting project."},
    {"role": "user", "content": "I want to learn about technology."},
    {"role": "assistant", "content": "I can help you understand technology."}
]


def benchmark(label, history):

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ] + history + [
        {"role": "user", "content": QUESTION}
    ]

    print(f"\n--- {label} ---")

    start = time.perf_counter()
    first_token = None
    final_data = None

    with requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": messages,
            "stream": True,
            "keep_alive": "10m",
            "options": {
                "temperature": 0,
                "seed": 42,
                "num_predict": 80,
                "num_ctx": 2048
            }
        },
        stream=True,
        timeout=120
    ) as response:

        response.raise_for_status()

        for line in response.iter_lines(chunk_size=1):

            if not line:
                continue

            data = json.loads(line)

            if "error" in data:
                raise RuntimeError(data["error"])

            content = data.get("message", {}).get("content", "")

            if content:

                if first_token is None:
                    first_token = time.perf_counter() - start

                print(content, end="", flush=True)

            if data.get("done"):
                final_data = data
                break

    total_time = time.perf_counter() - start

    if final_data is None or first_token is None:
        raise RuntimeError("Incomplete benchmark response.")

    load_time = final_data.get("load_duration", 0) / 1e9
    prompt_time = final_data.get("prompt_eval_duration", 0) / 1e9
    generation_time = final_data.get("eval_duration", 0) / 1e9

    prompt_tokens = final_data.get("prompt_eval_count", 0)
    generated_tokens = final_data.get("eval_count", 0)

    tokens_per_second = (
        generated_tokens / generation_time
        if generation_time > 0 else 0
    )

    print("\n")
    print(f"First token: {first_token:.2f} seconds")
    print(f"Total time: {total_time:.2f} seconds")
    print(f"Model loading: {load_time:.2f} seconds")
    print(f"Prompt processing: {prompt_time:.2f} seconds")
    print(f"Generation time: {generation_time:.2f} seconds")
    print(f"Prompt tokens: {prompt_tokens}")
    print(f"Generated tokens: {generated_tokens}")
    print(f"Generation speed: {tokens_per_second:.2f} tokens/sec")

    return {
        "first_token": first_token,
        "total_time": total_time,
        "prompt_time": prompt_time,
        "speed": tokens_per_second
    }


def main():

    print("=" * 50)
    print("TAAT CARE - OLLAMA PERFORMANCE BENCHMARK")
    print("=" * 50)
    print("Model:", MODEL_NAME)

    print("\nWarming up the model...")
    benchmark("Warm-up", [])

    results = {
        "No history": [],
        "Five turns": []
    }

    for i in range(REPETITIONS):

        print(f"\n========== ROUND {i + 1} ==========")

        results["No history"].append(
            benchmark("No conversation history", [])
        )

        results["Five turns"].append(
            benchmark("Five conversation turns", SAMPLE_HISTORY)
        )

    print("\n" + "=" * 50)
    print("BENCHMARK SUMMARY")
    print("=" * 50)

    for label, runs in results.items():

        print(f"\n{label}")

        for key in ["first_token", "total_time", "prompt_time", "speed"]:

            average = statistics.mean(run[key] for run in runs)

            unit = "tokens/sec" if key == "speed" else "seconds"

            print(f"Average {key}: {average:.2f} {unit}")

    print("\nBenchmark completed successfully.")


if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:
        print("\nBenchmark stopped.")

    except Exception as error:
        print("\nBenchmark failed:", error)
