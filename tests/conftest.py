import os

os.environ["PROMPTGUARD_NO_LOG"] = "1"
os.environ["PROMPTGUARD_PROVIDER"] = "mock"
os.environ.pop("PROMPTGUARD_MODEL", None)
