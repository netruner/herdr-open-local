"""Remote bulk-download worker. Read only the single requested regular file."""
import base64,json,sys
from pathlib import Path

path=Path(sys.argv[1])
if not path.is_absolute(): sys.exit(2)
if path.is_dir() or path.is_symlink():
    print('null')
elif path.is_file() and path.stat().st_size<=25_000_000:
    with path.open('rb') as stream: data=stream.read(25_000_001)
    if len(data)>25_000_000: sys.exit(3)
    print(json.dumps(base64.b64encode(data).decode('ascii')))
else:
    sys.exit(3)
