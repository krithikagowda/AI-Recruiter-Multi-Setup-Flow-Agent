from agent import run_agent

if __name__ == "__main__":

    user_input = input("Enter hiring goal: ")

    results = run_agent(user_input)

    print("\n=== RESULTS ===\n")

    for r in results:
        print(r)