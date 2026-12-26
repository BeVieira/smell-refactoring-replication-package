    from dataclasses import dataclass

    @dataclass
    class InvestmentDebateState:
        history: str = ""
        bull_history: str = ""
        bear_history: str = ""
        current_response: str = ""
        count: int = 0

    def bull_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]

        prompt = generate_prompt(investment_debate_state)

        response = llm.invoke(prompt)

        argument = f"Bull Analyst: {response.content}"

        new_investment_debate_state = update_investment_debate_state(investment_debate_state, argument)

        return {"investment_debate_state": new_investment_debate_state}

    def generate_prompt(investment_debate_state: InvestmentDebateState) -> str:
        # ... (same logic as in the original code)
        return prompt

    def update_investment_debate_state(investment_debate_state: InvestmentDebateState, argument: str) -> InvestmentDebateState:
        return InvestmentDebateState(
            history=investment_debate_state.history + "\n" + argument,
            bull_history=investment_debate_state.bull_history + "\n" + argument,
            bear_history=investment_debate_state.bear_history,
            current_response=argument,
            count=investment_debate_state.count + 1,
        )
