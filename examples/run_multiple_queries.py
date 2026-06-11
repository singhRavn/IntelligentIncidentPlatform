#!/usr/bin/env python3
"""Run multiple chat queries against the running gateway, exercising fallback.

Usage:
  python examples/run_multiple_queries.py

This script calls /v1/chat repeatedly with different prompts and alternate
`provider` pins to force use of different models (when available). It will
print provider responses and the router decision. Designed for manual runs.
"""
import os, sys, time, json
import httpx

GATEWAY = os.getenv("GATEWAY_URL", "http://localhost:8107")
QUERIES = [
    ("How do systems prevent one failing service bringing down dependent services?", None),
    ("Explain circuit breaker pattern in 3 lines.", "ollama"),
    ("Give runbook steps for a PostgreSQL replica lag incident.", "gemini"),
    ("What quick mitigation steps for high error rate?", None),
    ("List observability checks for network partition.", None),
]


def call_chat(prompt, provider=None, auto_route="perception"):
    body = {
        "prompt": prompt,
        "auto_route": auto_route,
        "provider": provider,
        "max_tokens": 300,
        "temperature": 0.0,
        "stream": False,
    }
    try:
        r = httpx.post(f"{GATEWAY}/v1/chat", json=body, timeout=60)
    except Exception as e:
        print("HTTP error:", e)
        return None
    if r.status_code != 200:
        print(f"{r.status_code} -> {r.text}")
        return None
    return r.json()


def main():
    print("Gateway:", GATEWAY)
    for i, (q, pin) in enumerate(QUERIES, 1):
        print("\n--- Query {} ---".format(i))
        print("Prompt:", q)
        if pin:
            print("Pinned provider:", pin)
        resp = call_chat(q, provider=pin)
        if not resp:
            print("No response")
            continue
        print("Provider:", resp.get("provider"))
        print("Model:", resp.get("model"))
        rd = resp.get("router_decision")
        if rd:
            print("Router:", rd.get("tier"), "via", rd.get("router_provider"))
        print("Text:\n", resp.get("text"))
        time.sleep(1.0)

if __name__ == '__main__':
    main()
