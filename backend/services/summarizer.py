import json
from groq import Groq

# Models to try in order of preference (all confirmed text/chat models)
PREFERRED_MODELS = [
    "gemma2-9b-it",
    "gemma-7b-it",
    "mixtral-8x7b-32768",
    "llama-3.1-8b-instant",
    "llama3-8b-8192",
]

# Keywords that indicate a model is NOT a text/chat LLM
EXCLUDED_KEYWORDS = ["whisper", "orpheus", "tts", "speech", "audio", "vision", "guard"]

def get_available_model(client: Groq) -> str:
    """
    Fetches available models from Groq and returns the best available
    text/chat model from our preferred list.
    """
    try:
        models_response = client.models.list()
        available_ids = {m.id for m in models_response.data}

        # First try preferred models in order
        for model in PREFERRED_MODELS:
            if model in available_ids:
                return model

        # Fallback: pick any available model that looks like a text LLM
        for m in models_response.data:
            mid = m.id.lower()
            if not any(kw in mid for kw in EXCLUDED_KEYWORDS):
                return m.id
    except Exception:
        pass

    # Last resort hardcoded fallback
    return "gemma2-9b-it"


def summarize_meeting_transcript(transcript: str, api_key: str) -> dict:
    """
    Summarizes a meeting transcript using the best available Groq LLM.
    Returns a dict with: summary, key_decisions, action_items.
    """
    if not api_key or api_key == "YOUR_GROQ_API_KEY_HERE":
        raise ValueError("Groq API Key is missing. Please set GROQ_API_KEY in the .env file.")

    client = Groq(api_key=api_key)
    model = get_available_model(client)

    system_prompt = """
You are an elite executive assistant and meeting summarizer.
Analyze the provided meeting transcript and respond with ONLY a valid JSON object matching this schema:
{
  "summary": "Concise 3-5 sentence overall executive summary of the meeting.",
  "key_decisions": [
    "Decision 1 description",
    "Decision 2 description"
  ],
  "action_items": [
    {
      "task": "Specific task description",
      "owner": "Person assigned (or 'Unassigned')",
      "deadline": "Mentioned deadline (or 'Flexible')"
    }
  ]
}
Do not include any conversational intro/outro or markdown codeblocks outside the JSON if possible, just raw JSON.
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Here is the meeting transcript:\n\n{transcript}"}
        ],
        temperature=0.2,
    )

    content = response.choices[0].message.content

    # Strip markdown code fences if present
    content = content.strip()
    if content.startswith("```"):
        content = content.split("```")[1]
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    try:
        data = json.loads(content)
        return {
            "summary": data.get("summary", "No summary generated."),
            "key_decisions": data.get("key_decisions", []),
            "action_items": data.get("action_items", [])
        }
    except Exception:
        return {
            "summary": content,
            "key_decisions": [],
            "action_items": []
        }
