#!/usr/bin/env python
"""Check syntax of main.py and report exact error location."""

import ast
import sys

try:
    with open('app/main.py', 'r') as f:
        code = f.read()
    tree = ast.parse(code)
    print("SUCCESS: File parses correctly")
    sys.exit(0)
except SyntaxError as e:
    print(f"SYNTAX ERROR: {e}")
    print(f"Error line: {e.lineno}")
    print(f"Error text: {e.text}")
    sys.exit(1)