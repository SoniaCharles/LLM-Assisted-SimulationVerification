import json
from transition_system import TransitionSystem

# a easier Transistion system of the form (S (states), I (intial state), T (transitions), L (labels)) 
def build_example_systems():
    K1 = TransitionSystem(
        # All states of K1
        states = {"s0", "s1", "s2"},
        # Transition system K1 intial state
        initial_states = {"s0"},
        # Transition from one state to another. 
        transitions = {
            "s0": {"s1"},
            "s1": {"s2"},
            "s2": {"s2"}
        },
        # Labels of each state. 
        labels={
            "s0": {"a"},
            "s1": {"b"},
            "s2": {"c"}
        }
    )

    # Transition system 2. 
    K2 = TransitionSystem(
        # All states of K2. 
        states = {"q0", "q1", "q2"},
        # Transition system K2 intial state
        initial_states = {"q0"},
        # Transition from one state to another. 
        transitions = {
            "q0": {"q1"},
            "q1": {"q2"},
            "q2": {"q2"}
        },
        # Labels of each state. 
        labels = {
            "q0": {"a"},
            "q1": {"b"},
            "q2": {"c"}
        }
    )

    return K1, K2

#  A medium level transition system. 
def build_medium_example_systems():
    K1 = TransitionSystem(
        # All states of K1
        states = {"s0", "s1", "s2", "s3"},
        # Transition system K1 intial state
        initial_states = {"s0"},
        # Transition from one state to another. 
        transitions = {
            "s0": {"s1", "s2"},
            "s1": {"s3"},
            "s2": {"s3"},
            "s3": {"s3"},
        },
        # Labels of each state. 
        labels = {
            "s0": {"start"},
            "s1": {"mid"},
            "s2": {"mid"},
            "s3": {"end"},
        },
    )

    K2 = TransitionSystem(
        # All states of K2
        states = {"q0", "q1", "q2", "q3"},
        # Transition system K2 intial state
        initial_states = {"q0"},
        # Transition from one state to another. 
        transitions = {
            "q0": {"q1", "q2"},
            "q1": {"q3"},
            "q2": {"q3"},
            "q3": {"q3"},
        },
        # Labels of each state. 
        labels = {
            "q0": {"start"},
            "q1": {"mid"},
            "q2": {"mid"},
            "q3": {"end"},
        },
    )

    return K1, K2

# A harder level transition system. 
def build_harder_example_systems():
    K1 = TransitionSystem(
        # All states of K1
        states = {"s0", "s1", "s2", "s3"},
        # Transition system K1 intial state
        initial_states = {"s0"},
        # Transition from one state to another. 
        transitions = {
            "s0": {"s1", "s2"},
            "s1": {"s3"},
            "s2": {"s3"},
            "s3": {"s3"}
        },
        # Labels of each state. 
        labels = {
            "s0": {"start"},
            "s1": {"mid"},
            "s2": {"mid"},
            "s3": {"end"}
        }
    )

    K2 = TransitionSystem(
        # # All states of K2
        states = {"q0", "q1", "q2", "q3", "q4"},
        # Transition system K2 intial state
        initial_states = {"q0"},
        # Transition from one state to another. 
        transitions = {
            "q0": {"q1", "q2"},
            "q1": {"q3"},
            "q2": {"q4"},   
            "q3": {"q3"},
            "q4": {"q4"}
        },
        # Labels of each state. 
        labels = {
            "q0": {"start"},
            "q1": {"mid"},
            "q2": {"mid"},
            "q3": {"end"},
            "q4": {"dead"}   
        }
    )
    return K1, K2




def build_failure_example_systems():
    K1 = TransitionSystem(
        states = {"s0", "s1"},
        initial_states = {"s0"},
        transitions = {
            "s0": {"s1"},
            "s1": {"s1"},
        },
        labels = {
            "s0": {"a"},
            "s1": {"b"},
        },
    )

    K2 = TransitionSystem(
        states = {"q0", "q1"},
        initial_states = {"q0"},
        transitions = {
            "q0": {"q1"},
            "q1": {"q1"},
        },
        labels = {
            "q0": {"a"},
            # implanted mismatch on purpose. 
            "q1": {"c"},   
        },
    )

    return K1, K2