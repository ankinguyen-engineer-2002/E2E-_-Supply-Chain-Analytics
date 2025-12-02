from dbt.cli.main import dbtRunner
import sys

# Initialize dbtRunner
dbt = dbtRunner()

# Create a CLI args list
# We use --no-use-colors to avoid ANSI codes in output
# We might not be able to skip interaction easily with init, but let's try.
# If this hangs, we will have to create structure manually.
cli_args = ["init", "supply_chain_analytics", "--adapter", "postgres"]

# Run the command
print("Starting dbt init...")
res = dbt.invoke(cli_args)

# Inspect the results
if res.success:
    print("dbt init completed successfully!")
else:
    print("dbt init failed!")
    if res.exception:
        print(res.exception)
