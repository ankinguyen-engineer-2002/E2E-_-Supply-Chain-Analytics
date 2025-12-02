from dbt.cli.main import dbtRunner
import os

# Set DBT_PROFILES_DIR to current directory so it finds our profiles.yml
os.environ["DBT_PROFILES_DIR"] = os.getcwd()

dbt = dbtRunner()
cli_args = ["debug"]

print("Running dbt debug...")
res = dbt.invoke(cli_args)

if res.success:
    print("dbt debug passed!")
else:
    print("dbt debug failed!")
    if res.exception:
        print(res.exception)
