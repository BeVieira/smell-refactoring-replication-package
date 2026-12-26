from typing import Optional
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

def extract_content_string(content: Optional[str]) -> Optional[str]:
    return content or None

def classify_message_type(message) -> tuple[str, Optional[str]]:
    content = extract_content_string(message.content)

    if isinstance(message, (HumanMessage,)):
        if content and content.strip() == "Continue":
            return ("Control", content)
        return ("User", content)

    if isinstance(message, ToolMessage):
        return ("Data", content)

    if isinstance(message, AIMessage):
        return ("Agent", content)

    return ("System", content)
