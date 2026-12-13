from __future__ import print_function

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import minitest  # noqa: E402
import test_core  # noqa: E402
import test_facts  # noqa: E402

if __name__ == "__main__":
    sys.exit(minitest.run_modules([test_core, test_facts]))
