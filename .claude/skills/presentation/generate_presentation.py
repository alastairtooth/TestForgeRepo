import json
import os
import openai
from pptx import Presentation
from pptx.util import Inches
import requests
from io import BytesIO
import argparse

# --- Configuration and Constants ---

LAYOUT_MAPPING = {
    "title_photographic": 0,
    "title_illustration_2": 1,
    "title_illustration_2_alt": 2,
    "title_printer_friendly": 3,
    "title_section_header_dark": 4,
    "title_section_header_light": 5,
    "title_plain_dark_blue": 6,
    "title_plain_eco_blue": 7,
    "title_plain_yellow": 8,
    "multi_purpose": 12,
    "multi_purpose_x2": 13,
    "multi_purpose_text": 14,
    "image": 15,
    "title_only": 16,
    "divider_1": 17,
    "divider_2": 18,
    "divider_3": 19,
    "divider_4": 20,
    "divider_5": 21,
    "divider_6": 22,
    "text_plus_chart": 30,
    "quote_on_white": 31,
    "quote_on_image": 32,
    "summary": 33,
}

# --- AI and Content Generation ---

import sys

# Add project root to path to allow importing from scripts.lib
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))
from scripts.lib.config import get_openrouter_key, get_model

def generate_presentation_content(topic, config):
    """Generates presentation content using the OpenRouter API."""
    api_key = get_openrouter_key()
    if not api_key:
        raise ValueError("OpenRouter API key not found. Please set the OPENROUTER_API_KEY environment variable.")

    model_identifier = get_model("or-gemini")
    if not model_identifier:
        raise ValueError("Model 'or-gemini' not found in config.")

    content_config = config.get("content", {})
    tone = content_config.get("tone", "professional")
    style = content_config.get("style", "concise")

    prompt = f"""
    Generate the content for a PowerPoint presentation on the topic: "{topic}".
    The desired tone is {tone} and the style should be {style}.

    Please provide the output in JSON format ONLY, with the following structure:
    {{
      "title": "Presentation Title",
      "slides": [
        {{
          "title": "Slide 1 Title",
          "content": [
            "Bullet point 1",
            "Bullet point 2"
          ],
          "layout": "multi_purpose",
          "visual_prompt": "A descriptive prompt for an image on this slide"
        }},
        ...
      ]
    }}

    Ensure each slide has a title, a 'content' array of bullet points, a suggested 'layout' from the available options, and a 'visual_prompt' for generating a relevant image.
    Available layouts: {list(LAYOUT_MAPPING.keys())}
    """

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model_identifier,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            }
        )
        response.raise_for_status()
        generated_text = response.json()['choices'][0]['message']['content']
        
        # Clean up potential markdown formatting
        if generated_text.startswith("```json"):
            generated_text = generated_text[7:]
            if generated_text.endswith("```"):
                generated_text = generated_text[:-3]

        return json.loads(generated_text.strip())
    except Exception as e:
        print(f"Error generating presentation content: {e}")
        return None

import time
import urllib.parse
import urllib.request

COMFYUI_URL = "http://127.0.0.1:8188"
COMFYUI_TIMEOUT = 300
NEGATIVE_PROMPT = "blurry, low quality, watermark, text, signature"

def build_workflow_simple(prompt, negative_prompt, seed):
    """Builds a simplified ComfyUI workflow for text-to-image."""
    return {
        "3": {
            "inputs": {
                "seed": seed,
                "steps": 25,
                "cfg": 7.0,
                "sampler_name": "euler_ancestral",
                "scheduler": "normal",
                "denoise": 1.0,
                "model": ["4", 0],
                "positive": ["6", 0],
                "negative": ["7", 0],
                "latent_image": ["5", 0],
            },
            "class_type": "KSampler"
        },
        "4": {
            "inputs": {"ckpt_name": "juggernautXL_v8Rundiffusion.safetensors"},
            "class_type": "CheckpointLoaderSimple"
        },
        "5": {
            "inputs": {"width": 1024, "height": 1024, "batch_size": 1},
            "class_type": "EmptyLatentImage"
        },
        "6": {
            "inputs": {"text": prompt, "clip": ["4", 1]},
            "class_type": "CLIPTextEncode"
        },
        "7": {
            "inputs": {"text": negative_prompt, "clip": ["4", 1]},
            "class_type": "CLIPTextEncode"
        },
        "8": {
            "inputs": {"samples": ["3", 0], "vae": ["4", 2]},
            "class_type": "VAEDecode"
        },
        "9": {
            "inputs": {"filename_prefix": "ppt_image", "images": ["8", 0]},
            "class_type": "SaveImage"
        }
    }

def queue_prompt(workflow):
    """Queues a workflow in ComfyUI and returns the prompt_id."""
    data = json.dumps({"prompt": workflow}).encode('utf-8')
    req = urllib.request.Request(
        f"{COMFYUI_URL}/prompt", data=data,
        headers={'Content-Type': 'application/json'}
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.loads(response.read().decode('utf-8')).get('prompt_id')
    except Exception as e:
        print(f"Error queueing prompt: {e}")
        return None

def wait_for_completion(prompt_id):
    """Waits for a ComfyUI prompt to complete."""
    start_time = time.time()
    while time.time() - start_time < COMFYUI_TIMEOUT:
        try:
            with urllib.request.urlopen(f"{COMFYUI_URL}/history/{prompt_id}", timeout=10) as resp:
                history = json.loads(resp.read().decode('utf-8'))
                if prompt_id in history:
                    return history[prompt_id]
        except Exception as e:
            print(f"Polling error: {e}")
        time.sleep(2)
    print("Image generation timed out.")
    return None

def download_image(filename, subfolder, output_dir):
    """Downloads an image from ComfyUI."""
    params = urllib.parse.urlencode({'filename': filename, 'subfolder': subfolder, 'type': 'output'})
    url = f"{COMFYUI_URL}/view?{params}"
    output_path = os.path.join(output_dir, filename)
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            with open(output_path, 'wb') as f:
                f.write(response.read())
            return output_path
    except Exception as e:
        print(f"Error downloading image: {e}")
        return None

def generate_image_comfyui(prompt, output_dir):
    """Generates an image using ComfyUI and returns the local file path."""
    seed = int.from_bytes(os.urandom(4), "big")
    workflow = build_workflow_simple(prompt, NEGATIVE_PROMPT, seed)
    
    prompt_id = queue_prompt(workflow)
    if not prompt_id:
        return None
        
    result = wait_for_completion(prompt_id)
    if not result or 'outputs' not in result:
        return None

    for node_output in result['outputs'].values():
        if 'images' in node_output:
            for image in node_output['images']:
                return download_image(image['filename'], image.get('subfolder', ''), output_dir)
    
    return None

import tempfile

def create_presentation(content, template_path, output_path, config):
    """Creates a PowerPoint presentation from the given content and template."""
    prs = Presentation(template_path)
    visual_heavy = config.get("content", {}).get("visual_heavy", 0)

    # Create a temporary directory for images
    with tempfile.TemporaryDirectory() as temp_dir:
        # Title Slide
        title_slide_layout = prs.slide_layouts[LAYOUT_MAPPING.get("title_photographic", 0)]
        slide = prs.slides.add_slide(title_slide_layout)
        title = slide.shapes.title
        title.text = content["title"]

        # Content Slides
        for slide_content in content["slides"]:
            layout_name = slide_content.get("layout", "multi_purpose")
            layout_index = LAYOUT_MAPPING.get(layout_name, 12)
            slide_layout = prs.slide_layouts[layout_index]
            slide = prs.slides.add_slide(slide_layout)

            if slide.shapes.title:
                slide.shapes.title.text = slide_content["title"]

            # Add content and images
            if layout_name in ["multi_purpose", "multi_purpose_text", "text_plus_chart"] and slide.placeholders:
                content_placeholder = slide.placeholders[1]
                if content_placeholder.has_text_frame:
                    tf = content_placeholder.text_frame
                    tf.clear()
                    for para in slide_content["content"]:
                        p = tf.add_paragraph()
                        p.text = para
                        p.level = 0
            
            if slide_content.get("visual_prompt") and visual_heavy > 0.5:
                print(f"Generating image for: {slide_content['visual_prompt']}")
                image_path = generate_image_comfyui(slide_content["visual_prompt"], temp_dir)
                if image_path:
                    print(f"Adding image: {image_path}")
                    try:
                        # Add image based on layout
                        if layout_name == "image":
                            slide.shapes.add_picture(image_path, Inches(0), Inches(0), width=prs.slide_width, height=prs.slide_height)
                        elif layout_name in ["multi_purpose_text", "text_plus_chart"]:
                            slide.shapes.add_picture(image_path, Inches(5), Inches(2), width=Inches(4.5))
                        else:
                            slide.shapes.add_picture(image_path, Inches(6), Inches(2.5), width=Inches(3.5))
                    except Exception as e:
                        print(f"Error adding image: {e}")

    prs.save(output_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a PowerPoint presentation using AI.")
    parser.add_argument("--topic", type=str, required=True, help="The topic of the presentation.")
    parser.add_argument("--output-file", type=str, default="presentation.pptx", help="The name of the output file.")
    
    args = parser.parse_args()

    with open(".claude/skills/presentation/config.json") as f:
        config = json.load(f)

    presentation_content = generate_presentation_content(args.topic, config)

    if presentation_content:
        print("--- Generated Presentation Content ---")
        print(json.dumps(presentation_content, indent=2))
        print("------------------------------------")
        
        approve = input("Do you approve this content? (yes/no): ").lower()
        
        if approve == "yes":
            print("Content approved. Creating presentation...")
            output_path = os.path.join(config["output"]["directory"], args.output_file)
            create_presentation(presentation_content, config["template"]["path"], output_path, config)
            print(f"Presentation saved to {output_path}")
        else:
            print("Content not approved. Exiting.")
