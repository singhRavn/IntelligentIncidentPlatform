#!/usr/bin/env python3
"""Embed multiple texts repeatedly to exercise embedders and fallbacks.

Usage:
  python examples/run_embed_loop.py

This will call POST /v1/embed for several texts and print the provider used
and embedding dim. It shows when fallback or local embedder is used.
"""
import os, time, httpx

GATEWAY = os.getenv("GATEWAY_URL", "http://localhost:8107")
SAMPLES = [
    "How do systems prevent cascading failures?",
    "Postgres replica lag runbook: steps and checks.",
    "Mitigation steps for sudden traffic spike.",
    "Short query to test local fallback.",
]


def embed_text(text, provider=None):
    body = {"text": text, "task_type": "retrieval_query", "provider": provider}
    try:
        r = httpx.post(f"{GATEWAY}/v1/embed", json=body, timeout=30)
    except Exception as e:
        print("HTTP error:", e)
        return None
    if r.status_code != 200:
        print(f"{r.status_code} -> {r.text}")
        return None
    return r.json()


def main():
    print("Gateway:", GATEWAY)
    for i, s in enumerate(SAMPLES, 1):
        print(f"\nEmbedding {i}: {s[:60]}")
        res = embed_text(s)
        if not res:
            print("failed")
            continue
        print("provider:", res.get("provider"), "model:", res.get("model"), "dim:", res.get("dim"))
        print("attempted:", res.get("attempted"))
        time.sleep(0.5)

if __name__ == '__main__':
    main()
