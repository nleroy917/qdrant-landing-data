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
    data_dir = Path(__file__).parent.parent / "data"
    dist_dir = Path(__file__).parent.parent / "dist"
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

    # build the HTML
    html_content = generate_html(points)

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


def generate_html(points: list) -> str:
    """
    Generate the complete HTML visualization. Its like React, but really not lol.

    Args:
        points (list): List of point data dictionaries.
    Returns:
        str: Complete HTML content.
    """

    points_json = json.dumps(points)

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Qdrant Vector Space Visualization</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            background: linear-gradient(135deg, #0a0a1a 0%, #1a1a3a 50%, #0a0a2a 100%);
            overflow: hidden;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}

        #canvas-container {{
            width: 100vw;
            height: 100vh;
            position: relative;
        }}

        canvas {{
            display: block;
        }}

        /* Hover card styling - matches Qdrant dark theme */
        #hover-card {{
            position: absolute;
            pointer-events: none;
            opacity: 0;
            transition: opacity 0.15s ease;
            z-index: 1000;
        }}

        .card {{
            background: rgba(20, 20, 40, 0.95);
            border: 1px solid rgba(100, 100, 150, 0.3);
            border-radius: 8px;
            padding: 0;
            min-width: 200px;
            max-width: 280px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
            backdrop-filter: blur(10px);
            overflow: hidden;
        }}

        .card-image {{
            width: 100%;
            height: 140px;
            object-fit: cover;
            display: block;
            background: #1a1a2e;
        }}

        .card-content {{
            padding: 12px;
        }}

        .card-row {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 6px;
            font-size: 12px;
        }}

        .card-label {{
            color: rgba(150, 150, 180, 0.8);
        }}

        .card-value {{
            color: rgba(220, 220, 255, 0.95);
            text-align: right;
            max-width: 60%;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}

        .card-row:last-child {{
            margin-bottom: 0;
        }}

        /* Point indicator */
        #point-indicator {{
            position: absolute;
            bottom: 20px;
            left: 20px;
            background: rgba(20, 20, 40, 0.8);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 12px;
            color: rgba(200, 200, 220, 0.9);
            backdrop-filter: blur(10px);
        }}

        /* Legend */
        #legend {{
            position: absolute;
            top: 20px;
            right: 20px;
            background: rgba(20, 20, 40, 0.8);
            padding: 16px;
            border-radius: 8px;
            backdrop-filter: blur(10px);
        }}

        .legend-title {{
            color: rgba(220, 220, 255, 0.9);
            font-size: 14px;
            font-weight: 600;
            margin-bottom: 12px;
        }}

        .legend-item {{
            display: flex;
            align-items: center;
            margin-bottom: 8px;
            font-size: 12px;
            color: rgba(180, 180, 200, 0.9);
        }}

        .legend-color {{
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
        }}

        /* Controls hint */
        #controls-hint {{
            position: absolute;
            bottom: 20px;
            right: 20px;
            background: rgba(20, 20, 40, 0.8);
            padding: 8px 16px;
            border-radius: 8px;
            font-size: 11px;
            color: rgba(150, 150, 180, 0.8);
            backdrop-filter: blur(10px);
        }}
    </style>
</head>
<body>
    <div id="canvas-container">
        <canvas id="canvas"></canvas>

        <div id="hover-card">
            <div class="card">
                <img class="card-image" id="card-image" src="" alt="">
                <div class="card-content">
                    <div class="card-row">
                        <span class="card-label">id</span>
                        <span class="card-value" id="card-id"></span>
                    </div>
                    <div class="card-row">
                        <span class="card-label">file_name</span>
                        <span class="card-value" id="card-filename"></span>
                    </div>
                    <div class="card-row">
                        <span class="card-label">name</span>
                        <span class="card-value" id="card-name"></span>
                    </div>
                    <div class="card-row">
                        <span class="card-label">category</span>
                        <span class="card-value" id="card-category"></span>
                    </div>
                </div>
            </div>
        </div>

        <div id="legend">
            <div class="legend-title">Categories</div>
            <div id="legend-items"></div>
        </div>

        <div id="point-indicator">
            <span id="point-count">0</span> vectors
        </div>

        <div id="controls-hint">
            Drag to rotate \u2022 Scroll to zoom
        </div>
    </div>

    <script type="importmap">
    {{
        "imports": {{
            "three": "https://unpkg.com/three@0.160.0/build/three.module.js",
            "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"
        }}
    }}
    </script>

    <script type="module">
        import * as THREE from 'three';
        import {{ OrbitControls }} from 'three/addons/controls/OrbitControls.js';

        // Point data embedded at build time
        const pointsData = {points_json};

        // Category colors
        const categoryColors = {{}};
        pointsData.forEach(p => {{
            if (!categoryColors[p.category]) {{
                categoryColors[p.category] = p.color;
            }}
        }});

        // Build legend
        const legendItems = document.getElementById('legend-items');
        Object.entries(categoryColors).forEach(([category, color]) => {{
            const item = document.createElement('div');
            item.className = 'legend-item';
            item.innerHTML = `<div class="legend-color" style="background: ${{color}}"></div>${{category}}`;
            legendItems.appendChild(item);
        }});

        // Update point count
        document.getElementById('point-count').textContent = pointsData.length;

        // Three.js setup
        const container = document.getElementById('canvas-container');
        const canvas = document.getElementById('canvas');

        const scene = new THREE.Scene();
        const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(8, 6, 8);

        const renderer = new THREE.WebGLRenderer({{
            canvas: canvas,
            antialias: true,
            alpha: true
        }});
        renderer.setSize(window.innerWidth, window.innerHeight);
        renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));

        // Orbit controls
        const controls = new OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.dampingFactor = 0.05;
        controls.autoRotate = true;
        controls.autoRotateSpeed = 0.5;

        // Create points
        const geometry = new THREE.BufferGeometry();
        const positions = new Float32Array(pointsData.length * 3);
        const colors = new Float32Array(pointsData.length * 3);
        const sizes = new Float32Array(pointsData.length);

        pointsData.forEach((point, i) => {{
            positions[i * 3] = point.x;
            positions[i * 3 + 1] = point.y;
            positions[i * 3 + 2] = point.z;

            const color = new THREE.Color(point.color);
            colors[i * 3] = color.r;
            colors[i * 3 + 1] = color.g;
            colors[i * 3 + 2] = color.b;

            sizes[i] = 0.4;
        }});

        geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
        geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
        geometry.setAttribute('size', new THREE.BufferAttribute(sizes, 1));

        // Custom shader for glowing points
        const vertexShader = `
            attribute float size;
            varying vec3 vColor;
            void main() {{
                vColor = color;
                vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
                gl_PointSize = size * (500.0 / -mvPosition.z);
                gl_Position = projectionMatrix * mvPosition;
            }}
        `;

        const fragmentShader = `
            varying vec3 vColor;
            void main() {{
                float dist = length(gl_PointCoord - vec2(0.5));
                if (dist > 0.5) discard;

                float alpha = 1.0 - smoothstep(0.3, 0.5, dist);
                float glow = exp(-dist * 4.0) * 0.5;

                vec3 finalColor = vColor + glow;
                gl_FragColor = vec4(finalColor, alpha);
            }}
        `;

        const material = new THREE.ShaderMaterial({{
            uniforms: {{}},
            vertexShader: vertexShader,
            fragmentShader: fragmentShader,
            transparent: true,
            vertexColors: true,
            depthWrite: false,
            blending: THREE.AdditiveBlending
        }});

        const points = new THREE.Points(geometry, material);
        scene.add(points);

        // Add subtle grid/axes for depth perception
        const gridHelper = new THREE.GridHelper(10, 20, 0x222244, 0x111133);
        gridHelper.position.y = -3;
        scene.add(gridHelper);

        // Raycaster for hover detection
        const raycaster = new THREE.Raycaster();
        raycaster.params.Points.threshold = 0.2;
        const mouse = new THREE.Vector2();

        // Hover card elements
        const hoverCard = document.getElementById('hover-card');
        const cardImage = document.getElementById('card-image');
        const cardId = document.getElementById('card-id');
        const cardFilename = document.getElementById('card-filename');
        const cardName = document.getElementById('card-name');
        const cardCategory = document.getElementById('card-category');

        let hoveredPoint = null;

        function onMouseMove(event) {{
            mouse.x = (event.clientX / window.innerWidth) * 2 - 1;
            mouse.y = -(event.clientY / window.innerHeight) * 2 + 1;

            raycaster.setFromCamera(mouse, camera);
            const intersects = raycaster.intersectObject(points);

            if (intersects.length > 0) {{
                const index = intersects[0].index;
                const pointData = pointsData[index];

                if (hoveredPoint !== index) {{
                    hoveredPoint = index;

                    // Update card content
                    cardImage.src = pointData.image_url;
                    cardId.textContent = pointData.id;
                    cardFilename.textContent = pointData.file_name;
                    cardName.textContent = pointData.name;
                    cardCategory.textContent = pointData.category;

                    // Highlight point (increase size)
                    const sizes = geometry.attributes.size.array;
                    sizes.fill(0.4);
                    sizes[index] = 0.65;
                    geometry.attributes.size.needsUpdate = true;
                }}

                // Position card near cursor
                const cardX = Math.min(event.clientX + 20, window.innerWidth - 300);
                const cardY = Math.min(event.clientY - 100, window.innerHeight - 250);
                hoverCard.style.left = cardX + 'px';
                hoverCard.style.top = Math.max(10, cardY) + 'px';
                hoverCard.style.opacity = '1';

                // Stop auto-rotate on hover
                controls.autoRotate = false;
            }} else {{
                if (hoveredPoint !== null) {{
                    // Reset point sizes
                    const sizes = geometry.attributes.size.array;
                    sizes.fill(0.4);
                    geometry.attributes.size.needsUpdate = true;
                    hoveredPoint = null;
                }}
                hoverCard.style.opacity = '0';

                // Resume auto-rotate
                controls.autoRotate = true;
            }}
        }}

        window.addEventListener('mousemove', onMouseMove);

        // Handle resize
        function onResize() {{
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        }}
        window.addEventListener('resize', onResize);

        // Animation loop
        function animate() {{
            requestAnimationFrame(animate);
            controls.update();
            renderer.render(scene, camera);
        }}
        animate();
    </script>
</body>
</html>
'''


if __name__ == "__main__":
    import sys

    s3_url = sys.argv[1] if len(sys.argv) > 1 else None
    build_visualization(s3_url)
