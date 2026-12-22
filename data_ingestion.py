
import zipfile
from pathlib import Path

# Define paths
BASE_DIR = Path(__file__).resolve().parent

ZIP_FILE = BASE_DIR / "data" / "online+retail+ii.zip"
EXTRACT_DIR = BASE_DIR / "data"

def extract_excel_file():

    # Check whether ZIP file exists
    if not ZIP_FILE.exists():
        raise FileNotFoundError(f"ZIP file not found: {ZIP_FILE}")

    # Extract ZIP contents
    with zipfile.ZipFile(ZIP_FILE, "r") as zip_ref:

        print("Files available inside ZIP:")
        print(zip_ref.namelist())

        zip_ref.extractall(EXTRACT_DIR)

    print("Extraction completed successfully!")

if __name__ == "__main__":
    extract_excel_file()
