from agents import function_tool

from db import query_employee_db


@function_tool
def run_query(query: str) -> str:
    """
    Run a query against the database and return the result.
    """
    result = query_employee_db(query)
    return result
