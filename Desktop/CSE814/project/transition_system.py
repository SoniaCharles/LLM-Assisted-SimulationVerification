# the constructor stores 4 poeces of the transition system: 
# States (S0, S1, S2, ....)
# Initial States (S0)
# Transitions. 
# Labels. 
class TransitionSystem:
    def __init__(self, states, initial_states, transitions, labels):
        # sets of states and initial sets. 
        self.states = set(states) 
        self.initial_states = set(initial_states)
        self.transitions = transitions
        self.labels = labels
    
    # Ensures if the transition system is well-formed. 
    def validate(self):
        # Each inital state is actaully in set of states. 
        for s in self.initial_states:
            if s not in self.states:
                raise ValueError(f"Initial state {s} is not in states")
        # Each transition source and target is valid state. 
        for s, next_states in self.transitions.items():
            if s not in self.states:
                raise ValueError(f"Transition source {s} is not in states")
            for t in next_states:
                if t not in self.states:
                    raise ValueError(f"Transition target {t} is not in states")
        # if all of these fail raise error. 
        for s in self.states:
            if s not in self.labels:
                raise ValueError(f"Missing label for state {s}")