#!/usr/bin/env python3
"""Extract architectural tree sketches with transparent backgrounds,
or generate new ones via Google Gemini."""

import argparse
import os
import sys

import cv2
import numpy as np


# ---------------------------------------------------------------------------
# Background removal
# ---------------------------------------------------------------------------

def remove_background(
    image: np.ndarray,
    threshold: int = 240,
    blur_kernel: int = 5,
    min_contour_area: int = 100,
) -> np.ndarray:
    """Remove the white paper background from a tree sketch image.

    Returns a BGRA image where the paper background is transparent but white
    fill *inside* the tree contours is preserved.
    """
    # Ensure blur kernel is odd
    blur_kernel = blur_kernel | 1

    # 1. Grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # 2. Gaussian blur to reduce scanner noise
    blurred = cv2.GaussianBlur(gray, (blur_kernel, blur_kernel), 0)

    # 3. Binary threshold – ink pixels (dark) become 255, paper (light) becomes 0
    _, ink_mask = cv2.threshold(blurred, threshold, 255, cv2.THRESH_BINARY_INV)

    # 4. Morphological close to bridge small gaps in ink strokes
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    closed = cv2.morphologyEx(ink_mask, cv2.MORPH_CLOSE, kernel, iterations=2)

    # 5. Find outermost contours (tree silhouettes)
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 6. Filter tiny noise contours
    contours = [c for c in contours if cv2.contourArea(c) >= min_contour_area]

    if not contours:
        print("Warning: no contours found – output will be fully transparent.",
              file=sys.stderr)

    # 7. Filled foreground mask – preserves white fill *inside* tree shapes
    foreground_mask = np.zeros(gray.shape, dtype=np.uint8)
    cv2.drawContours(foreground_mask, contours, -1, 255, thickness=cv2.FILLED)

    # 8. Include original ink pixels that may extend beyond filled contours
    foreground_mask = cv2.bitwise_or(foreground_mask, ink_mask)

    # 9. Slight feather on the alpha edge
    alpha = cv2.GaussianBlur(foreground_mask, (3, 3), 0)

    # 10. Compose BGRA output
    b, g, r = cv2.split(image)
    bgra = cv2.merge([b, g, r, alpha])
    return bgra


# ---------------------------------------------------------------------------
# Gemini image generation
# ---------------------------------------------------------------------------

def generate_tree_image(prompt: str) -> np.ndarray:
    """Generate a tree sketch via the Google Gemini API and return a BGR image."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable is not set.",
              file=sys.stderr)
        sys.exit(1)

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        print("Error: google-genai package is not installed. "
              "Run: pip install google-genai", file=sys.stderr)
        sys.exit(1)

    client = genai.Client(api_key=api_key)

    full_prompt = (
        "Create an architectural pen-and-ink tree sketch on a pure white "
        "background. The drawing should use clean black ink lines with a "
        "hand-drawn quality, suitable for an architectural elevation or "
        f"site plan. Specific request: {prompt}"
    )

    print(f"Requesting image from Gemini …")
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash-exp",
            contents=full_prompt,
            config=types.GenerateContentConfig(
                response_modalities=["TEXT", "IMAGE"],
            ),
        )
    except Exception as exc:
        print(f"Error: Gemini API call failed: {exc}", file=sys.stderr)
        sys.exit(1)

    # Extract image bytes from the response
    image_bytes = None
    for part in response.candidates[0].content.parts:
        if part.inline_data is not None:
            image_bytes = part.inline_data.data
            break

    if image_bytes is None:
        print("Error: Gemini did not return an image.", file=sys.stderr)
        sys.exit(1)

    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if image is None:
        print("Error: failed to decode generated image.", file=sys.stderr)
        sys.exit(1)

    print(f"Received image: {image.shape[1]}x{image.shape[0]}")
    return image


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "input_image",
        nargs="?",
        default=None,
        help="Path to a student-submitted tree sketch image (extract mode)",
    )
    input_group.add_argument(
        "--generate",
        type=str,
        metavar="PROMPT",
        help="Generate a new tree sketch from a text prompt via Gemini",
    )

    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="Output PNG path (default: <input>_transparent.png or generated_tree.png)",
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=240,
        help="Grayscale threshold for background detection (0-255, default: 240)",
    )
    parser.add_argument(
        "--blur-kernel",
        type=int,
        default=5,
        help="Gaussian blur kernel size (default: 5)",
    )
    parser.add_argument(
        "--min-contour-area",
        type=int,
        default=100,
        help="Minimum contour area in pixels to keep (default: 100)",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.generate:
        # ---- Generate mode ----
        image = generate_tree_image(args.generate)
        default_output = "generated_tree.png"
    else:
        # ---- Extract mode ----
        input_path = args.input_image
        if not os.path.isfile(input_path):
            print(f"Error: input file not found: {input_path}", file=sys.stderr)
            sys.exit(1)

        image = cv2.imread(input_path, cv2.IMREAD_COLOR)
        if image is None:
            print(f"Error: could not read image: {input_path}", file=sys.stderr)
            sys.exit(1)

        base = os.path.splitext(os.path.basename(input_path))[0]
        default_output = f"{base}_transparent.png"
        print(f"Processing: {input_path} ({image.shape[1]}x{image.shape[0]})")

    # Run background removal on either the student image or the generated image
    result = remove_background(
        image,
        threshold=args.threshold,
        blur_kernel=args.blur_kernel,
        min_contour_area=args.min_contour_area,
    )

    output_path = args.output or default_output
    success = cv2.imwrite(output_path, result)
    if not success:
        print(f"Error: failed to write output to {output_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Saved: {output_path}")


if __name__ == "__main__":
    main()
