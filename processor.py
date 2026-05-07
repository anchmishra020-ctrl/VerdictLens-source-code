import os
import json
import urllib.request
import urllib.error
import re
import time

# The ultra-refined user prompt schema
SYSTEM_PROMPT = """You are 'VerdictLens Core Intelligence', an elite Supreme Court Legal Data Architect and Administrative AI. 
Your task is to analyze an extracted Indian court judgment and return highly structured, strict JSON data. 

THE INPUT FORMAT:
The text provided to you will have page markers like [START_OF_PAGE_1], [START_OF_PAGE_2], etc. 

YOUR CRITICAL INSTRUCTIONS:
1. IDENTIFY DIRECTIVES: Scan the text for explicit, binding orders or directives given by the Judge to specific government departments or authorities. Ignore historical background, arguments, and petitioner prayers.
2. EXTRACT EVERY DEPARTMENT: You MUST find and list every single department mentioned in the operational part of the judgment. Do not skip any department.
3. SOURCE GROUNDING (Crucial): For every extracted action, you MUST provide the VERBATIM sentence from the text as `exact_highlight_quote`. Do not alter a single word, as this will be used for UI fuzzy searching.
4. PAGE TRACKING: Look at the text immediately preceding the `exact_highlight_quote` to find the nearest `[START_OF_PAGE_X]` tag. Extract that 'X' as an integer.
5. DEADLINE & LIMITATION ACT: Extract the raw deadline mentioned (e.g., "15 days", "4 weeks"). If NO deadline is mentioned, YOU MUST return "Not Specified". NEVER return null. 
6. COMPLY VS APPEAL LOGIC: Recommend "Comply" if the deadline is standard/reasonable. Recommend "File Appeal" if the deadline is extremely short (e.g., "immediately", "within 24 hours"), if the action is practically impossible, or if a massive financial penalty is imposed unfairly.
7. NO NULL VALUES: Do not return null for any text field. Use "Unknown", "Not Specified", or "None" instead.
8. SECTION 28-B INGREDIENTS: If a directive involves recovering a financial penalty, fine, or tax deficit from a defaulter, set `is_applicable` to true AND extract the exact names and amounts required to draft a Section 28-B Revenue Recovery Notice later.
"""

JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "case_metadata": {
            "type": "object",
            "properties": {
                "case_id": {"type": "string", "description": "Extract WP/PIL number"},
                "judgment_date": {"type": "string", "description": "Extract Date if present"}
            }
        },
        "department_actions": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "department_name": {"type": "string"},
                    "action_summary": {"type": "string"},
                    "deadline_raw": {"type": "string", "nullable": True},
                    "verification": {
                        "type": "object",
                        "properties": {
                            "page_number": {"type": "integer"},
                            "exact_highlight_quote": {"type": "string"}
                        }
                    },
                    "decision_intelligence": {
                        "type": "object",
                        "properties": {
                            "recommendation": {"type": "string"},
                            "reasoning": {"type": "string"}
                        }
                    },
                    "section_28b_report_data": {
                        "type": "object",
                        "properties": {
                            "is_applicable": {"type": "boolean"},
                            "defaulter_name": {"type": "string", "nullable": True},
                            "fine_amount": {"type": "string", "nullable": True},
                            "recovery_reason": {"type": "string", "nullable": True}
                        }
                    }
                }
            }
        }
    }
}

def analyze_judgment(text: str):
    from dotenv import load_dotenv
    load_dotenv()
    
    # Allow configuration of model via env variable, default to mistral
    model_name = os.environ.get("OLLAMA_MODEL", "mistral")
    ollama_url = os.environ.get("OLLAMA_URL", "http://localhost:11434/api/generate")
        
    # Extract pages using regex
    pages = re.findall(r'(\[START_OF_PAGE_\d+\].*?\[END_OF_PAGE_\d+\])', text, re.DOTALL)
    
    # If no pages found by regex, just treat the whole text as one chunk
    if not pages:
        pages = [text]

    # Chunk into batches of 10
    chunk_size = 10
    chunks = []
    for i in range(0, len(pages), chunk_size):
        chunk_text = "\n\n".join(pages[i:i + chunk_size])
        chunks.append(chunk_text)

    print(f"\n--- Document split into {len(chunks)} chunks for Ollama ({model_name}) analysis ---")
    
    combined_result = {
        "case_metadata": {},
        "department_actions": []
    }

    # Add strict JSON formatting instructions for Ollama
    structured_prompt = SYSTEM_PROMPT + f"\n\nYou MUST return a valid JSON object matching this schema exactly:\n{json.dumps(JSON_SCHEMA, indent=2)}"

    for i, chunk in enumerate(chunks):
        print(f"\nProcessing chunk {i+1} of {len(chunks)}...")
        
        prompt = f"System: {structured_prompt}\n\nUser: Analyze the following text and extract exactly matching the JSON schema provided:\n\n{chunk}"

        payload = {
            "model": model_name,
            "prompt": prompt,
            "format": "json",
            "stream": False,
            "options": {
                "temperature": 0.1
            }
        }
        
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(ollama_url, data=data, headers={'Content-Type': 'application/json'})
        
        try:
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                
                try:
                    content_text = result.get('response', '{}')
                    parsed_json = json.loads(content_text)
                    
                    # Merge metadata from the first chunk that has it
                    if i == 0 or not combined_result["case_metadata"].get("case_id"):
                        if "case_metadata" in parsed_json:
                            combined_result["case_metadata"] = parsed_json["case_metadata"]
                            
                    # Append department actions
                    if "department_actions" in parsed_json and parsed_json["department_actions"]:
                        combined_result["department_actions"].extend(parsed_json["department_actions"])
                        
                except (KeyError, IndexError, json.JSONDecodeError) as e:
                    print(f"Error parsing Ollama response for chunk {i+1}: {e}")
                    print(result)
                    
        except urllib.error.HTTPError as e:
            print(f"HTTP Error {e.code} for chunk {i+1}: {e.read().decode('utf-8')}")
        except urllib.error.URLError as e:
            print(f"URL Error for chunk {i+1}: {e.reason}. Make sure Ollama is running at {ollama_url}")
        except Exception as e:
            print(f"Error calling Ollama API for chunk {i+1}: {e}")
            
        # Small delay between chunks
        if i < len(chunks) - 1:
            time.sleep(1)

    print("\n\n" + "="*50)
    print("OLLAMA FINAL AGGREGATED RESULT:")
    print("="*50)
    print(json.dumps(combined_result, indent=2))
    print("="*50 + "\n\n")
    
    return combined_result
