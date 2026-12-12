#provides a shared helper for sending a prompt directly to an OpenAI chat model and returning the generated text.

from langsmith import traceable#Imports LangSmith's `traceable` decorator. It is used to record the function execution, inputs, and output in LangSmith for debugging and monitoring.
from openai import OpenAI#Imports the official OpenAI Python client used to make chat completion API requests.
from app.utils.config import OPENAI_API_KEY, MODEL_NAME#Imports the centralized API credential and model name. `OPENAI_API_KEY` authenticates requests; `MODEL_NAME` is `gpt-4o-mini

client = OpenAI(api_key=OPENAI_API_KEY)#Creates one reusable OpenAI client when this module is imported. This avoids creating a client on every LLM request.

@traceable(name="LLM Call")#Decorates `call_llm` so every invocation appears as an `LLM Call` trace in LangSmith. It does not alter the function's result
def call_llm(prompt: str):#Defines the public helper. It accepts a string prompt and has no explicitly declared return type.
    response = client.chat.completions.create(#Calls the OpenAI chat-completions API and stores the complete API response
        model=MODEL_NAME,#Uses the configured model, currently `gpt-4o-mini`, instead of hardcoding it separately.
        messages=[#Supplies the conversation sent to the model.
            {"role": "system", "content": "You are a helpful AI assistant."},#Sets baseline assistant behavior. This is a system instruction telling the model how to respond generally.
            {"role": "user", "content": prompt}#Places the caller's prompt in the user's message slot. It can contain a question or a RAG prompt.
        ]
    )
    return response.choices[0].message.content#Extracts the text from the first generated choice and returns it as a string
