"""Note 118 mock test: RETIRED by note 124 (the text lift was removed). Runs _n124_test.py instead."""
import os, runpy, sys

sys.argv = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "_n124_test.py")]
runpy.run_path(sys.argv[0], run_name="__main__")
