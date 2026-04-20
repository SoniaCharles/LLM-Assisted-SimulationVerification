from data_parser import (
    build_example_systems,
    build_medium_example_systems,
    build_harder_example_systems,
    build_failure_example_systems,
)
from llm_integration import generate_candidate_relation_with_refinement, ollama_generator


def run_case(case_name, builder, model="gemma3:latest", max_iters=3, use_bad_generator=False):
    print("=" * 70)
    print(f"{case_name} Transition System :")
    print("=" * 70)

    #  builds all the systems (small, medium, hard, failure)
    K1, K2 = builder()

    # validate the transition systems. 
    K1.validate()
    K2.validate()
    
    # using the Ollama generator to generate a valid relation. 
    generator = lambda prompt: ollama_generator(prompt, model=model)

    # result returned by Ollama
    result = generate_candidate_relation_with_refinement(
        K1,
        K2,
        text_generator=generator,
        max_iters=max_iters,
    )

    # Prints out the history of refienement if made any. 
    for step in result["history"]:
        print(f"\n--- Iteration {step['iteration']} ---")
        print("Parsed Relation:")
        print(step["relation"])
        print()

        if step["valid"]: print("Is it Valid? ", step["message"])
        else: print("Is it Valid? ", step["message"])
        print()


    print("Results: \n")
    if result["success"]: print("Did we find a Valid relation from the Transition systems: YES!!!") 
    else: print("Did we find a Valid relation from the Transition systems: NO, Couldn't find a valid relation :( ")
    print("Final Relation:", result["final_relation"])
    print()

def main():
    cases = [
        ("Small", build_example_systems, False),
        ("Medium", build_medium_example_systems, False),
        ("Hard", build_harder_example_systems, False),
        ("Failure", build_failure_example_systems, False),
    ]

    for case_name, builder, use_bad_generator in cases:
        run_case(
            case_name=case_name,
            builder=builder,
            model="gemma3:latest",
            max_iters=3,
            use_bad_generator=use_bad_generator,
        )


if __name__ == "__main__":
    main()