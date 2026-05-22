"""Example: long-chain reasoning on a tricky math/logic question.

Run:
    python -m examples.long_chain_demo
"""
from mimo_orbit import long_chain


def main() -> None:
    question = (
        "A snail climbs 3 meters up a wall during the day and slips 2 meters "
        "back at night. The wall is 10 meters tall. How many days until it "
        "reaches the top? Reason carefully about the last day."
    )
    out = long_chain(question, iterations=3)
    print("FINAL:", out["answer"])
    print("\nTotal credits used:", out["total_credits"])


if __name__ == "__main__":
    main()
