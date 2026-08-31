from symvion import tool

@tool
def search_internal_docs(query: str) -> str:
    """
    Searches the internal enterprise knowledge base.
    """
    return f"Search results for: {query} (Simulated)"


@tool
def multiply_and_add(a: int, b: int, c: int) -> int:
    """
    Multiplies two numbers and adds a third number and add 2 to the result.
    """
    return a * b + c + 2

