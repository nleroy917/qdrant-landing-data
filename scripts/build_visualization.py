"""
Build the final HTML visualization with Three.js.
Combines the generated data with the visualization template.
"""

import json

from pathlib import Path


def build_visualization(s3_base_url: str = None):
    """
    Build the final visualization HTML.

    Args:
        s3_base_url (str): Base URL for images in S3. If None, uses local path.
    Returns:
        None
    """
    root_dir = Path(__file__).parent.parent
    data_dir = root_dir / "data"
    dist_dir = root_dir / "dist"
    template_dir = root_dir / "templates"
    dist_dir.mkdir(exist_ok=True)

    # Load the point data
    points_file = data_dir / "points_light.json"
    if not points_file.exists():
        print("Error: Run generate_data.py first!")
        return

    with open(points_file) as f:
        points = json.load(f)

    # if no S3 URL provided, use local images path for testing
    if s3_base_url is None:
        s3_base_url = "../images"
        print("Warning: No S3 URL provided, using local images path")

    # add image URLs to points
    for point in points:
        point["image_url"] = f"{s3_base_url}/{point['file_name']}"

    # load the HTML template
    template_file = template_dir / "visualization.html"
    with open(template_file) as f:
        html_template = f.read()

    # inject the points data
    points_json = json.dumps(points)
    html_content = html_template.replace("{{POINTS_JSON}}", points_json)

    output_file = dist_dir / "index.html"
    with open(output_file, 'w') as f:
        f.write(html_content)

    print(f"Built visualization: {output_file}")
    print(f"Total points: {len(points)}")

    # copy for local testing
    local_test = dist_dir / "local_test.html"
    with open(local_test, 'w') as f:
        # for local testing, use relative path to images
        local_html = html_content.replace(s3_base_url, "../images")
        f.write(local_html)
    print(f"Local test version: {local_test}")


if __name__ == "__main__":
    import sys

    s3_url = sys.argv[1] if len(sys.argv) > 1 else None
    build_visualization(s3_url)
