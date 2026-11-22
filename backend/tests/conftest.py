import os

# Before any app import: the engine reads ENV at import time and disables pooling for tests (one loop per test)
os.environ["ENV"] = "test"
os.environ["REGISTER_HOURLY_LIMIT"] = "1000"  # the suite registers many throw-away accounts from one address
# The suite sends hundreds of requests a minute from one address; tests/test_limits.py checks the limits themselves
for _name in ("RATE_LIMIT_AUTH_PER_MINUTE", "RATE_LIMIT_HEAVY_PER_MINUTE", "RATE_LIMIT_DEFAULT_PER_MINUTE"):
    os.environ[_name] = "100000"
