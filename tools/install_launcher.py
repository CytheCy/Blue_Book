"""Install an optional per-user desktop launcher; never touches system packages."""
from pathlib import Path
import os

root = Path(__file__).resolve().parents[1]
applications = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "applications"
applications.mkdir(parents=True, exist_ok=True)
# Desktop Exec quoting is not shell quoting. Escape reserved characters in double quotes.
def quote(value):
    return '"' + str(value).replace('\\', '\\\\').replace('"', '\\"').replace('`', '\\`').replace('$', '\\$').replace('%', '%%') + '"'
launcher = applications / "Blue_Book.desktop"
launcher.write_text(f'''[Desktop Entry]
Type=Application
Name=Blue_Book
Comment=Plain-text fiction editor
Exec={quote(root / 'launch.sh')} %f
Icon={root / 'assets/Blue_Book.svg'}
Terminal=false
Categories=Utility;TextEditor;
MimeType=text/plain;text/markdown;
StartupNotify=true
''', encoding="utf-8")
print(launcher)
