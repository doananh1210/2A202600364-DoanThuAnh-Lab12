import time
import random

def ask(question: str) -> str:
    """
    Mock LLM response generator.
    """
    # Simulate processing time
    time.sleep(1)
    
    responses = [
        f"Thinking about your question: '{question}'... The answer is yes!",
        "That's a great question. According to my data, this is possible but requires careful planning.",
        "I'm an AI agent specialized in production systems. I can help you with your query.",
        "Could you provide more details? I'm logic-bound to be as accurate as possible."
    ]
    
    return random.choice(responses)
