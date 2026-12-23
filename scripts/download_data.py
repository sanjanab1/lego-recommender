#download data from Rebrickable

import gzip 
import shutil 
from pathlib import Path 

import requests 

BASE_URL = "https://cdn.rebrickable.com/media/downloads"
FILES = ["sets.csv","themes.csv"]
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

def download(name:str) -> Path: 
    gz_path = RAW_DIR / f"{name}.gz"
    out_path = RAW_DIR / name
    
    print(f"Downloading {name}...")
    resp = requests.get(f"{BASE_URL}/{name}.gz", stream=True, timeout=30)
    resp.raise_for_status()
    with open(gz_path, "wb") as f:
        for chunk in resp.iter_content(chunk_size=8192):
            f.write(chunk)

    with gzip.open(gz_path, "rb") as src, open(out_path, "wb") as dst:
        shutil.copyfileobj(src, dst)
    gz_path.unlink()
    
    return out_path


def main() -> None: 
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        path = download(name)
        print(f"  saved {path.relative_to(RAW_DIR.parent.parent)}")

if __name__ == "__main__":
    main()