import os
import pandas as pd
from dotenv import load_dotenv
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevance
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from datasets import Dataset

load_dotenv()

def run_evaluation(questions, answers, contexts):
    """
    Runs RAGAS evaluation on a set of Q&A pairs.
    Each input should be a list.
    """
    data = {
        "question": questions,
        "answer": answers,
        "contexts": contexts # List of lists of strings
    }
    
    dataset = Dataset.from_dict(data)
    
    # Initialize LLM and Embeddings for evaluation
    judgement_llm = ChatOpenAI(model="gpt-4-turbo-preview")
    embeddings = OpenAIEmbeddings()
    
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevance],
        llm=judgement_llm,
        embeddings=embeddings
    )
    
    return result.to_pandas()

if __name__ == "__main__":
    # Example usage
    sample_questions = ["What is the main topic of the document?"]
    sample_answers = ["The document discusses AI engineering habits."]
    sample_contexts = [["The document discusses AI engineering habits in production environments."]]
    
    print("Running RAGAS evaluation...")
    results = run_evaluation(sample_questions, sample_answers, sample_contexts)
    print(results)
