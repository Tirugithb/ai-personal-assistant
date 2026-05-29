import requests


def analyze_failure(error_log):

    prompt = f"""
You are an automation debugging assistant.

Analyze the following automation failure.

Explain:
1. Why it failed
2. Possible fix
3. Suggested locator improvement

Error log:
{error_log}
"""

    try:

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False
            }
        )

        result = response.json()
        return result.get("response")

    except:
        return "AI analysis failed."