
from src.ai_engine import get_llm


def main():
    try:
        print("Connecting to Groq...")

        llm = get_llm()

        response = llm.invoke(
            "Reply with: Groq connection successful!"
        )

        print("\nGroq response:")
        print(response.content)

    except Exception as error:
        print("\nGroq connection failed:")
        print(error)


if __name__ == "__main__":
    main()
