#!/bin/bash
# Self-test (~45 s): same as `python3 codeimg.py selftest` (that command is the cross-platform version; on Windows run it directly).
# --ai also tries one optional AI Horde image (slow, minutes).
exec python3 "$(cd "$(dirname "$0")" && pwd)/codeimg.py" selftest "$@"
