"""Tool registry — the FULL catalog (the "many tools" the model must NOT see all at once).

Each entry is a plain typed function; StructuredTool.from_function derives the
JSON schema from the signature + docstring. That derived schema (`tool.args`)
is the "tool schema" piece of the meta-search triad.
"""

import base64
import hashlib
import math
from datetime import date

from langchain_core.tools import StructuredTool

# ---- math ----


def add(a: float, b: float) -> float:
    """Add two numbers."""
    return a + b


def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


def prime_factors(n: int) -> list[int]:
    """Return the prime factorization of an integer n as a list of factors."""
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def nth_fibonacci(n: int) -> int:
    """Return the n-th Fibonacci number (1-indexed: fib(1)=1, fib(2)=1)."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# ---- strings ----


def reverse_string(text: str) -> str:
    """Reverse a string."""
    return text[::-1]


def count_words(text: str) -> int:
    """Count whitespace-separated words in a text."""
    return len(text.split())


def slugify(text: str) -> str:
    """Convert text to a URL-safe slug (lowercase, hyphens)."""
    return "-".join("".join(c if c.isalnum() else " " for c in text.lower()).split())


# ---- dates ----


def days_between(start: str, end: str) -> int:
    """Number of days between two ISO dates (YYYY-MM-DD)."""
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


def weekday_of(iso_date: str) -> str:
    """Weekday name for an ISO date (YYYY-MM-DD)."""
    return date.fromisoformat(iso_date).strftime("%A")


# ---- finance ----


def compound_interest(principal: float, rate_pct: float, years: int) -> float:
    """Final amount after compound interest (annual compounding). rate_pct e.g. 5 for 5%."""
    return round(principal * (1 + rate_pct / 100) ** years, 2)


def loan_monthly_payment(principal: float, annual_rate_pct: float, months: int) -> float:
    """Fixed monthly payment for an amortizing loan."""
    r = annual_rate_pct / 100 / 12
    return round(principal * r / (1 - (1 + r) ** -months), 2) if r else round(principal / months, 2)


# ---- units ----


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit."""
    return celsius * 9 / 5 + 32


def km_to_miles(km: float) -> float:
    """Convert kilometers to miles."""
    return km * 0.621371


# ---- crypto / encoding ----


def sha256_hex(text: str) -> str:
    """SHA-256 hex digest of a UTF-8 string."""
    return hashlib.sha256(text.encode()).hexdigest()


def base64_encode(text: str) -> str:
    """Base64-encode a UTF-8 string."""
    return base64.b64encode(text.encode()).decode()


# ---- geometry ----


def circle_area(radius: float) -> float:
    """Area of a circle given its radius."""
    return math.pi * radius**2


TOOLS: list[StructuredTool] = [
    StructuredTool.from_function(f)
    for f in [
        add, multiply, prime_factors, nth_fibonacci,
        reverse_string, count_words, slugify,
        days_between, weekday_of,
        compound_interest, loan_monthly_payment,
        celsius_to_fahrenheit, km_to_miles,
        sha256_hex, base64_encode, circle_area,
    ]
]
BY_NAME = {t.name: t for t in TOOLS}


def search_registry(query: str, k: int = 5) -> list[StructuredTool]:
    """Naive keyword scorer over name+description. Swap for embeddings in prod."""
    terms = [w for w in query.lower().split() if len(w) > 2]
    def score(t: StructuredTool) -> int:
        hay_name, hay_desc = t.name.lower(), (t.description or "").lower()
        return sum(3 * (w in hay_name) + (w in hay_desc) for w in terms)
    ranked = sorted(TOOLS, key=score, reverse=True)
    return [t for t in ranked if score(t) > 0][:k]
