#!/usr/bin/env python3
"""
Generate missing headshots for engrams using ComfyUI API.

This script uses portrait prompts from foundry output artifacts (03-portrait-prompt.md).
The foundry pipeline generates these via the portrait-skill (Nadia Okonkwo).

Requirements:
- ComfyUI running: ~/AI/ComfyUI/venv/bin/python main.py --listen 0.0.0.0 --port 8188
- Pillow: pip install pillow

Usage:
    ./generate-headshots.py                    # Generate all missing headshots
    ./generate-headshots.py --dry-run          # Preview what would be generated
    ./generate-headshots.py --single "name"    # Generate for specific engram
    ./generate-headshots.py --list-missing     # List engrams needing descriptions

Variant generation (recommended workflow):
    ./generate-headshots.py --variants 4       # Generate 4 variants per engram
    # Files saved as: [slug]-headshot-1.png, [slug]-headshot-2.png, etc.
    # Pick best variant and rename to [slug]-headshot.png

Options:
    --variants N     Number of variants per engram (default: 1)
    --seed-mode      hash = reproducible seeds, random = new seeds (default: hash)
    --model NAME     Checkpoint filename (default: juggernautXL_v8Rundiffusion.safetensors)
    --gen-size N     Generation size, square (default: 1024)
    --out-size N     Output size after downscale (default: 512)
    --steps N        Sampling steps (auto: 32 for Pony, 25 otherwise)
    --cfg N          CFG scale (auto: 5.5 for Pony, 7.0 otherwise)
    --sampler NAME   Sampler name (auto: euler for Pony, euler_ancestral otherwise)
    --scheduler NAME Scheduler type (auto: simple for Pony, normal otherwise)
    --verbose, -v    Enable debug output for troubleshooting silent failures

Model-specific behaviour:
    When model name contains "pony", the script automatically:
    - Sets CFG=5.5, steps=32, sampler=euler, scheduler=simple
    - Uses expanded negative prompt to counter beauty/background drift
    - Appends background lock phrase to positive prompt

Example - 4 variants at 1024, downscaled to 512:
    ./generate-headshots.py --variants 4 --seed-mode hash --gen-size 1024 --out-size 512

Example - single engram, 3 variants:
    ./generate-headshots.py --single "adrian" --variants 3
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

# Configure logging - level set by --verbose flag
logger = logging.getLogger(__name__)

# Global verbose flag
VERBOSE = False


def setup_logging(verbose: bool = False) -> None:
    """Configure logging based on verbose flag."""
    global VERBOSE
    VERBOSE = verbose
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(levelname)s: %(message)s'
    )


# ComfyUI paths and startup configuration
COMFYUI_DIR = Path.home() / "AI" / "ComfyUI"
COMFYUI_VENV_PYTHON = COMFYUI_DIR / "venv" / "bin" / "python"
COMFYUI_MAIN = COMFYUI_DIR / "main.py"
COMFYUI_STARTUP_TIMEOUT = 120  # seconds to wait for ComfyUI to start


def is_comfyui_running(url: str) -> bool:
    """Check if ComfyUI is running and responsive."""
    try:
        with urllib.request.urlopen(f"{url}/system_stats", timeout=5) as resp:
            return resp.status == 200
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError):
        return False


def kill_comfyui_on_port(port: int) -> None:
    """Kill any process using the specified port."""
    try:
        result = subprocess.run(
            ["lsof", "-ti", f":{port}"],
            capture_output=True, text=True, timeout=10
        )
        if result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            for pid in pids:
                if pid:
                    subprocess.run(["kill", "-9", pid], timeout=5)
                    logger.debug("Killed process %s on port %d", pid, port)
            time.sleep(2)  # Wait for processes to die
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as e:
        logger.debug("Could not kill processes on port %d: %s", port, e)


def start_comfyui(url: str) -> bool:
    """Start ComfyUI if not running.

    Returns:
        True if ComfyUI is running (was already running or started successfully)
        False if failed to start
    """
    # Check if already running
    if is_comfyui_running(url):
        return True

    # Verify ComfyUI installation
    if not COMFYUI_VENV_PYTHON.exists():
        logger.error("ComfyUI venv not found at %s", COMFYUI_VENV_PYTHON)
        return False
    if not COMFYUI_MAIN.exists():
        logger.error("ComfyUI main.py not found at %s", COMFYUI_MAIN)
        return False

    # Parse port from URL
    from urllib.parse import urlparse
    parsed = urlparse(url)
    port = parsed.port or 8188

    # Kill any stale processes on the port
    logger.info("Clearing port %d...", port)
    kill_comfyui_on_port(port)

    # Start ComfyUI
    logger.info("Starting ComfyUI...")
    log_file = COMFYUI_DIR / "comfyui-output.log"

    try:
        with open(log_file, 'w') as f:
            subprocess.Popen(
                [str(COMFYUI_VENV_PYTHON), str(COMFYUI_MAIN),
                 "--listen", "0.0.0.0", "--port", str(port), "--lowvram"],
                cwd=str(COMFYUI_DIR),
                stdout=f,
                stderr=subprocess.STDOUT,
                start_new_session=True  # Detach from parent process
            )
    except (OSError, subprocess.SubprocessError) as e:
        logger.error("Failed to start ComfyUI: %s", e)
        return False

    # Wait for ComfyUI to be ready
    logger.info("Waiting for ComfyUI to be ready (up to %ds)...", COMFYUI_STARTUP_TIMEOUT)
    start_time = time.time()

    while time.time() - start_time < COMFYUI_STARTUP_TIMEOUT:
        if is_comfyui_running(url):
            elapsed = int(time.time() - start_time)
            logger.info("ComfyUI ready after %ds", elapsed)
            return True
        time.sleep(2)

    logger.error("ComfyUI failed to start within %ds", COMFYUI_STARTUP_TIMEOUT)
    logger.error("Check logs at: %s", log_file)
    return False


def ensure_comfyui_running(url: str) -> bool:
    """Ensure ComfyUI is running, starting it if necessary.

    Returns:
        True if ComfyUI is running
        False if could not be started
    """
    if is_comfyui_running(url):
        return True

    logger.warning("ComfyUI not running at %s", url)
    return start_comfyui(url)


# Configuration from environment
COMFYUI_URL = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188")
COMFYUI_TIMEOUT = int(os.environ.get("COMFYUI_TIMEOUT", "300"))
CLIP_TOKEN_LIMIT = 600  # CLIP model token limit for prompts

SCRIPT_DIR = Path(__file__).parent
LIBRARY_DIR = SCRIPT_DIR.parent / "library" / "engrams"
FOUNDRY_OUTPUT_DIR = SCRIPT_DIR.parent / "foundry" / "output"

# Trimmed negative - identity belongs in positive only, negatives for failure modes
NEGATIVE_PROMPT = (
    "cartoon, anime, illustration, painting, sketch, cgi, 3d render, "
    "low quality, blurry, watermark, text, logo, "
    "multiple people, group, couple, family, "
    "outdoor setting, environmental portrait, "
    "black and white, monochrome, sepia, "
    "white background, cream background, beige background, high key background, gradient background, "
    "pink skin, flushed skin, sunburn, "
    "tie, necktie, bowtie, buttoned collar, turtleneck, "
    "beauty lighting, glamour, ring light, rim light, hair light, "
    "cinematic colour grading, teal and orange, "
    "skin smoothing, airbrushed, retouched, "
    "smile, friendly expression"
)

PORTRAIT_SUFFIX = (
    "medium close-up portrait, upper torso visible to mid sternum, "
    "both shoulders fully in frame, both lapels visible, "
    "neutral studio lighting, matte solid mid-grey background, "
    "natural skin texture, visible pores, sharp focus on eyes, colour photograph"
)

# Base Pony negative - trimmed, identity belongs in positive only
PONY_NEGATIVE_BASE = (
    "cartoon, anime, illustration, painting, sketch, cgi, 3d render, "
    "low quality, blurry, watermark, text, logo, "
    "multiple people, group, couple, family, "
    "outdoor setting, environmental portrait, lifestyle photography, "
    "sweater, knitwear, cable knit, cardigan, jumper, "
    "black and white, monochrome, sepia, "
    "white background, cream background, beige background, high key background, gradient background, "
    "pink skin, flushed skin, sunburn, "
    "tie, necktie, bowtie, buttoned collar, turtleneck, "
    "beauty lighting, glamour, ring light, rim light, hair light, "
    "cinematic colour grading, teal and orange, "
    "skin smoothing, airbrushed, retouched, "
    "smile, friendly expression"
)

# Pony background lock - appended to positive prompt to fight background drift
PONY_BACKGROUND_LOCK = (
    " Background is a uniform matte mid-grey seamless paper, no gradient, no texture, no wall."
)

# Model-specific defaults
MODEL_DEFAULTS = {
    "pony": {"cfg": 5.5, "steps": 32, "sampler": "euler", "scheduler": "simple"},
    "default": {"cfg": 7.0, "steps": 25, "sampler": "euler_ancestral", "scheduler": "normal"},
}


def build_subject_exclusions(prompt: str) -> str:
    """
    Build subject-specific negative prompt additions for failure modes only.
    Identity belongs in positive prompt - negatives are for preventing drift.
    """
    prompt_lower = prompt.lower()
    exclusions = []

    # Hair failure modes only - prevent common drift
    if "full hair" in prompt_lower or "intact hairline" in prompt_lower:
        exclusions.extend(["bald", "balding", "receding hairline", "thinning hair"])

    # Facial hair failure modes only
    if "clean-shaven" in prompt_lower or "clean shaven" in prompt_lower:
        exclusions.extend(["beard", "stubble", "moustache"])

    return ", ".join(exclusions) if exclusions else ""


def is_pony_model(model_name: str) -> bool:
    """Check if model is a Pony variant."""
    return "pony" in (model_name or "").lower()


def get_model_defaults(model_name: str) -> dict:
    """Get generation defaults for a model."""
    if is_pony_model(model_name):
        return MODEL_DEFAULTS["pony"]
    return MODEL_DEFAULTS["default"]


def deterministic_seed(slug: str, variant_index: int) -> int:
    """
    Deterministic 32-bit seed from slug + variant index.
    Stable across runs and machines.
    """
    h = hashlib.sha256(f"{slug}:{variant_index}".encode()).digest()
    return int.from_bytes(h[:4], "big")


def downscale_to_square(src_path: Path, dst_path: Path, out_size: int) -> None:
    """Downscale image to square output size using Lanczos resampling."""
    with Image.open(src_path) as im:
        im = im.convert("RGB")
        im = im.resize((out_size, out_size), resample=Image.LANCZOS)
        im.save(dst_path, format="PNG", optimize=True)


def get_expected_headshot_name(slug: str) -> str:
    """Return expected headshot filename base (slug-based naming)."""
    # Headshots use slug-based naming: [slug]-headshot.png
    return slug


def load_prompt_from_artifact(slug: str) -> str | None:
    """Load portrait prompt from foundry output artifact.

    Reads from foundry/output/[slug]/artifacts/03-portrait-prompt.md
    and extracts the positive prompt from the markdown.

    Returns:
        The positive prompt string, or None if not found
    """
    artifact_path = FOUNDRY_OUTPUT_DIR / slug / "artifacts" / "03-portrait-prompt.md"

    if not artifact_path.exists():
        return None

    try:
        content = artifact_path.read_text()

        # Extract positive prompt from markdown
        # Format: ### Positive Prompt\n\n```\nprompt here\n```
        match = re.search(
            r'###\s*Positive Prompt\s*\n+```\n?(.*?)\n?```',
            content,
            re.DOTALL | re.IGNORECASE
        )

        if match:
            prompt = match.group(1).strip()
            # Clean up any trailing whitespace per line
            lines = [line.strip() for line in prompt.split('\n')]
            return ' '.join(line for line in lines if line)

        # Fallback: try to find any code block after "Positive Prompt"
        match = re.search(
            r'Positive Prompt.*?```([^`]+)```',
            content,
            re.DOTALL | re.IGNORECASE
        )
        if match:
            prompt = match.group(1).strip()
            lines = [line.strip() for line in prompt.split('\n')]
            return ' '.join(line for line in lines if line)

    except OSError as e:
        logger.warning("Could not read artifact %s: %s", artifact_path, e)

    return None


def has_portrait_artifact(slug: str) -> bool:
    """Check if a portrait prompt artifact exists for this slug."""
    artifact_path = FOUNDRY_OUTPUT_DIR / slug / "artifacts" / "03-portrait-prompt.md"
    return artifact_path.exists()


def build_fallback_prompt(engram: dict) -> str:
    """Build a generic prompt when no self-description is available."""
    ib = engram.get("identity_and_background", {})

    # Gender
    pronouns = (engram.get("pronouns") or ib.get("pronouns") or "").lower()
    sex = engram.get("sex", "")
    if not sex:
        if "she" in pronouns or "her" in pronouns:
            gender = "woman"
        elif "he" in pronouns or "him" in pronouns:
            gender = "man"
        else:
            gender = "person"
    else:
        gender = "woman" if sex == "F" else "man" if sex == "M" else "person"

    # Age
    age = ib.get("age")
    if age:
        if isinstance(age, str):
            match = re.search(r"\d+", age)
            age = int(match.group()) if match else 40
        age_desc = f"{age} year old {gender}"
    else:
        age_desc = f"middle-aged {gender}"

    # Appearance
    appearance = ib.get("appearance", "")
    if appearance:
        description = appearance
    else:
        role = engram.get("short_role") or ib.get("role", "")
        description = f"professional {role}" if role else f"professional {gender}"

    # Nationality
    nationality = ib.get("nationality", "European").strip()

    return f"colour photograph, photorealistic editorial portrait, {description}, {age_desc}, {nationality} ethnicity, professional attire, {PORTRAIT_SUFFIX}"


def is_structured_prompt(description: str) -> bool:
    """Check if description is already a fully structured prompt."""
    # Structured prompts start with medium anchor
    first_line = description.strip().split('\n')[0].lower()
    return first_line.startswith('colour') or first_line.startswith('color')


def build_prompt_from_description(description: str, engram: dict) -> str:
    """Build a ComfyUI prompt from an engram's self-description."""
    # If already a structured prompt, use as-is (preserve newlines as spaces)
    if is_structured_prompt(description):
        # Join lines with spaces, preserving structure
        lines = description.strip().split('\n')
        clean_lines = []
        for line in lines:
            line = line.strip()
            if line and not line.startswith('agentId:'):
                clean_lines.append(line)
        return ' '.join(clean_lines)

    # Legacy: Add standard headshot qualifiers to unstructured descriptions
    prefix = "colour photograph, photorealistic editorial portrait, "
    suffix = ", " + PORTRAIT_SUFFIX

    # Clean up the description - extract key visual elements
    # Remove any meta-commentary and keep the visual description
    lines = description.strip().split('\n')
    visual_parts = []

    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Skip lines that are clearly meta-commentary
        if line.startswith('The overall impression') or line.startswith('agentId:'):
            continue
        # Convert markdown-style headers to plain text
        line = re.sub(r'^#+\s*', '', line)
        line = re.sub(r'\*\*([^*]+)\*\*', r'\1', line)
        line = re.sub(r'\*([^*]+)\*', r'\1', line)
        visual_parts.append(line)

    clean_description = ' '.join(visual_parts)

    # Truncate if too long (CLIP has token limits)
    if len(clean_description) > CLIP_TOKEN_LIMIT:
        clean_description = clean_description[:CLIP_TOKEN_LIMIT] + "..."

    return prefix + clean_description + suffix


def build_workflow(prompt: str, negative_prompt: str, seed: int, ckpt_name: str, width: int, height: int,
                   steps: int = 25, cfg: float = 7.0, sampler_name: str = "euler_ancestral", scheduler: str = "normal",
                   lora_name: str = None, lora_weight: float = 0.3) -> dict:
    """Build a ComfyUI workflow for text-to-image generation with optional LoRA."""

    # Determine model and clip source based on whether LoRA is used
    if lora_name:
        model_source = ["10", 0]  # LoraLoader output
        clip_source = ["10", 1]   # LoraLoader output
    else:
        model_source = ["4", 0]   # Checkpoint output
        clip_source = ["4", 1]    # Checkpoint output

    workflow = {
        "3": {
            "inputs": {
                "seed": seed,
                "steps": steps,
                "cfg": cfg,
                "sampler_name": sampler_name,
                "scheduler": scheduler,
                "denoise": 1.0,
                "model": model_source,
                "positive": ["6", 0],
                "negative": ["7", 0],
                "latent_image": ["5", 0],
            },
            "class_type": "KSampler"
        },
        "4": {
            "inputs": {"ckpt_name": ckpt_name},
            "class_type": "CheckpointLoaderSimple"
        },
        "5": {
            "inputs": {"width": width, "height": height, "batch_size": 1},
            "class_type": "EmptyLatentImage"
        },
        "6": {
            "inputs": {"text": prompt, "clip": clip_source},
            "class_type": "CLIPTextEncode"
        },
        "7": {
            "inputs": {"text": negative_prompt, "clip": clip_source},
            "class_type": "CLIPTextEncode"
        },
        "8": {
            "inputs": {"samples": ["3", 0], "vae": ["4", 2]},
            "class_type": "VAEDecode"
        },
        "9": {
            "inputs": {"filename_prefix": "headshot", "images": ["8", 0]},
            "class_type": "SaveImage"
        }
    }

    # Add LoRA loader if specified
    if lora_name:
        workflow["10"] = {
            "inputs": {
                "lora_name": lora_name,
                "strength_model": lora_weight,
                "strength_clip": lora_weight,
                "model": ["4", 0],
                "clip": ["4", 1]
            },
            "class_type": "LoraLoader"
        }

    return workflow


def queue_prompt(workflow: dict) -> str | None:
    """Queue a workflow in ComfyUI and return the prompt_id.

    Args:
        workflow: ComfyUI workflow dict

    Returns:
        Prompt ID string or None on failure
    """
    data = json.dumps({"prompt": workflow}).encode('utf-8')
    req = urllib.request.Request(
        f"{COMFYUI_URL}/prompt", data=data,
        headers={'Content-Type': 'application/json'}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode('utf-8')).get('prompt_id')
    except urllib.error.HTTPError as e:
        logger.error("ComfyUI HTTP error: %s", e)
        return None
    except urllib.error.URLError as e:
        logger.error("ComfyUI connection error: %s", e.reason)
        return None
    except TimeoutError:
        logger.error("ComfyUI request timed out")
        return None


def wait_for_completion(prompt_id: str, timeout: int | None = None) -> dict | None:
    """Wait for a prompt to complete.

    Args:
        prompt_id: ComfyUI prompt ID to wait for
        timeout: Timeout in seconds (defaults to COMFYUI_TIMEOUT)

    Returns:
        Prompt result dict or None on timeout/error
    """
    if timeout is None:
        timeout = COMFYUI_TIMEOUT

    start = time.time()
    poll_errors = 0
    max_poll_errors = 5  # Give up after 5 consecutive errors

    while time.time() - start < timeout:
        elapsed = int(time.time() - start)
        try:
            with urllib.request.urlopen(f"{COMFYUI_URL}/history/{prompt_id}", timeout=10) as resp:
                history = json.loads(resp.read().decode('utf-8'))
                if prompt_id in history:
                    result = history[prompt_id]
                    # Check for execution errors in the result
                    if 'status' in result and result['status'].get('status_str') == 'error':
                        error_msg = result['status'].get('messages', [])
                        logger.error("ComfyUI execution error: %s", error_msg)
                        if VERBOSE:
                            logger.debug("Full error result: %s", json.dumps(result, indent=2))
                        return None
                    poll_errors = 0  # Reset on success
                    return result
        except urllib.error.HTTPError as e:
            poll_errors += 1
            logger.debug("Poll HTTP error (%ds): %s", elapsed, e)
        except urllib.error.URLError as e:
            poll_errors += 1
            logger.debug("Poll connection error (%ds): %s", elapsed, e.reason)
        except json.JSONDecodeError as e:
            poll_errors += 1
            logger.warning("Poll JSON decode error (%ds): %s", elapsed, e)
        except (OSError, TimeoutError) as e:
            poll_errors += 1
            logger.debug("Poll error (%ds): %s", elapsed, e)

        if poll_errors >= max_poll_errors:
            logger.error("Too many consecutive poll errors (%d), giving up", poll_errors)
            return None

        time.sleep(2)

    logger.warning("Prompt %s timed out after %d seconds", prompt_id[:8], timeout)
    return None


def download_image(filename: str, subfolder: str, output_path: Path) -> bool:
    """Download a generated image from ComfyUI.

    Args:
        filename: Image filename in ComfyUI output
        subfolder: Subfolder in ComfyUI output
        output_path: Local path to save the image

    Returns:
        True on success, False on failure
    """
    try:
        params = urllib.parse.urlencode({
            'filename': filename, 'subfolder': subfolder, 'type': 'output'
        })
        with urllib.request.urlopen(f"{COMFYUI_URL}/view?{params}", timeout=30) as resp:
            output_path.write_bytes(resp.read())
            return True
    except urllib.error.HTTPError as e:
        logger.error("HTTP error downloading %s: %s", filename, e)
        return False
    except urllib.error.URLError as e:
        logger.error("Connection error downloading %s: %s", filename, e.reason)
        return False
    except (OSError, TimeoutError) as e:
        logger.error("Error downloading %s: %s", filename, e)
        return False


def generate_image(prompt: str, negative: str, output_path: Path, seed: int, ckpt_name: str,
                   gen_size: int, out_size: int, steps: int, cfg: float, sampler: str, scheduler: str,
                   lora_name: str = None, lora_weight: float = 0.3) -> bool:
    """
    Generate at gen_size x gen_size, then downscale to out_size x out_size and save to output_path.
    """
    workflow = build_workflow(
        prompt=prompt,
        negative_prompt=negative,
        seed=seed,
        ckpt_name=ckpt_name,
        width=gen_size,
        height=gen_size,
        steps=steps,
        cfg=cfg,
        sampler_name=sampler,
        scheduler=scheduler,
        lora_name=lora_name,
        lora_weight=lora_weight
    )

    prompt_id = queue_prompt(workflow)
    if not prompt_id:
        logger.error("  Failed to queue prompt (ComfyUI rejected workflow)")
        if VERBOSE:
            logger.debug("  Workflow: %s", json.dumps(workflow, indent=2)[:500])
        return False

    print(f"  Queued: {prompt_id[:8]}... seed={seed}")
    result = wait_for_completion(prompt_id)
    if not result:
        print("  Failed: generation timed out or errored")
        return False

    # Save temp image first (full gen-size)
    tmp_path = output_path.with_suffix(".gen.png")

    # Check if we have any outputs at all
    outputs = result.get('outputs', {})
    if not outputs:
        logger.error("  No output image: ComfyUI returned empty outputs")
        if VERBOSE:
            logger.debug("  Full result: %s", json.dumps(result, indent=2))
        return False

    for _node_id, node_output in outputs.items():
        if 'images' in node_output:
            for image in node_output['images']:
                if download_image(image['filename'], image.get('subfolder', ''), tmp_path):
                    downscale_to_square(tmp_path, output_path, out_size)
                    try:
                        tmp_path.unlink(missing_ok=True)
                    except TypeError:
                        # Python < 3.8 compatibility
                        if tmp_path.exists():
                            tmp_path.unlink()
                    return True
                else:
                    logger.error("  Failed to download image: %s", image.get('filename', 'unknown'))

    # If we get here, outputs existed but no images found
    logger.error("  No output image: outputs exist but no 'images' key found")
    if VERBOSE:
        logger.debug("  Output nodes: %s", list(outputs.keys()))
        for node_id, node_output in outputs.items():
            logger.debug("  Node %s keys: %s", node_id, list(node_output.keys()))
    return False


def find_missing_headshots() -> list:
    """Find all engrams missing headshots."""
    missing = []

    for classification in ["fictional", "real"]:
        class_dir = LIBRARY_DIR / classification
        if not class_dir.exists():
            continue

        for folder in class_dir.iterdir():
            if not folder.is_dir():
                continue

            engram_files = list(folder.glob("*.engram"))
            if not engram_files:
                continue

            engram_file = engram_files[0]
            try:
                with open(engram_file) as f:
                    engram = json.load(f)
            except (json.JSONDecodeError, OSError):
                continue

            name = engram.get("identity_and_background", {}).get("name", "")
            if not name:
                continue

            # Use slug-based naming (slug = folder name)
            slug = engram.get("slug", folder.name)
            expected_base = get_expected_headshot_name(slug)

            has_headshot = any(
                (folder / f"{expected_base}-headshot.{ext}").exists()
                for ext in ["png", "jpg", "jpeg"]
            )

            if not has_headshot:
                missing.append({
                    "folder": folder,
                    "classification": classification,
                    "engram_file": engram_file,
                    "engram": engram,
                    "name": name,
                    "slug": slug,
                    "expected_base": expected_base
                })

    return missing


def main() -> None:
    """Main entry point for headshot generation."""
    global COMFYUI_URL
    parser = argparse.ArgumentParser(description="Generate headshots using ComfyUI")
    parser.add_argument("--dry-run", action="store_true", help="Preview without generating")
    parser.add_argument("--single", type=str, help="Generate for specific engram")
    parser.add_argument("--url", type=str, default=None,
                       help=f"ComfyUI URL (default: $COMFYUI_URL or {COMFYUI_URL})")
    parser.add_argument("--list-missing", action="store_true", help="List engrams needing portrait prompts")
    parser.add_argument("--variants", type=int, default=1, help="Number of variants to generate per engram")
    parser.add_argument("--seed-mode", choices=["hash", "random"], default="hash", help="Seed mode: hash for reproducible, random for new seeds")
    parser.add_argument("--model", type=str, default="juggernautXL_v8Rundiffusion.safetensors", help="Checkpoint filename in ComfyUI models/checkpoints")
    parser.add_argument("--gen-size", type=int, default=1024, help="Square generation size (width=height), e.g. 768 or 1024")
    parser.add_argument("--out-size", type=int, default=512, help="Square output size after downscaling (default 512)")
    parser.add_argument("--steps", type=int, default=None, help="Sampling steps (auto: 32 for Pony, 25 otherwise)")
    parser.add_argument("--cfg", type=float, default=None, help="CFG scale (auto: 5.5 for Pony, 7.0 otherwise)")
    parser.add_argument("--sampler", type=str, default=None, help="Sampler name (auto: euler for Pony, euler_ancestral otherwise)")
    parser.add_argument("--scheduler", type=str, default=None, help="Scheduler type (auto: simple for Pony, normal otherwise)")
    parser.add_argument("--lora", type=str, default=None, help="LoRA filename (e.g. SDXL_FILM_PHOTOGRAPHY_STYLE_V1.safetensors)")
    parser.add_argument("--lora-weight", type=float, default=0.3, help="LoRA weight (default 0.3)")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose/debug output for troubleshooting")
    args = parser.parse_args()

    # Setup logging based on verbose flag
    setup_logging(args.verbose)

    # Use CLI arg if provided, otherwise env var, otherwise default
    if args.url:
        COMFYUI_URL = args.url

    # Resolve model-specific defaults
    model_defaults = get_model_defaults(args.model)
    effective_cfg = args.cfg if args.cfg is not None else model_defaults["cfg"]
    effective_steps = args.steps if args.steps is not None else model_defaults["steps"]
    effective_sampler = args.sampler if args.sampler is not None else model_defaults["sampler"]
    effective_scheduler = args.scheduler if args.scheduler is not None else model_defaults["scheduler"]

    print("Engram Headshot Generator")
    print("=========================\n")

    missing = find_missing_headshots()

    if args.single:
        missing = [m for m in missing if args.single.lower() in m["name"].lower() or args.single in m["slug"]]

    if not missing:
        print("All engrams have headshots!")
        return

    # List missing mode
    if args.list_missing:
        print(f"Found {len(missing)} engrams missing headshots:\n")
        need_prompts = []
        for item in missing:
            slug = item["slug"]
            has_prompt = has_portrait_artifact(slug)
            status = "✓ has portrait prompt" if has_prompt else "✗ needs portrait prompt"
            print(f"  {item['name']} ({item['classification']}) - {status}")
            if not has_prompt:
                need_prompts.append(item)

        print(f"\n{len(need_prompts)} engrams need portrait prompts (run through foundry).")
        if need_prompts:
            print("\nEngram slugs needing foundry processing:")
            for item in need_prompts:
                print(f"  {item['slug']}")
        return

    print(f"Found {len(missing)} engrams missing headshots\n")

    # Dry run mode
    if args.dry_run:
        for item in missing:
            slug = item["slug"]
            has_prompt = has_portrait_artifact(slug)
            print(f"{item['name']} ({item['classification']})")
            if has_prompt:
                print("  Will use portrait prompt from foundry artifact")
            else:
                print("  Will use fallback prompt (no foundry artifact)")
        return

    # Ensure ComfyUI is running (start if needed)
    if not ensure_comfyui_running(COMFYUI_URL):
        logger.error("Could not start ComfyUI")
        sys.exit(1)

    logger.info("Connected to ComfyUI at %s", COMFYUI_URL)
    model_type = "Pony" if is_pony_model(args.model) else "Standard"
    print(f"Model: {args.model} ({model_type})")
    print(f"Settings: CFG={effective_cfg}, steps={effective_steps}, sampler={effective_sampler}, scheduler={effective_scheduler}")
    if args.lora:
        print(f"LoRA: {args.lora} @ {args.lora_weight}")
    print()

    generated = 0
    failed = 0

    for item in missing:
        name = item["name"]
        slug = item["slug"]
        folder = item["folder"]
        engram = item["engram"]
        expected_base = item["expected_base"]

        print(f"Processing: {name} ({item['classification']})")

        # Build prompt from foundry artifact or fallback
        artifact_prompt = load_prompt_from_artifact(slug)
        if artifact_prompt:
            prompt = build_prompt_from_description(artifact_prompt, engram)
            print("  Using portrait prompt from foundry artifact")
        else:
            prompt = build_fallback_prompt(engram)
            print("  Using fallback prompt (no foundry artifact)")

        # Select negative prompt and apply Pony-specific adjustments
        if is_pony_model(args.model):
            negative = PONY_NEGATIVE_BASE
            # Add background lock only for unstructured prompts (structured already has lighting/background)
            prompt_is_structured = artifact_prompt and is_structured_prompt(artifact_prompt)
            if not prompt_is_structured:
                prompt = prompt + PONY_BACKGROUND_LOCK
        else:
            negative = NEGATIVE_PROMPT

        # Add gender to negative prompt if we know it
        pronouns = (engram.get("pronouns") or engram.get("identity_and_background", {}).get("pronouns") or "").lower()
        if "she" in pronouns or "her" in pronouns:
            negative += ", male, man"
        elif "he" in pronouns or "him" in pronouns:
            negative += ", female, woman"

        # Add subject-specific exclusions based on prompt content
        subject_exclusions = build_subject_exclusions(prompt)
        if subject_exclusions:
            negative += ", " + subject_exclusions
            print(f"  Subject exclusions: {subject_exclusions}")

        # Generate variants
        for v in range(1, args.variants + 1):
            if args.variants == 1:
                variant_path = folder / f"{expected_base}-headshot.png"
            else:
                variant_path = folder / f"{expected_base}-headshot-{v}.png"

            if variant_path.exists():
                print(f"  Skipping existing: {variant_path.name}")
                continue

            if args.seed_mode == "hash":
                seed = deterministic_seed(slug, v)
            else:
                seed = int.from_bytes(os.urandom(4), "big")

            ok = generate_image(
                prompt=prompt,
                negative=negative,
                output_path=variant_path,
                seed=seed,
                ckpt_name=args.model,
                gen_size=args.gen_size,
                out_size=args.out_size,
                steps=effective_steps,
                cfg=effective_cfg,
                sampler=effective_sampler,
                scheduler=effective_scheduler,
                lora_name=args.lora,
                lora_weight=args.lora_weight
            )

            if ok:
                print(f"  Saved: {variant_path.name}")
                generated += 1
            else:
                failed += 1

    print("\n=========================")
    print(f"Generated: {generated}")
    print(f"Failed: {failed}")


if __name__ == "__main__":
    main()
