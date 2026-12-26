from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

def classify_message_type(message) -> tuple[str, str | None]:
    """Classify LangChain message into display type and extract content.

    Returns:
        (type, content) - type is one of: User, Agent, Data, Control
                        - content is extracted string or None
    """

    content = extract_content_string(getattr(message, 'content', None))

    match message:
        case HumanMessage():
            return ("User", content)
        case ToolMessage():
            return ("Data", content)
        case AIMessage():
            return ("Agent", content)
        case _:
            return ("Control", content)
