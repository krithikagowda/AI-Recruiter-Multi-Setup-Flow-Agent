from agent import run_agent
from tools.hiring_evaluator import evaluate_candidate

if __name__ == "__main__":

    user_input = input("Enter hiring goal: ")

    job, results = run_agent(user_input)

    print("\n=== TOP CANDIDATES ===\n")

    for i, r in enumerate(results):
        strengths = r.get("strengths") or []
        risks = r.get("risks") or []

        print(f"{i + 1}. {r['name']}")
        print(f"   Score: {r['score']}")
        skills = r.get("skills") or []
        print(
            f"   Skills: {', '.join(skills) if skills else 'None'}"
        )
        exp = (r.get("experience") or "").strip()
        if exp:
            print(f"   Experience: {exp}")
        print(
            f"   Strengths: {', '.join(strengths) if strengths else 'None'}"
        )
        print(
            f"   Risks: {', '.join(risks) if risks else 'None'}"
        )
        print()

    print("=== HIRING EVALUATIONS (rubric) ===\n")
    print("Generating structured evaluations…\n")

    for r in results:
        report = evaluate_candidate(user_input, job, r)
        print(report)
        print()
        print("-" * 50)
        print()
