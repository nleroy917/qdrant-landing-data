#!/usr/bin/env python3
"""
Main script to generate the complete Qdrant landing page visualization.
Run this to generate data, fetch images, and build the HTML.
"""

import subprocess
import sys
from pathlib import Path


def run_script(script_name: str, args: list = None) -> bool:
    """Run a Python script and return success status."""
    script_path = Path(__file__).parent / script_name
    cmd = [sys.executable, str(script_path)]
    if args:
        cmd.extend(args)

    print(f"\n{'='*60}")
    print(f"Running: {script_name}")
    print('='*60)

    result = subprocess.run(cmd, cwd=Path(__file__).parent.parent)
    return result.returncode == 0


def main():
    """Run the full pipeline."""
    print("Qdrant Landing Page Visualization Builder")
    print("=========================================\n")

    # Step 1: Generate synthetic data
    if not run_script("generate_data.py"):
        print("Error: Data generation failed!")
        return 1

    # Step 2: Fetch NASA images (optional - can skip if you have images)
    if "--skip-images" not in sys.argv:
        if not run_script("fetch_nasa_images.py"):
            print("Warning: Image fetching had issues, continuing...")

    # Step 3: Build visualization
    s3_url = None
    for i, arg in enumerate(sys.argv):
        if arg == "--s3-url" and i + 1 < len(sys.argv):
            s3_url = sys.argv[i + 1]

    build_args = [s3_url] if s3_url else []
    if not run_script("build_visualization.py", build_args):
        print("Error: Visualization build failed!")
        return 1

    print("\n" + "="*60)
    print("BUILD COMPLETE!")
    print("="*60)
    print("\nOutput files:")
    print("  - dist/index.html (for production with S3 URLs)")
    print("  - dist/local_test.html (for local testing)")
    print("\nTo test locally:")
    print("  cd dist && python -m http.server 8000")
    print("  Then open: http://localhost:8000/local_test.html")
    print("\nTo deploy to GitHub Pages:")
    print("  1. Push dist/index.html to your repo")
    print("  2. Enable GitHub Pages in repo settings")
    print("  3. Upload images to your S3 bucket")

    return 0


if __name__ == "__main__":
    sys.exit(main())
