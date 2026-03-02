import os
import sys
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("No api key found. Verify the key appropriately named in your .env file and appropriately loaded")

    client = genai.Client(api_key=api_key)
    model = "gemini-2.5-flash"

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
   
    # limit loop interations to prevent burning through tokens
    for _ in range(20):
        response = client.models.generate_content(
            model=model,
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt
            )
        )
        
        if response.usage_metadata is None:
            raise RuntimeError("No usage_metadata property attached to the response object. Potentially this is a failed API request")
        
        #text = response.text
        prompt_token_count = response.usage_metadata.prompt_token_count
        candidates_token_count = response.usage_metadata.candidates_token_count

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {prompt_token_count}")
            print(f"Response tokens: {candidates_token_count}")

        if len(response.candidates) > 0:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if not response.function_calls:
            print(f"Final response:\n{response.text}")
            return

        if len(response.function_calls) > 0:
            function_responses = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)

                if len(function_call_result.parts) == 0:
                    raise Exception(f"The parts list should not empty")

                if function_call_result.parts[0].function_response is None:
                    raise Exception(f"The function_response should be a FunctionResponse object, not None")

                if function_call_result.parts[0].function_response.response is None:
                    raise Exception(f"The response inside the FunctionResponse object should not be None")

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response['result']}")

                function_responses.append(types.Part(text=function_call_result.parts[0].function_response.response['result']))
            
            messages.append(types.Content(role="user", parts=function_responses))

    else:
        print(f"Loop iteration limit reached to prevent token burn.")
        sys.exit(1)

if __name__ == "__main__":
    main()
