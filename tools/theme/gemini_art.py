#!/usr/bin/env python3
"""Make theme art with Gemini. See docs/theme/THEME.md.

    python tools/theme/gemini_art.py scene "a foundry hall with a great furnace" out.jpg
    python tools/theme/gemini_art.py icon "an alchemist's satchel" out.jpg --lite

The key comes from GEMINI_API_KEY (on Windows also the user environment in the registry).
It is never printed. Gemini use is capped at $10 for the whole project: log each batch
in project memory.
"""
import argparse, base64, json, os, sys, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STYLE = ("Highly detailed pixel art, Roman alchemical architecture fused with arcane futurism, deep violet and "
         "amethyst palette with antique gold accents, dark moody lighting, original designs and symbols only, "
         "no text, no letters, no logos, no watermark. ")
KINDS = {
    # name: (aspect ratio, framing)
    "scene": ("16:9", "One continuous seamless wide scene, no panels, no borders, no split. "),
    "quest": ("4:3", "Quest book background: low contrast, dim and calm across the middle where icons and lines "
                     "sit, detail kept to the edges, no characters in the middle. "),
    "icon": ("1:1", "A single object centred on a pure black background, bold readable silhouette, symmetrical "
                    "where natural. "),
    "hub": ("16:9", "Isometric concept of a Minecraft build made of clearly readable cubic blocks, no characters. "),
}


def api_key():
    key = os.environ.get("GEMINI_API_KEY")
    if not key and os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as env:
            key = winreg.QueryValueEx(env, "GEMINI_API_KEY")[0]
    if not key:
        sys.exit("GEMINI_API_KEY is not set")
    return key.strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=KINDS)
    ap.add_argument("subject")
    ap.add_argument("out", type=Path)
    ap.add_argument("--lite", action="store_true", help="cheaper model for icons and drafts")
    ap.add_argument("--ref", type=Path, help="style reference (default: the website hero; icons use the sigil)")
    args = ap.parse_args()

    ratio, framing = KINDS[args.kind]
    ref = args.ref or ROOT / "docs/theme/reference" / ("sigil.jpeg" if args.kind == "icon" else "hero.jpeg")
    model = "gemini-3.1-flash-lite-image" if args.lite else "gemini-3-pro-image"
    image_config = {"aspectRatio": ratio}
    if not args.lite:
        image_config["imageSize"] = "2K"
    prompt = (STYLE + framing + "Match the style, palette and lighting of the attached reference image, "
              "but draw a new composition. Subject: " + args.subject)
    body = {
        "contents": [{"parts": [
            {"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(ref.read_bytes()).decode()}},
            {"text": prompt}]}],
        "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": image_config},
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(body).encode(),
        headers={"x-goog-api-key": api_key(), "Content-Type": "application/json"})
    try:
        reply = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:600]}")

    parts = [p for p in reply["candidates"][0].get("content", {}).get("parts", [])
             if "inlineData" in p and not p.get("thought")]
    if not parts:
        sys.exit(f"no image: {reply['candidates'][0].get('finishReason')}")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(base64.b64decode(parts[-1]["inlineData"]["data"]))
    use = reply.get("usageMetadata", {})
    in_rate, image_rate, text_rate = (0.25, 30, 1.5) if args.lite else (2, 120, 12)
    out = use.get("candidatesTokenCount", 0)
    image = min(out, 1120)
    cost = (use.get("promptTokenCount", 0) * in_rate + image * image_rate
            + (out - image + use.get("thoughtsTokenCount", 0)) * text_rate) / 1e6
    print(f"{args.out}  (about ${cost:.3f})")


if __name__ == "__main__":
    main()
