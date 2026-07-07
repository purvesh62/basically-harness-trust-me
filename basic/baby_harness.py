import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from browser import Session
from tools import make_tools, SCHEMAS

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

MODEL = "openai/gpt-3.5-turbo-16k"  # same deliberately small, old model as naive.py
TASK = ("Go to https://www.saucedemo.com and buy the 'Sauce Labs Fleece Jacket': add it to the "
        "cart and complete checkout. Then tell me the order confirmation message.")
CREDS = {"user": "standard_user", "pw": "secret_sauce"}  # the harness knows; the model is never told
CHECKOUT = {"first": "Ada", "last": "Lovelace", "zip": "B3J 2K9"}  # same idea: harness data, not prompt data

MAX_ITERATIONS = 6  # guardrail
MAX_ATTEMPTS = 2  # retry budget
SLEEP = 0  # seconds between tool calls

client = OpenAI(base_url="https://openrouter.ai/api/v1",
                api_key=os.getenv("OPENROUTER_API_KEY"))


# --- context engineering: keep the window from rotting ------------------------------
def trim(messages, keep=12):
    if len(messages) <= keep + 1:
        return messages
    tail = messages[-keep:]
    # a tool result must stay with its tool_calls message - drop orphans at the cut
    while tail and (tail[0].get("role") if isinstance(tail[0], dict) else tail[0].role) == "tool":
        tail = tail[1:]
    return messages[:1] + tail


# --- deterministic recovery: the harness clears the walls, not the model ------------
def login_handler(s: Session):
    if s.page.locator("#login-button").count():
        print("  [harness] login wall detected - handling it in code, not prompts")
        s.fill("#user-name", CREDS["user"])
        s.fill("#password", CREDS["pw"])
        s.click("#login-button")
        return "[harness] Login wall was handled automatically. You are now on the store page."
    return None


def checkout_handler(s: Session):
    if s.page.locator("#first-name").count():
        print("  [harness] checkout form detected - filling it in code, not prompts")
        s.fill("#first-name", CHECKOUT["first"])
        s.fill("#last-name", CHECKOUT["last"])
        s.fill("#postal-code", CHECKOUT["zip"])
        s.click("#continue")
        return ("[harness] Checkout form was filled automatically. You are on the order "
                "overview page - click '#finish' to place the order.")
    return None


MIDDLEWARE = [login_handler, checkout_handler]  # walls the harness clears; the model never sees the data


# --- verify: ground truth from the live page, never the model's words ---------------
def verify(s: Session):
    header = s.query(".complete-header")
    return (header == "Thank you for your order!"), f"confirmation on page = {header!r}"


# --- the agent loop ------------------------------------------------------------------
def run_loop(s: Session):
    tools = make_tools(s)
    messages = [{"role": "user", "content": TASK}]

    for i in range(MAX_ITERATIONS):
        messages = trim(messages)  # context engineering
        r = client.chat.completions.create(model=MODEL, messages=messages, tools=SCHEMAS)
        m = r.choices[0].message
        messages.append(m)

        if not m.tool_calls:
            return m.content or "(no answer)", i

        for c in m.tool_calls:
            args = json.loads(c.function.arguments or "{}")
            print(f"[iter {i}] {c.function.name}({json.dumps(args)[:60]})")
            try:
                out = tools[c.function.name](**args)
            except Exception as e:
                out = f"ERROR: {e}"[:300]
            print(f"         -> {out[:70]}")
            messages.append({"role": "tool", "tool_call_id": c.id, "content": out[:1500]})
            time.sleep(SLEEP)

        for handler in MIDDLEWARE:  # middleware runs after every turn
            note = handler(s)
            if note:
                messages.append({"role": "user", "content": note})

    return "GUARDRAIL: iteration limit hit", MAX_ITERATIONS


# --- the harness: environment → loop → verify → retry --------------------------------
def run_harness():
    print(f"Mode: HARNESS   Model: {MODEL}\n")
    s = Session()
    s.open()
    try:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            answer, iters = run_loop(s)
            print(f"\nModel says ({iters} iters):  {answer.strip()[:300]}")

            ok, evidence = verify(s)
            print(f"Verify:  {'PASS' if ok else 'FAIL'} - {evidence}")
            if ok or attempt == MAX_ATTEMPTS:
                return
            print("\n[harness] verify failed - retrying with fresh context\n")
    finally:
        time.sleep(4)  # let the room see the final browser state
        s.close()


if __name__ == "__main__":
    run_harness()
