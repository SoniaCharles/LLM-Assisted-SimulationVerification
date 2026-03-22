from data_parser import build_example_systems
from verifier import verify_simulation
from llm_integration import generate_candidate_relation


def bad_generator(prompt: str) -> str:
    return "{('s0', 'q0'), ('s1', 'q0'), ('s2', 'q2')}"


def main():
    # builds the transistion systems. 
    K1, K2 = build_example_systems()
    #  validates them.
    K1.validate()
    K2.validate()

    # generates a candidate relation using bad_generator
    relation, raw_output = generate_candidate_relation(
        K1,
        K2
    )

    # verify the relations. 
    valid, message = verify_simulation(K1, K2, relation)

    # raw output
    print("=== Raw LLM Output ===")
    print(raw_output)
    print()
    # parsed relation
    print("=== Parsed Relation ===")
    print(relation)
    print()

    if valid:
        print("Result: VALID")
        print("Message:", message)
    else:
        print("Result: INVALID")
        print("Counterexample:", message)


if __name__ == "__main__":
    main()