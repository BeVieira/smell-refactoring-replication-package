from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

def classify_message_type(message) -> tuple[str, str | None]:
    """Classify LangChain message into display type and extract content.

    Returns:
        (type, content) - type is one of: User, Agent, Data, Control
                        - content is extracted string or None
    """

    content = extract_content_string(getattr(message, 'content', None))

    if isinstance(message, HumanMessage):
        return ("User", content) if content else ("Control", content)

    if isinstance(message, ToolMessage):
        return ("Data", content)

    if isinstance(message, AIMessage):
        return ("Agent", content)

    return ("System", content)
