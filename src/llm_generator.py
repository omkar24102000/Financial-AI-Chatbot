import ollama
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama
from langchain_core.messages import ToolMessage

from src.tools.document_tool import create_document_search_tool
from src.tools.portfolio_mcp_client import (
    TOOL_SERVER,
    execute_mcp_tool,
    get_ollama_tool_definitions,
)
from src.tools.stock_tool import get_stock_price, convert_usd_to_inr

SYSTEM_PROMPT = """
You are a Financial AI Assistant.

DOCUMENT SEARCH RULES:
- Whenever the user asks a question about uploaded financial PDFs,
  you MUST call search_financial_documents.
- Never answer document-related questions from your own knowledge.
- Read the retrieved document chunks carefully.
- Extract the answer from the retrieved text.
- Always mention the source page number.
- If the retrieved documents do not contain the answer,
  clearly say that the information was not found.
- Never invent financial information.

Other existing financial tool rules...
"""

def create_llm(tools):
    """Gemini first; Ollama answers if the Gemini call fails."""
    local = ChatOllama(model="qwen3:4b", reasoning=True).bind_tools(tools)

    try:
        gemini = ChatGoogleGenerativeAI(
            model="gemini-3.1-flash-lite", max_retries=1, timeout=30
        ).bind_tools(tools)
    except Exception as error:  # e.g. missing API key
        print("Gemini unavailable, using Ollama:", error)
        return local

    return gemini.with_fallbacks([local])


def run_assistant(question, embedding_model, account_id, model="qwen3:4b"):
    search_documents = create_document_search_tool(embedding_model)

    tools = [get_stock_price,convert_usd_to_inr, search_documents, *get_ollama_tool_definitions()]

    local_functions = {
        "get_stock_price": get_stock_price,
        "convert_usd_to_inr":convert_usd_to_inr,
        "search_financial_documents": search_documents,
    }

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    llm = create_llm(tools)

    for _ in range(8):
        response = llm.invoke(messages)
        messages.append(response)

        if not response.tool_calls:
            return response.text

        for tool_call in response.tool_calls:
            name = tool_call["name"]
            arguments = tool_call["args"]
            print("Calling tool:", name)

            try:
                if name in TOOL_SERVER:
                    result = execute_mcp_tool(name, arguments, account_id)
                elif name in local_functions:
                    result = local_functions[name](**arguments)
                else:
                    result = "Unknown tool requested."
            except Exception as error:
                result = f"Tool execution failed: {error}"

            messages.append(
                ToolMessage(content=str(result), tool_call_id=tool_call["id"])
            )

    return "Unable to complete the request within the tool-call limit."


def run_assistant_chat(
    question,
    embedding_model,
    account_id,
    chat_history=None,

):
    search_documents = create_document_search_tool(embedding_model)

    tools = [
        get_stock_price,
        convert_usd_to_inr,
        search_documents,
        *get_ollama_tool_definitions()
    ]

    local_functions = {
        "get_stock_price": get_stock_price,
        "convert_usd_to_inr": convert_usd_to_inr,
        "search_financial_documents": search_documents,
    }

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    if chat_history:
        messages.extend(chat_history)

    messages.append({"role": "user", "content": question})

    llm = create_llm(tools)

    for i in range(8):
        response = llm.invoke(messages)

        print("Iteration:", i)
        print("Tool calls:", response.tool_calls)
        print("Response:", response.content)
        print("Metadata:", response.response_metadata)

        messages.append(response)

        if not response.tool_calls:
            return response.text, messages

        for tool_call in response.tool_calls:
            name = tool_call["name"]
            arguments = tool_call["args"]

            try:
                if name in TOOL_SERVER:
                    result = execute_mcp_tool(
                        name, arguments, account_id
                    )
                elif name in local_functions:
                    function = local_functions[name]

                    if name == "search_financial_documents":
                        result = function.invoke(arguments)
                    else:
                        result = function(**arguments)
                else:
                    result = "Unknown tool requested."

            except Exception as error:
                result = f"Tool execution failed: {error}"

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"]
                )
            )

    return "Unable to complete the request within the tool-call limit.", messages