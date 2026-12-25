import sys
import os
import argparse
import json

from call_function import available_functions, call_function
from dotenv import load_dotenv
from prompts import system_prompt
from openai import OpenAI

def main():
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None:
        raise RuntimeError("There is no valid API key")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]
    if args.verbose:
        print(f'User prompt: {args.user_prompt}')

    for _ in range(20):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
        )
        if response.usage is None:
            raise RuntimeError("Failed API request")

        if args.verbose:
            print(f'Prompt tokens: {response.usage.prompt_tokens}')
            print(f'Response tokens: {response.usage.completion_tokens}')

        message = response.choices[0].message
        messages.append(message)

        if message.tool_calls:
            for tool_call in message.tool_calls:
                result_message = call_function(tool_call, args.verbose)
                messages.append(result_message)
                if not result_message["content"]:
                    raise Exception(f"Nothing was returned by {tool_call.function.name}")
                if args.verbose:
                    print(f"-> {result_message['content']}")
        else:
            print("Response:")
            print(message.content)
            break
    else:
        print("Answer not found")
        sys.exit(1)

if __name__ == "__main__":
    main()
