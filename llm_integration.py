# bridge file. 
import ast
import re
import json
import urllib.request
from typing import Callable, Optional
from verifier import verify_simulation
from transition_system import TransitionSystem


# converts the transistion system into readable text with stats, initial states, transisitons and labels. 
def format_system_for_llm(name: str, system: TransitionSystem) -> str:
    lines = [f"{name}:"]
    lines.append(f"States: {sorted(system.states)}")
    lines.append(f"Initial states: {sorted(system.initial_states)}")
    lines.append("Transitions:")
    for state in sorted(system.states):
        next_states = sorted(system.transitions.get(state, set()))
        lines.append(f"  {state} -> {next_states}")
    lines.append("Labels:")
    for state in sorted(system.states):
        labels = sorted(system.labels.get(state, set()))
        lines.append(f"  {state}: {labels}")
    return "\n".join(lines)


# creates the prompt. 
def build_llm_prompt(K1: TransitionSystem, K2: TransitionSystem) -> str:
    return f"""
    You are given two finite-state transition systems K1 and K2.
    Generate a candidate simulation relation R subset of S1 x S2.

    Return ONLY a Python-style set of tuples, for example:
    {{('s0', 'q0'), ('s1', 'q1')}}

    Important:
    - A simulation relation is NOT required to be one-to-one.
    - Multiple states from K1 may map to the SAME state in K2.
    - Choose pairs based on both labels and successor structure, not labels alone.

    A valid relation should satisfy:
    1. Every initial state in K1 matches some initial state in K2.
    2. Related states must have identical labels.
    3. Every successor in K1 must be matched by a successor in K2 that is also in R.

    {format_system_for_llm('K1', K1)}

    {format_system_for_llm('K2', K2)}
    """.strip()

def build_refinement_prompt(
    K1: TransitionSystem,
    K2: TransitionSystem,
    previous_output: str,
    verifier_feedback: str,
) -> str:
    return f"""
    You are given two finite-state transition systems K1 and K2.
    Generate a corrected candidate simulation relation R subset of S1 x S2.

    Return ONLY a Python-style set of tuples, for example:
    {{('s0', 'q0'), ('s1', 'q1')}}

    Important:
    - A simulation relation is NOT required to be one-to-one.
    - Multiple states from K1 may map to the SAME state in K2.
    - Do not assume s1 must match q1 and s2 must match q2 just because labels match.
    - You must satisfy all three conditions:
    1. Every initial state in K1 matches some initial state in K2.
    2. Related states must have identical labels.
    3. Every successor in K1 must be matched by a successor in K2 that is also in R.

    Previous candidate relation:
    {previous_output}

    Verifier feedback:
    {verifier_feedback}

    Correct the relation based on the verifier feedback.
    Do not repeat the same invalid pair(s).
    If a state in K1 cannot be matched to one K2 state, consider whether it should map to another K2 state with the same label.
    Return ONLY the corrected Python-style set of tuples and nothing else.

    {format_system_for_llm('K1', K1)}

    {format_system_for_llm('K2', K2)}
    """.strip()

def try_simple_repair(K1: TransitionSystem, K2: TransitionSystem, relation: set[tuple[str, str]]) -> set[tuple[str, str]]:
    original = set(relation)
    for (s, q_old) in list(original):
        target_label = K1.labels[s]
        for q_new in sorted(K2.states):
            if q_new == q_old:
                continue
            if K2.labels[q_new] != target_label:
                continue
            candidate = set(original)
            candidate.discard((s, q_old))
            candidate.add((s, q_new))
            valid, _ = verify_simulation(K1, K2, candidate)
            if valid:
                return candidate
    return original
    
#  parses through the raw ouput data and converts it into an actual python set of state pairs. 
def parse_relation(text: str) -> set[tuple[str, str]]:
    text = text.strip()

    match = re.search(r"\{.*\}", text, re.DOTALL)
    candidate = match.group(0) if match else text

    try:
        parsed = ast.literal_eval(candidate)
        if not isinstance(parsed, (set, list, tuple)):
            raise ValueError("LLM output is not a collection")

        relation = set()
        for item in parsed:
            if not (isinstance(item, tuple) and len(item) == 2):
                raise ValueError(f"Invalid relation element: {item!r}")
            left, right = item
            relation.add((str(left), str(right)))
        return relation
    except Exception:
        # Fallback: parse tuple patterns like (s0, q0) or ('s0', 'q0')
        pairs = re.findall(r"\(?['\"]?([A-Za-z0-9_]+)['\"]?\s*,\s*['\"]?([A-Za-z0-9_]+)['\"]?\)?", text)
        if not pairs:
            raise ValueError(f"Could not parse relation from LLM output: {text}")
        return {(a, b) for a, b in pairs}


# the fake LLM.
def heuristic_llm_response(K1: TransitionSystem, K2: TransitionSystem) -> str:
    relation: set[tuple[str, str]] = set()
    # Looks at states in K1
    for s in sorted(K1.states):
        # find states in K2 with identical label. 
        matching = [q for q in sorted(K2.states) if K1.labels[s] == K2.labels[q]]
        # makes a match and adds it to the final relation. 
        if matching:
            relation.add((s, matching[0]))
    return str(relation)



def generate_candidate_relation(
    K1: TransitionSystem,
    K2: TransitionSystem,
    text_generator: Optional[Callable[[str], str]] = None,
) -> tuple[set[tuple[str, str]], str]:
    # build the prompt.  
    prompt = build_llm_prompt(K1, K2)
    # gets raw output from heuristic LLM or the text generator. 
    raw_output = heuristic_llm_response(K1, K2) if text_generator is None else text_generator(prompt)
    # parses and returns a valid relation
    relation = parse_relation(raw_output)

    # gives both parsed relation and raw out put. 
    return relation, raw_output



def ollama_generator(prompt: str, model: str = "llama3") -> str:
    url = "http://localhost:11434/api/generate"

    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["response"]

def generate_candidate_relation_with_refinement(
    K1: TransitionSystem,
    K2: TransitionSystem,
    text_generator: Callable[[str], str],
    max_iters: int = 3,
) -> dict:
   
    history = []
    prompt = build_llm_prompt(K1, K2)

    for iteration in range(1, max_iters + 1):
        raw_output = text_generator(prompt)

        try:
            relation = parse_relation(raw_output)
        except Exception as e:
            error_message = f"Parse failure: {e}"
            history.append({
                "iteration": iteration,
                "prompt": prompt,
                "raw_output": raw_output,
                "relation": None,
                "valid": False,
                "message": error_message,
            })

            prompt = build_refinement_prompt(
                K1,
                K2,
                previous_output=raw_output,
                verifier_feedback=error_message,
            )
            continue

        valid, message = verify_simulation(K1, K2, relation)

        history.append({
            "iteration": iteration + 1,
            "prompt": prompt,
            "raw_output": raw_output,
            "relation": relation,
            "valid": valid,
            "message": message,
        })

        if valid:
            return {
                "success": True,
                "final_relation": relation,
                "final_message": message,
                "iterations_used": iteration,
                "history": history,
            }

        repaired_relation = try_simple_repair(K1, K2, relation)
        if repaired_relation != relation:
            repaired_valid, repaired_message = verify_simulation(K1, K2, repaired_relation)
            if repaired_valid:
                history.append({
                    "iteration": iteration,
                    "prompt": prompt,
                    "raw_output": "[auto-repair applied]",
                    "relation": repaired_relation,
                    "valid": True,
                    "message": "Yes, System fixed the result from the feedback received!",
                })
                return {
                    "success": True,
                    "final_relation": repaired_relation,
                    "final_message": "Yes, System fixed the result from the feedback received!",
                    "iterations_used": iteration,
                    "history": history,
                }

        prompt = build_refinement_prompt(
            K1,
            K2,
            previous_output=raw_output,
            verifier_feedback=message,
        )

    return {
        "success": False,
        "final_relation": history[-1]["relation"] if history else None,
        "final_message": "No valid simulation relation could be found after verifier-guided refinement." if history else "No attempts made.",
        "iterations_used": len(history),
        "history": history,
    }