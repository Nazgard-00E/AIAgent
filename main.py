import os
import argparse
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_functions import available_functions, call_function



def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    client = genai.Client(api_key=api_key)
    
    for answers in range(20):
        function_results = []
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], system_instruction=system_prompt,
                    temperature = 0),
            )
        except Exception as e:
            print(f"Quota exceeded, cannot continue right now.")
            print(e)
            sys.exit(0)

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if response.usage_metadata == None:
            raise RuntimeError("Failed API request")

        if args.verbose:
            p_tokens = response.usage_metadata.prompt_token_count
            r_tokens = response.usage_metadata.candidates_token_count
            print("User prompt:")
            print(args.user_prompt) 
            print(f"Prompt tokens: {p_tokens}")
            print(f"Response tokens: {r_tokens}")
        
        #print(f"User propt: {contents}")
        
        if response.function_calls:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)
                

                    # 1. parts must exist
                if not function_call_result.parts:
                    raise RuntimeError("Function call returned no parts")

                part0 = function_call_result.parts[0]

                # 2. function_response must exist
                if part0.function_response is None:
                    raise RuntimeError("Missing function_response in tool output")

                # 3. response field must exist
                if part0.function_response.response is None:
                    raise RuntimeError("Missing response in function_response")

                # 4. store it
                function_results.append(part0)

                # 5. verbose print
                if args.verbose:
                    print(f"-> {part0.function_response.response}")
            
            messages.append(types.Content(role="user", parts=function_results))

        else:
            print("Response:")
            print(response.text)
            return
        
    print("Agent did not finish within the maximum number of iterations.")
    sys.exit(1)

if __name__ == "__main__":
    main()
