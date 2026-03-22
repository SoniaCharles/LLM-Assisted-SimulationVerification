import json
from transition_system import TransitionSystem

def build_example_systems():
    K1 = TransitionSystem(
        states={"s0", "s1", "s2"},
        initial_states={"s0"},
        transitions={
            "s0": {"s1"},
            "s1": {"s2"},
            "s2": {"s2"}
        },
        labels={
            "s0": {"a"},
            "s1": {"b"},
            "s2": {"c"}
        }
    )

    K2 = TransitionSystem(
        states={"q0", "q1", "q2"},
        initial_states={"q0"},
        transitions={
            "q0": {"q1"},
            "q1": {"q2"},
            "q2": {"q2"}
        },
        labels={
            "q0": {"a"},
            "q1": {"b"},
            "q2": {"c"}
        }
    )

    return K1, K2

