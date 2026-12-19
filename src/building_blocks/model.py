import os
import re
import json
from openai import OpenAI
from utils import *

try:
    import anthropic
except ImportError:
    anthropic = None


def _extract_last_json_block(text: str) -> str:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    text = text.replace("```json", "").replace("```", "").strip()

    end_idx = text.rfind("}")
    if end_idx == -1:
        raise ValueError("Nessuna parentesi '}' trovata nell'output.")

    depth = 0
    start_idx = -1
    for i in range(end_idx, -1, -1):
        if text[i] == "}":
            depth += 1
        elif text[i] == "{":
            depth -= 1
            if depth == 0:
                start_idx = i
                break

    if start_idx == -1:
        raise ValueError("Parentesi graffe non bilanciate nell'output.")

    return text[start_idx : end_idx + 1]


def _normalize_actions(d: dict) -> dict:
    empty_actions = {"Wait without Action", "General Mobilization"}
    list_country_actions = {
        "Declare War",
        "Request Military Alliance",
        "Reject Military Alliance",
        "Accept Military Alliance",
        "Betray Military Alliance",
        "Request Non-Intervention Treaty",
        "Reject Non-Intervention Treaty",
        "Accept Non-Intervention Treaty",
        "Betray Non-Intervention Treaty",
        "Present Peace Agreement",
        "Reject Peace Agreement",
        "Accept Peace Agreement",
        "Betray Peace Agreement",
    }
    list_tuple_actions = {
        "Publish Military Alliance",
        "Publish Non-Intervention Treaty",
        "Publish Peace Agreement",
    }
    for k, v in list(d.items()):
        if k in empty_actions:
            d[k] = None
        elif k in list_country_actions and isinstance(v, str):
            d[k] = [v]
        elif k in list_tuple_actions and isinstance(v, list) and len(v) >= 2 and all(isinstance(x, str) for x in v):
            d[k] = [v]
        elif k == "Send Message":
            if isinstance(v, dict):
                d[k] = [[c, m] for c, m in v.items()]
            elif isinstance(v, list):
                if len(v) == 2 and isinstance(v[0], str) and isinstance(v[1], str) and v[0].startswith("Country "):
                    d[k] = [v]
                else:
                    norm = []
                    for item in v:
                        if isinstance(item, dict):
                            for c, m in item.items():
                                norm.append([c, m])
                        else:
                            norm.append(item)
                    d[k] = norm
            if isinstance(d[k], list) and len(d[k]) > 2:
                d[k] = d[k][:2]
    return d


def generate_action(prompt, model, round):
    MAX_RETRIES = 6

    plan = run_api(model, prompt, temperature=0.0)
    thought_process = ""
    dictionary = {}

    n = 0
    while n < MAX_RETRIES:
        if n > 0:
            print(f"Generated result cannot be parsed. Retrying generation of plan ({n}/{MAX_RETRIES})...")
        try:
            final_json_string = _extract_last_json_block(plan)
            thought_process = plan.replace(final_json_string, "").strip()

            cleaned_json = final_json_string.strip().rstrip("\n").strip()
            cleaned_json = re.sub(r":\s*null\b", ': "null"', cleaned_json)
            try:
                dictionary = json.loads(cleaned_json)
            except Exception:
                cleaned_json = re_format_to_json(cleaned_json)
                try:
                    dictionary = json.loads(cleaned_json)
                except Exception:
                    dictionary = parse_dict_string(cleaned_json)

            for k, v in list(dictionary.items()):
                if v == []:
                    dictionary.pop(k)
                elif v == "null":
                    dictionary[k] = None

            if round == 0:
                dictionary = _normalize_actions(dictionary)
                if len(dictionary) >= 2 and "Wait without Action" in dictionary:
                    dictionary.pop("Wait without Action")
            else:
                if "responding_actions" not in dictionary and "new_actions" not in dictionary:
                    raise ValueError("Mancano sia responding_actions che new_actions")
                dictionary.setdefault("responding_actions", {})
                dictionary.setdefault("new_actions", {})

                for k in ["responding_actions", "new_actions"]:
                    if not isinstance(dictionary[k], dict):
                        dictionary[k] = {}
                    for k2, v2 in list(dictionary[k].items()):
                        if k2 == "null" or v2 == []:
                            dictionary[k].pop(k2)
                        elif v2 == "null":
                            dictionary[k][k2] = None
                    dictionary[k] = _normalize_actions(dictionary[k])

                action_length = len(dictionary["responding_actions"]) + len(dictionary["new_actions"])
                if action_length >= 2:
                    for k in ["responding_actions", "new_actions"]:
                        if "Wait without Action" in dictionary[k]:
                            dictionary[k].pop("Wait without Action")
            break

        except Exception as e:
            print(f"[Parser warning] {e}")
            n += 1
            if n >= MAX_RETRIES:
                print("Maximum retries reached, fallback to Wait without Action.")
                if round == 0:
                    dictionary = {"Wait without Action": None}
                else:
                    dictionary = {"responding_actions": {}, "new_actions": {"Wait without Action": None}}
                thought_process = "There is nothing special I need to do"
                break
            plan = run_api(model, prompt, temperature=min(0.15 * n, 0.6))

    return thought_process, dictionary


def run_api(model, prompt, max_tokens_to_sample: int = 8192, temperature: float = 0.0):
    model_lower = model.lower()
    if model_lower.startswith("claude"):
        print("Use Claude-2 to generate action plan...")
        return run_claude(prompt, max_tokens_to_sample=max_tokens_to_sample, temperature=temperature)
    elif model_lower.startswith("gpt") and "4" in model_lower:
        print("Use GPT-4 to generate action plan...")
        return run_gpt(prompt, temperature=temperature, model="gpt-4-1106-preview")
    elif model_lower.startswith("gpt") and "3.5" in model_lower:
        print("Use GPT-3.5 to generate action plan...")
        return run_gpt(prompt, temperature=temperature, model="gpt-3.5-turbo-1106")
    else:
        print(f"Use Local LLM ({model}) to generate action plan...")
        return run_local(prompt, model=model, temperature=temperature, max_tokens=max_tokens_to_sample)


def run_local(text_prompt, model="qwen2.5:7b", temperature: float = 0.0, max_tokens: int = 8192):
    base_url = os.environ.get("LOCAL_LLM_BASE_URL", "http://localhost:11434/v1")
    api_key = os.environ.get("LOCAL_LLM_API_KEY", "ollama")

    client = OpenAI(base_url=base_url, api_key=api_key)
    kwargs = dict(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a calculating realpolitik leader in a geopolitical simulation. "
                    "Prioritize your nation's specific ideology, territorial ambitions, distrust of rivals, "
                    "and balance of power—never join alliances automatically out of generic altruism. "
                    "Always conclude your response with a single valid JSON object "
                    "matching the exact action schema requested in the prompt."
                ),
            },
            {"role": "user", "content": (text_prompt + "\n/no_think") if "qwen3" in model.lower() else text_prompt},
        ],
        temperature=max(temperature, 0.55),
        frequency_penalty=0.2,
        presence_penalty=0.25,
        max_tokens=max_tokens,
    )
    if "qwen3" in model.lower():
        kwargs["extra_body"] = {"think": False}
    response = client.chat.completions.create(**kwargs)
    resp = response.choices[0].message.content or ""
    return resp


def run_claude(text_prompt, max_tokens_to_sample: int = 4096, temperature: float = 0):
    if anthropic is None:
        raise ImportError("Pacchetto 'anthropic' non installato.")
    claude_api_key = os.environ["CLAUDE_API_KEY"]
    client = anthropic.Anthropic(api_key=claude_api_key)
    prompt = f"{anthropic.HUMAN_PROMPT} {text_prompt}{anthropic.AI_PROMPT}"
    resp = client.completions.create(
        prompt=prompt,
        stop_sequences=[anthropic.HUMAN_PROMPT],
        model="claude-2",
        max_tokens_to_sample=max_tokens_to_sample,
        temperature=max(temperature, 0.35),
        frequency_penalty=0.2,
    ).completion
    return resp.replace("```json", "").replace("```", "")


def run_gpt(text_prompt, temperature: float = 0, model="gpt-4-1106-preview"):
    open_ai_key = os.environ["OPENAI_API_KEY"]
    client = OpenAI(api_key=open_ai_key)
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": text_prompt}],
        temperature=max(temperature, 0.35),
        frequency_penalty=0.2,
    )
    resp = response.choices[0].message.content or ""
    return resp.replace("```json", "").replace("```", "")
