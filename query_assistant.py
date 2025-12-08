"""
Helper script to query the AI assistant about form responses
Usage: python query_assistant.py "How many +1s are there?"
"""

import requests
import sys

def query_assistant(query):
    """Query the AI assistant endpoint"""
    try:
        response = requests.post(
            'http://localhost:5000/api/query',
            json={'query': query}
        )
        response.raise_for_status()
        data = response.json()
        return data.get('answer', 'No answer received')
    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to server. Make sure the server is running."
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python query_assistant.py \"Your question\"")
        print("\nExample questions:")
        print("  - How many +1s are there?")
        print("  - How many total registrations?")
        print("  - Who registered?")
        print("  - How many email addresses?")
        sys.exit(1)
    
    query = ' '.join(sys.argv[1:])
    answer = query_assistant(query)
    print(f"\nQuestion: {query}")
    print(f"Answer: {answer}\n")

