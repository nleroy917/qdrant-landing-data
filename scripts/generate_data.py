"""
Generate synthetic clustered embeddings for Qdrant landing page demo.
Creates embeddings that form visually appealing clusters when UMAP reduced.
"""

import numpy as np
import polars as pl
from umap import UMAP
import json
from pathlib import Path

# Configuration
N_POINTS = 150
N_CLUSTERS = 6
EMBEDDING_DIM = 384  # Common embedding dimension
RANDOM_SEED = 42

# Space-themed categories for clusters
CATEGORIES = [
    {"name": "Planets", "color": "#4ECDC4", "count": 30},
    {"name": "Galaxies", "color": "#FF6B6B", "count": 25},
    {"name": "Nebulae", "color": "#9B59B6", "count": 25},
    {"name": "Stars", "color": "#F39C12", "count": 25},
    {"name": "Moons", "color": "#3498DB", "count": 25},
    {"name": "Asteroids", "color": "#95A5A6", "count": 20},
]

def generate_clustered_embeddings() -> tuple[np.ndarray, list, list]:
    """
    Generate high-dimensional embeddings that form nice clusters.
    """
    np.random.seed(RANDOM_SEED)

    all_embeddings = []
    all_labels = []
    all_metadata = []

    point_id = 0

    for _, category in enumerate(CATEGORIES):
        n_samples = category["count"]

        # Generate cluster center in high-dimensional space
        center = np.random.randn(EMBEDDING_DIM) * 2

        # Generate points around this center with some variance
        # Use different variances per cluster for visual interest
        # Higher variance = looser clusters
        variance = 0.8 + np.random.rand() * 6.0
        embeddings = center + np.random.randn(n_samples, EMBEDDING_DIM) * variance

        # Normalize embeddings (common for real embeddings)
        embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)

        all_embeddings.append(embeddings)
        all_labels.extend([category["name"]] * n_samples)

        # Generate metadata for each point
        for i in range(n_samples):
            metadata = {
                "id": point_id,
                "category": category["name"],
                "color": category["color"],
                "name": f"{category['name'][:-1] if category['name'].endswith('s') else category['name']}_{point_id}",
                "file_name": f"{category['name'].lower()}_{i:03d}.jpg",
            }
            all_metadata.append(metadata)
            point_id += 1

    embeddings = np.vstack(all_embeddings)

    return embeddings, all_labels, all_metadata


def apply_umap_3d(embeddings: np.ndarray) -> np.ndarray:
    """
    Reduce embeddings to 3D using UMAP.
    """
    print("Applying UMAP reduction to 3D...")
    reducer = UMAP(
        n_components=3,
        n_neighbors=15,
        min_dist=0.5,  # Higher = more spread out clusters
        metric='cosine',
        random_state=RANDOM_SEED
    )
    coords_3d = reducer.fit_transform(embeddings)

    # Scale to reasonable range for visualization
    coords_3d = (coords_3d - coords_3d.mean(axis=0)) / coords_3d.std(axis=0) * 3.5

    return coords_3d


def main():
    output_dir = Path(__file__).parent.parent / "data"
    output_dir.mkdir(exist_ok=True)

    print(f"Generating {sum(c['count'] for c in CATEGORIES)} points across {len(CATEGORIES)} categories...")

    # Generate embeddings
    embeddings, labels, metadata = generate_clustered_embeddings()
    print(f"Generated embeddings shape: {embeddings.shape}")

    # Apply UMAP
    coords_3d = apply_umap_3d(embeddings)
    print(f"3D coordinates shape: {coords_3d.shape}")

    # Combine into final dataset
    data = []
    for i, meta in enumerate(metadata):
        data.append({
            **meta,
            "x": float(coords_3d[i, 0]),
            "y": float(coords_3d[i, 1]),
            "z": float(coords_3d[i, 2]),
            "embedding": embeddings[i].tolist(),  # Keep original embedding for reference
        })

    # Save as JSON for the visualization
    output_file = output_dir / "points.json"
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Saved {len(data)} points to {output_file}")

    # Also save a lighter version without full embeddings (for faster loading)
    light_data = [{k: v for k, v in d.items() if k != 'embedding'} for d in data]
    light_file = output_dir / "points_light.json"
    with open(light_file, 'w') as f:
        json.dump(light_data, f, indent=2)
    print(f"Saved light version to {light_file}")

    # Save as CSV (without embeddings - those would make the CSV huge)
    csv_file = output_dir / "points.csv"
    df = pl.DataFrame(light_data)
    df.write_csv(csv_file)
    print(f"Saved CSV to {csv_file}")

    # Print summary
    print("\nCategory distribution:")
    for cat in CATEGORIES:
        print(f"  {cat['name']}: {cat['count']} points ({cat['color']})")


if __name__ == "__main__":
    main()
