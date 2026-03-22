# bridge file. 
import ast
import re
from typing import Callable, Optional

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

A valid relation should satisfy:
1. Every initial state in K1 matches some initial state in K2.
2. Related states must have identical labels.
3. Every successor in K1 must be matched by a successor in K2 that is also in R.

{format_system_for_llm('K1', K1)}

{format_system_for_llm('K2', K2)}
""".strip()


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
