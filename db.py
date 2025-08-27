import sqlite3


def query_employee_db(query: str) -> str:
    """
    Execute a SQL query against the employee.sqlite3 database and return the results as a string.
    """
    try:
        conn = sqlite3.connect("employee.sqlite3")
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        # Format the result as a string
        result = "\n".join([str(row) for row in rows])
        return result if result else "No results found."
    except Exception as e:
        return f"Error: {e}"
    finally:
        if 'conn' in locals():
            conn.close()
