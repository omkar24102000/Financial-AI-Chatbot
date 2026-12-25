from src.finbert_embeddings import FinBERTEmbedding
from src.llm_generator import run_assistant

embedding_model = FinBERTEmbedding()
def main():
    question = input("\nAsk your question: ").strip()
    if not question:
        print("Please enter a valid question.")
        return


    answer = run_assistant(question, embedding_model, account_id="ACC001")

    print("\n========== FINAL ANSWER ==========")
    print(answer)



if __name__ == "__main__":
    main()


 # how may rupees i bought nvidia stock and how many quantities