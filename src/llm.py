from langchain_openai import ChatOpenAI

def get_llm():
    llm = ChatOpenAI(
        model="qwen3-32b",
        base_url="http://a6k2.dgx:34000/v1",
        api_key="sk-QqSwSWVma-7W2m5sOQDsmQ"
    )
    return llm
