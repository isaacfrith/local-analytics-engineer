import duckdb
import plotly.express as px
import random

# 1. Connect to the DuckDB database that dbt just updated
# (We pass read_only=True so it doesn't lock the database if dbt tries to run)
con = duckdb.connect('analytics/dev.duckdb', read_only=True)

# 2. Query our transformed dbt model and load it into a Pandas DataFrame
# (dbt builds models in the 'main' schema by default)
df = con.execute("SELECT * FROM main.stg_customers").df()
print("--- Extracted Data ---")
print(df)

# 3. Let's add a random 'purchases' column just so we have a number to graph!
df['purchases'] = [random.randint(1, 100) for _ in range(len(df))]

# 4. Build an interactive Plotly bar chart
fig = px.bar(
    df, 
    x='full_name', 
    y='purchases', 
    title='Customer Purchases', 
    template='plotly_dark',
    color='purchases'
)

# 5. Export the chart to an HTML file
fig.write_html('chart.html')
print("\n✅ Chart successfully saved to chart.html!")
