from dotenv import load_dotenv

load_dotenv()

from langchain.tools import tool
from deepagents import create_deep_agent


@tool
def search_flights(origin: str, destination: str) -> str:
    """Search available flights between two cities. Returns flight options with prices."""
    return (
        f"Flights {origin}->{destination}: "
        "[NH101 $850 nonstop 11h], [UA837 $720 1-stop 15h], [JL5 $910 nonstop 10.5h]"
    )


@tool
def get_exchange_rate(currency: str) -> str:
    """Get USD exchange rate for a currency code like JPY, EUR."""
    rates = {"JPY": 155.2, "EUR": 0.92, "INR": 83.4}
    return f"1 USD = {rates.get(currency.upper(), '???')} {currency.upper()}"


agent = create_deep_agent(
    model="anthropic:claude-haiku-4-5-20251001",
    tools=[search_flights, get_exchange_rate],
    system_prompt=(
        "You are a travel booking assistant. Always quote prices in both USD "
        "and the destination's local currency. Be concise."
    ),
)
