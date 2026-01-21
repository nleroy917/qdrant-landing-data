"""
Fetch NASA space images for the Qdrant demo visualization.
Uses NASA's Image and Video Library API (no API key required).
"""

import time
import json

from pathlib import Path

import requests


# nasa image API endpoint
NASA_API = "https://images-api.nasa.gov/search"

# search queries for each category
CATEGORY_SEARCHES = {
    "Planets": ["jupiter", "saturn", "mars planet", "neptune planet", "venus planet", "mercury planet", "uranus planet", "earth from space"],
    "Galaxies": ["galaxy hubble", "andromeda galaxy", "spiral galaxy", "elliptical galaxy"],
    "Nebulae": ["nebula hubble", "orion nebula", "crab nebula", "eagle nebula", "helix nebula"],
    "Stars": ["star cluster", "sun solar", "supernova", "red giant star"],
    "Moons": ["moon lunar", "europa moon", "titan moon", "io moon", "ganymede"],
    "Asteroids": ["asteroid", "comet", "meteor", "bennu asteroid"],
}

# how many images to fetch per category
IMAGES_PER_CATEGORY = {
    "Planets": 30,
    "Galaxies": 25,
    "Nebulae": 25,
    "Stars": 25,
    "Moons": 25,
    "Asteroids": 20,
}


def search_nasa_images(query: str, max_results: int = 10) -> list:
    """
    Search NASA Image Library for images.
    """
    params = {
        "q": query,
        "media_type": "image",
        "page_size": min(max_results, 100),
    }

    try:
        response = requests.get(NASA_API, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        results = []
        items = data.get("collection", {}).get("items", [])

        for item in items[:max_results]:
            # Get image metadata
            item_data = item.get("data", [{}])[0]
            links = item.get("links", [])

            # Find the thumbnail/preview image
            image_url = None
            for link in links:
                if link.get("rel") == "preview":
                    image_url = link.get("href")
                    break

            if image_url:
                results.append({
                    "title": item_data.get("title", "Unknown"),
                    "description": item_data.get("description", "")[:200],
                    "nasa_id": item_data.get("nasa_id", ""),
                    "preview_url": image_url,
                    "date_created": item_data.get("date_created", ""),
                })

        return results
    except Exception as e:
        print(f"Error searching for '{query}': {e}")
        return []


def get_full_image_url(nasa_id: str) -> str:
    """
    Get the full-resolution image URL for a NASA ID.

    Args:
        nasa_id (str): The NASA ID of the image.
    Returns:
        str: URL of the full-resolution image, or None if not found.
    """
    try:
        manifest_url = f"https://images-api.nasa.gov/asset/{nasa_id}"
        response = requests.get(manifest_url, timeout=30)
        response.raise_for_status()
        data = response.json()

        items = data.get("collection", {}).get("items", [])

        # Prefer medium or small size for web display
        for item in items:
            href = item.get("href", "")
            if "~medium" in href or "~small" in href:
                return href

        # Fall back to first jpg
        for item in items:
            href = item.get("href", "")
            if href.endswith(".jpg") or href.endswith(".jpeg"):
                return href

        return None
    except Exception as e:
        print(f"Error fetching full image for NASA ID '{nasa_id}': {e}")
        return None


def download_image(url: str, output_path: Path) -> bool:
    """
    Download an image to the specified path.

    Args:
        url (str): URL of the image to download.
        output_path (Path): Local path to save the image.
    Returns:
        bool: True if download succeeded, False otherwise.
    """
    try:
        response = requests.get(url, timeout=60)
        response.raise_for_status()

        with open(output_path, 'wb') as f:
            f.write(response.content)
        return True
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return False


def fetch_images_for_category(category: str, searches: list, count: int, output_dir: Path) -> list:
    """
    Fetch images for a single category.
    Args:
        category (str): Category name.
        searches (list): List of search terms.
        count (int): Number of images to fetch.
        output_dir (Path): Directory to save images.
    Returns:
        list: List of downloaded image metadata.
    """
    print(f"\nFetching images for {category}...")

    all_results = []
    images_per_search = max(count // len(searches) + 2, 5)

    for search_term in searches:
        results = search_nasa_images(search_term, images_per_search)
        all_results.extend(results)
        time.sleep(0.5)  # Be nice to the API

    # Deduplicate by nasa_id
    seen = set()
    unique_results = []
    for r in all_results:
        if r["nasa_id"] not in seen:
            seen.add(r["nasa_id"])
            unique_results.append(r)

    # Take only what we need
    selected = unique_results[:count]

    print(f"  Found {len(unique_results)} unique images, using {len(selected)}")

    # Download images
    downloaded = []
    for i, item in enumerate(selected):
        filename = f"{category.lower()}_{i:03d}.jpg"
        output_path = output_dir / filename

        # Use preview URL (faster, web-optimized)
        if download_image(item["preview_url"], output_path):
            downloaded.append({
                "category": category,
                "filename": filename,
                "title": item["title"],
                "description": item["description"],
                "nasa_id": item["nasa_id"],
                "source_url": item["preview_url"],
            })
            print(f"    Downloaded: {filename}")

    return downloaded


def main():
    output_dir = Path(__file__).parent.parent / "images"
    output_dir.mkdir(exist_ok=True)

    all_images = []

    for category, searches in CATEGORY_SEARCHES.items():
        count = IMAGES_PER_CATEGORY.get(category, 20)
        images = fetch_images_for_category(category, searches, count, output_dir)
        all_images.extend(images)

    # Save manifest
    manifest_path = output_dir / "manifest.json"
    with open(manifest_path, 'w') as f:
        json.dump(all_images, f, indent=2)

    print(f"\n{'='*50}")
    print(f"Downloaded {len(all_images)} images total")
    print(f"Manifest saved to: {manifest_path}")

    # Summary
    print("\nSummary by category:")
    from collections import Counter
    counts = Counter(img["category"] for img in all_images)
    for cat, count in counts.items():
        print(f"  {cat}: {count}")


if __name__ == "__main__":
    main()
