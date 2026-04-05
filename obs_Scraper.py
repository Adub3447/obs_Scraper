import requests
import json
from pathlib import Path
from urllib.parse import unquote

# Site identifiers from the HTML file
HOST = "publish-01.obsidian.md"
SITE_ID = "b3e87bb8a62e705cb8a762af38830bf1"
OUTPUT_DIR = Path("obsidian_md_files")

def get_all_pages():
    """Fetch the full list of pages from the Obsidian Publish cache endpoint."""
    url = f"https://{HOST}/cache/{SITE_ID}"
    print("Fetching page list...")
    r = requests.get(url)
    r.raise_for_status()
    data = r.json()
    # The cache returns a dict of {path: metadata}
    return list(data.keys())

def download_page(path: str):
    """Download raw markdown for a single page."""
    url = f"https://{HOST}/access/{SITE_ID}/{path}"
    r = requests.get(url)
    if r.status_code != 200:
        print(f"  ⚠️  Skipped ({r.status_code}): {path}")
        return

    # Decode the path for the local filename
    local_path = OUTPUT_DIR / unquote(path)
    local_path.parent.mkdir(parents=True, exist_ok=True)

    # If it's not already .md, save as-is (images, etc.)
    local_path.write_bytes(r.content)
    print(f"  ✅ {unquote(path)}")

def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    pages = get_all_pages()
    md_pages = [p for p in pages if p.endswith(".md")]
    other = [p for p in pages if not p.endswith(".md")]

    print(f"Found {len(md_pages)} markdown pages and {len(other)} other files.\n")

    for path in md_pages:
        download_page(path)

    print(f"\n🎉 Done! Files saved to '{OUTPUT_DIR}/'")

if __name__ == "__main__":
    main()