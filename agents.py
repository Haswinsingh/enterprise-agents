import os, time, json, random
from dotenv import load_dotenv
load_dotenv()


# Gemini client (google-generativeai)
try:
    import google.generativeai as genai
    genai_api_key = os.getenv('GEMINI_API_KEY')
    if genai_api_key:
        genai.configure(api_key=genai_api_key)
        GEMINI_AVAILABLE = True
        GEMINI_MODEL = os.getenv('GEMINI_MODEL','gemini-2.5-pro')
    else:
        GEMINI_AVAILABLE = False
except Exception:
    GEMINI_AVAILABLE = False

# Google Custom Search client
try:
    from googleapiclient.discovery import build
    GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
    GOOGLE_CSE_ID = os.getenv('GOOGLE_CSE_ID')
    if GOOGLE_API_KEY and GOOGLE_CSE_ID:
        CSE_SERVICE = build('customsearch', 'v1', developerKey=GOOGLE_API_KEY)
        CSE_AVAILABLE = True
    else:
        CSE_AVAILABLE = False
except Exception:
    CSE_AVAILABLE = False

class MemoryBank:
    """In-memory key-value store for MVP."""
    def __init__(self):
        self.store = {}
    def put(self, key, value):
        self.store[key] = value
    def get(self, key, default=None):
        return self.store.get(key, default)

class PlannerAgent:
    """Create a 3-section outline using Gemini when available, else mock."""
    def plan(self, topic: str):
        if GEMINI_AVAILABLE:
            prompt = f"Create a JSON outline with keys: intro, body (list of bullet points), conclusion for the topic: {topic}. Keep output strictly JSON."
            try:
                resp = genai.TextGeneration.create(model=GEMINI_MODEL, prompt=prompt, max_output_tokens=400)
                text = resp.text if hasattr(resp, 'text') else str(resp)
                # try to parse JSON from the response
                try:
                    obj = json.loads(text)
                    return obj
                except Exception:
                    # fallback: create a simple parsed structure
                    return {
                        'title': topic,
                        'intro': f'Introduction: brief overview of {topic}.',
                        'body': [f'Point about {topic}.'],
                        'conclusion': f'Conclusion and takeaways about {topic}.'
                    }
            except Exception as e:
                # on any Gemini error, fallback to mock
                return {
                    'title': topic,
                    'intro': f'Introduction: brief overview of {topic}.',
                    'body': [f'Point about {topic}.'],
                    'conclusion': f'Conclusion and takeaways about {topic}.'
                }
        else:
            # mocked outline
            time.sleep(0.6)
            return {
                'title': topic,
                'intro': f'Introduction: brief overview of {topic}.',
                'body': [f'Key point about {topic}.', f'Second point about {topic}.'],
                'conclusion': f'Conclusion and takeaways about {topic}.'
            }

class ResearcherAgent:
    """Perform grounded web search using Google CSE when configured, else mock results."""
    def research(self, topic: str, body_hint: str):
        query = f"{topic} {body_hint}".strip()
        if CSE_AVAILABLE:
            try:
                res = CSE_SERVICE.cse().list(q=query, cx=os.getenv('GOOGLE_CSE_ID'), num=5).execute()
                items = res.get('items', [])
                facts = []
                for it in items:
                    facts.append({
                        'title': it.get('title'),
                        'snippet': it.get('snippet'),
                        'link': it.get('link')
                    })
                return facts
            except Exception as e:
                # fallback to mock on API error
                return self._mock_search(topic)
        else:
            return self._mock_search(topic)

    def _mock_search(self, topic):
        time.sleep(1.0)
        facts = [
            {'title': f'Example source 1 for {topic}', 'snippet': f'A factual sentence about {topic}.', 'link':'https://example.com/1'},
            {'title': f'Example source 2 for {topic}', 'snippet': f'Another fact regarding {topic}.', 'link':'https://example.com/2'}
        ]
        random.shuffle(facts)
        return facts

class SynthesizerAgent:
    """Draft a plain-text report using outline, research facts, and memory."""
    def __init__(self, memory: MemoryBank = None):
        self.memory = memory or MemoryBank()

    def synthesize(self, topic: str, outline: dict, facts: list):
        # ensure at least one fact stored in memory by earlier step
        key_fact = self.memory.get('key_fact')

        # Build prompt for Gemini or fallback
        prompt_parts = [
            f"Write a factual 3-section report for the topic: {topic}.",
            "Use the following outline:",
            str(outline),
            "Include the following research facts (with sources):",
            json.dumps(facts[:5], ensure_ascii=False, indent=2),
            "If available, integrate this memory fact into the body:",
            str(key_fact) if key_fact else 'None'
        ]
        prompt = '\n\n'.join(prompt_parts)

        if GEMINI_AVAILABLE:
            try:
                resp = genai.TextGeneration.create(model=GEMINI_MODEL, prompt=prompt, max_output_tokens=800)
                text = resp.text if hasattr(resp, 'text') else str(resp)
                return text
            except Exception as e:
                # fallback to deterministic assembly
                pass

        # Fallback synthesizer logic (deterministic)
        parts = []
        parts.append(outline.get('intro','Introduction.'))
        parts.append('\n-- Body --\n')
        for f in facts:
            parts.append(f"- {f.get('snippet')} (source: {f.get('link')})")
        parts.append('\n-- Integrated Memory Fact --\n')
        if key_fact:
            if isinstance(key_fact, dict):
                parts.append(f"Key fact from MemoryBank: {key_fact.get('snippet')} (source: {key_fact.get('link')})")
            else:
                parts.append(f"Key fact from MemoryBank: {str(key_fact)}")
        else:
            parts.append('No memory facts available.')
        parts.append('\n-- Conclusion --\n')
        parts.append(outline.get('conclusion','Conclusion.'))
        return '\n'.join(parts)
