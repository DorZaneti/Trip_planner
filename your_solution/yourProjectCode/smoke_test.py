"""Check that the API key and both model tiers answer. Run: python smoke_test.py"""
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

load_dotenv(Path(__file__).with_name(".env"))

if not os.getenv("ANTHROPIC_API_KEY"):
    raise SystemExit("ANTHROPIC_API_KEY is empty in yourProjectCode/.env")

for tier in ("MODEL_FAST", "MODEL_STRONG"):
    model = os.environ[tier]
    reply = ChatAnthropic(model=model, max_tokens=20).invoke("Reply with the single word: ok")
    print(f"{tier} ({model}): {reply.content!r}")
