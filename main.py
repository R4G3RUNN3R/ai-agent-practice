import argparse
import json
import os
from urllib.request import Request, urlopen

from dotenv import load_dotenv
from openai import OpenAI
from prompts import system_prompt
from call_function import available_functions, call_function

BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free"
MAX_ITERATIONS = 10

def verify_free_quota(api_key):
    try:
        request = Request(f"{BASE_URL}/key", headers={"Authorization": "Bearer " + api_key})
        with urlopen(request, timeout=12) as response:
            data = json.load(response)["data"]
        if (data.get("limit") != 0 or not data.get("is_free_tier") or data.get("usage") != 0
                or data.get("free_model_daily_requests", {}).get("remaining", 0) <= 0):
            raise RuntimeError("Free-only credit or quota boundary reached")
    except RuntimeError:
        raise
    except Exception:
        raise RuntimeError("Cannot verify free-only allowance") from None

def main() -> None:
    parser = argparse.ArgumentParser(description="Isolated free-tier calculator agent")
    parser.add_argument("user_prompt", help="Prompt to send to the model")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    load_dotenv()
    api_key = os.environ.pop("OPENROUTER_API_KEY", None)
    if not api_key:
        raise RuntimeError("Dedicated free-only credential missing; use a private caller environment")
    client = OpenAI(base_url=BASE_URL, api_key=api_key, timeout=40, max_retries=0)
    messages = [{"role": "system", "content": system_prompt}, {"role": "user", "content": args.user_prompt}]
    seen = set()
    for _ in range(MAX_ITERATIONS):
        verify_free_quota(api_key)
        response = client.chat.completions.create(
            model=MODEL, messages=messages, tools=available_functions,
            max_tokens=4096, temperature=0,
            extra_body={"provider": {"ignore": ["x-ai"], "max_price": {"prompt": 0, "completion": 0}, "allow_fallbacks": False}, "usage": {"include": True}, "reasoning": {"enabled": False}},
        )
        if not response.choices or response.usage is None:
            raise RuntimeError("Provider returned no response or usage metadata")
        usage = response.usage.model_extra or {}
        if usage.get("cost") != 0 or "grok" in response.model.lower():
            raise RuntimeError("Free-only provider cost gate failed")
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")
            print(f"Model: {response.model}; reported cost: ${usage['cost']:.2f}")
        message = response.choices[0].message
        if not message.tool_calls:
            if not message.content:
                raise RuntimeError("Provider returned neither text nor tool calls")
            print("Final response:")
            print(message.content)
            return
        messages.append(message)
        for ordinal, tool_call in enumerate(message.tool_calls):
            if ordinal >= 4 or tool_call.id in seen:
                result_message = {"role":"tool","tool_call_id":tool_call.id,"content":"Error: Duplicate or excess tool call"}
            else:
                seen.add(tool_call.id)
                result_message = call_function(tool_call, args.verbose)
            if not result_message.get("content"):
                raise RuntimeError("Empty tool response")
            messages.append(result_message)
            if args.verbose:
                print(f"-> {result_message['content']}")
    raise RuntimeError("Agent reached its iteration limit without a final response")

if __name__ == "__main__":
    main()
