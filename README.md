# Qdrant Landing Page Demo Data

Synthetic vector data and 3D visualization for the Qdrant landing page demo. Generates clustered embeddings with NASA space imagery to showcase vector similarity search visually.

## Quick Start

Generate the data files:

```bash
pip install -r requirements.txt
python scripts/generate_data.py
```

This creates the visualization data in `data/`.

## Data Files

| File | Description |
|------|-------------|
| `data/points.json` | Full dataset with 384-dim embeddings (~1.6MB) |
| `data/points_light.json` | Visualization data without embeddings (~33KB) |
| `data/points.csv` | CSV export for spreadsheet analysis |

Each point includes:
- `id`: Unique identifier
- `category`: Cluster label (Planets, Galaxies, Nebulae, Stars, Moons, Asteroids)
- `color`: Hex color for the category
- `name`: Generated name
- `file_name`: Associated image filename
- `x`, `y`, `z`: 3D coordinates from UMAP reduction
- `embedding`: 384-dimensional vector (full JSON only)

## How Data Generation Works

1. **Synthetic Embeddings**: Creates 150 points across 6 categories. Each category gets a random cluster center in 384-dimensional space, with points scattered around it using controlled variance.

2. **Normalization**: Embeddings are L2-normalized (unit length), matching real-world embedding models.

3. **UMAP Reduction**: Reduces 384 dimensions to 3D coordinates using UMAP with cosine distance. This preserves cluster structure while enabling visualization.

4. **Output**: Coordinates are scaled and centered for consistent visualization bounds.

## Replacing Images

The `images/` directory contains NASA space photos. To use your own images:

1. Replace files in `images/` with your images
2. Match the naming convention: `{category}_{number:03d}.jpg` (e.g., `planets_001.jpg`)
3. Categories: `planets`, `galaxies`, `nebulae`, `stars`, `moons`, `asteroids`
4. Run `python scripts/generate_data.py` to regenerate data

Or fetch fresh NASA images:

```bash
python scripts/fetch_nasa_images.py
```

## Full Visualization Build

To build the complete interactive Three.js visualization:

```bash
# Generate data first
python scripts/generate_data.py

# Build visualization (local testing)
python scripts/build_visualization.py

# Build with S3 image URL for production
python scripts/build_visualization.py "https://your-bucket.s3.amazonaws.com/images"
```

Output:
- `dist/index.html` - Production build
- `dist/local_test.html` - Local testing version (uses `../images/`)

### Upload Images to S3

For production deployment with S3-hosted images:

```bash
# Set AWS credentials first
python scripts/upload_images_to_s3.py your-bucket-name
```

## Deployment

### GitHub Pages

The repo includes a GitHub Actions workflow (`.github/workflows/deploy.yml`) that:

1. Generates fresh data on every push to `main`/`master`
2. Builds the visualization with your S3 image URL
3. Deploys to GitHub Pages

**Setup:**

1. Go to repo Settings > Pages > Source: "GitHub Actions"
2. Add repository variable `S3_IMAGE_URL` with your S3 bucket URL (Settings > Secrets and variables > Actions > Variables)
3. Push to trigger deployment

### Manual Deployment

Copy the contents of `dist/` to any static hosting service.

## Project Structure

```
.
├── data/               # Generated data files
├── dist/               # Built visualization output
├── images/             # Source images (NASA photos)
├── scripts/
│   ├── generate_data.py        # Create embeddings + UMAP
│   ├── build_visualization.py  # Build HTML from template
│   ├── fetch_nasa_images.py    # Download NASA images
│   └── upload_images_to_s3.py  # S3 upload helper
├── templates/
│   └── visualization.html      # Three.js visualization template
└── terraform/          # Infrastructure as code (optional)
```
