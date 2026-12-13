"""Create a deterministic 100,000-word UTF-8 manuscript for manual testing."""
from pathlib import Path
import sys

path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("artifacts/100000-word-manuscript.txt")
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text("The quiet writer watched the rain beside her bedroom window.\n" * 10000, encoding="utf-8")
print(path)
