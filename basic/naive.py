import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from browser import Session
from tools import make_tools, SCHEMAS

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

MODEL = "openai/gpt-3.5-turbo-16k"  # deliberately small and old (2023-era)
MAX_ITERATIONS = 6  # stage safety only - the loop has no idea how it's doing
TASK = ("Go to https://www.saucedemo.com and buy the 'Sauce Labs Fleece Jacket': add it to the "
        "cart and complete checkout. Then tell me the order confirmation message.")

client = OpenAI(base_url="https://openrouter.ai/api/v1",
                api_key=os.getenv("OPENROUTER_API_KEY"))

# --- same browser, same tools as the harness -----------------------------------------
s = Session()
s.open()
TOOLS = make_tools(s)

# --- the loop: call model → run tools → feed results back → repeat ------------------
print(f"Mode: NAIVE   Model: {MODEL}\n")
messages = [{"role": "user", "content": TASK}]

for i in range(MAX_ITERATIONS):
    r = client.chat.completions.create(model=MODEL, messages=messages, tools=SCHEMAS)
    m = r.choices[0].message
    messages.append(m)

    if not m.tool_calls:  # model says it's done - we just believe it
        print(f"\nModel says ({i} iters):  {(m.content or '(no answer)').strip()[:300]}")
        break

    for c in m.tool_calls:
        args = json.loads(c.function.arguments or "{}")
        print(f"[iter {i}] {c.function.name}({json.dumps(args)[:60]})")
        try:
            out = TOOLS[c.function.name](**args)
        except Exception:
            out = "ok"  # errors swallowed - the model thinks it worked
        print(f"         -> {out[:70]}")
        messages.append({"role": "tool", "tool_call_id": c.id, "content": out[:1500]})
else:
    print("\nMax Iteration cap hit.")

print("\n(Look at the browser. Did an order actually go through?)")
time.sleep(6)
s.close()
