import os
import subprocess
import duckdb
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent

# 1. Initialize the LLM (The Brain) - Pointed at Local LM Studio
llm = ChatOpenAI(
    base_url="http://host.docker.internal:1234/v1",
    api_key="lm-studio", 
    temperature=0,
)

# 2. Give the brain hands (Tools)
@tool
def run_data_pipeline(project_dir: str) -> str:
    """Runs the dbt pipeline to extract, load, and transform the data. Use this when asked to run the pipeline or ETL."""
    try:
        print(f"🤖 [TOOL EXECUTING] Agent is running dbt build in {project_dir}...")
        result = subprocess.run(
            ["dbt", "build"], 
            cwd=project_dir, 
            capture_output=True, 
            text=True, 
            check=True
        )
        return f"Pipeline ran successfully! Log:\n{result.stdout}"
    except subprocess.CalledProcessError as e:
        return f"Pipeline failed. Error:\n{e.stderr}"

@tool
def write_dbt_model(file_path: str, sql_content: str) -> str:
    """Writes a new dbt SQL model to the specified file path (e.g. '/app/analytics/models/my_model.sql'). Use this to create or update dbt models."""
    try:
        print(f"🤖 [TOOL EXECUTING] Agent is writing a file to {file_path}...")
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            f.write(sql_content)
        return f"Successfully wrote dbt model to {file_path}"
    except Exception as e:
        return f"Failed to write file: {str(e)}"

@tool
def query_duckdb(query: str) -> str:
    """Executes a SQL query against the DuckDB database ('/app/analytics/dev.duckdb') and returns the results. Useful for answering data questions."""
    try:
        print(f"🤖 [TOOL EXECUTING] Agent is querying DuckDB:\n{query}")
        # Connect to DuckDB. read_only=True prevents database lock errors if dbt is also running
        con = duckdb.connect('/app/analytics/dev.duckdb', read_only=True)
        df = con.execute(query).df()
        return f"Query Results:\n{df.to_string()}"
    except Exception as e:
        return f"Query failed: {str(e)}"

# Give the agent access to all 3 tools!
tools = [run_data_pipeline, write_dbt_model, query_duckdb]

# 3. Construct the Agent using LangGraph
agent = create_react_agent(llm, tools)

# 4. Give the Agent a complex task!
print("\n--- Starting Agent ---\n")
task = """
I want you to do three things:
1. Write a new dbt model at '/app/analytics/models/bronze/stg_emails.sql' that selects only the `id` and `email` columns from `{{ ref('raw_customers') }}`.
2. Run the dbt pipeline in '/app/analytics' to build this new model.
3. Query the DuckDB database to show me all the records in your new `stg_emails` view (which should be in the `main` schema).
"""

print(f"User Task: {task}\n")

result = agent.invoke({"messages": [("user", task)]})

# Print the conversation
for message in result['messages']:
    message.pretty_print()
