from agents import Agent, function_tool
from pydantic import BaseModel


@function_tool
def get_database_schema():
    """
    Retrieve the entire schema of the employee.sqlite3 database.
    """
    import sqlite3
    try:
        conn = sqlite3.connect("employee.sqlite3")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT sql FROM sqlite_master WHERE type IN ('table', 'index', 'view', 'trigger')")
        schema_rows = cursor.fetchall()
        schema = "\n\n".join([row[0] for row in schema_rows if row[0]])
        return schema if schema else "No schema found."
    except Exception as e:
        return f"Error: {e}"
    finally:
        if 'conn' in locals():
            conn.close()


class QueryOutput(BaseModel):
    query: str


query_creator_agent = Agent(
    name="query-creator-agent",
    instructions="Create a query to get the data from the database as per the user's request. Use the schema to create the query. The value of any field should not case sensitive.",
    model="gpt-4.1-mini",
    output_type=QueryOutput,
    tools=[get_database_schema],
)
