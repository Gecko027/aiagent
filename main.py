import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import argparse
from prompts import system_prompt
from call_function import available_functions, call_function
import sys

def main():
    print("Hello from aiagent!")
    
    # Load the API key from the .env file
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    # generate response from Gemini 2.5 Flash model
    if api_key == None:
        raise RuntimeError("GEMINI_API_KEY not found in environment variables. Please set it in the .env file.")

    # Get user input for the prompt
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User Prompt")
    # Adds a verbose flag to the command line arguments
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    # Parses the command line arguments
    args = parser.parse_args()
    
    # creates message history
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):  # Limit the number of iterations to prevent infinite loops

        response = client.models.generate_content(model="gemini-2.5-flash", contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt, temperature=0))
        
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        # Prints metadata if verbose flag is set
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            if response.usage_metadata is not None:
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
            else:
                raise RuntimeError("Usage metadata is missing from the response. Cannot retrieve token counts.")
        
        # Process function calls if there are any
        function_call_results = []
        if response.function_calls:
            for function_calls in response.function_calls:
                if function_calls:
                    function_call_result = call_function(function_calls, verbose=args.verbose)
                    if not function_call_result.parts:
                        raise Exception("Function call result is missing parts.")
                    if not function_call_result.parts[0].function_response:
                        raise Exception("Function response is missing from the function call result.")
                    if not function_call_result.parts[0].function_response.response:
                        raise Exception("Response is missing from the function response.")
                    function_call_results.append(function_call_result.parts[0])
                    if args.verbose:
                        print(f"-> {function_call_result.parts[0].function_response.response}")
        if function_call_results:
            messages.append(types.Content(role="user", parts=function_call_results))

        else: 
            print(f"Response: {response.text}")
            return  # Exit the function if there are no function calls to process

    # Handle the case where the loop ends without a response
    print("Error: Max iterations reached with no response.")
    sys.exit(1)

if __name__ == "__main__":
    main()