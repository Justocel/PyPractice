from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent / "src"))

from market_scraper.run_pipeline import main


if __name__ == "__main__":
    main()

