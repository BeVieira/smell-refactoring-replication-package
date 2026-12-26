def classify_message_type(message) -> tuple[str, str | None]:
    """Classify LangChain message into display type and extract content.

    Returns:
        (type, content) - type is one of: User, Agent, Data, Control
                        - content is extracted string or None
    """
    from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

    content = extract_content_string(getattr(message, 'content', None))

    if isinstance(message, HumanMessage):
        if content and content.strip() == "Continue":
            return ("Control", content)
        return ("User", content)

    if isinstance(message, ToolMessage):
        return ("Data", content)

    if isinstance(message, AIMessage):
        return ("Agent", content)

    # Extract type based on message class name
    message_type = message.__class__.__name__

    # Map message class names to types
    type_mapping = {
        "HumanMessage": "User",
        "AIMessage": "Agent",
        "ToolMessage": "Data",
    }

    return (type_mapping.get(message_type, "System"), content)
