import os
import sys
from pathlib import Path
import pytest

root = Path('/tmp/attempt/repo')
sys.path[:0] = [str(root/'src'),str(root)]
sys.exit(pytest.main(['-q','-c','/dev/null','-p','no:cacheprovider',
                      '--tb=short','--junitxml=/tmp/attempt/report.xml',
                      '/tests/test_contract.py']))
