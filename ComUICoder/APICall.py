import time
from PIL import Image
import base64
import requests
import os
import re
import json
from openai import OpenAI
from Prompts import *
from config import *

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api-eu-central-1-dc8.poixe.com/v1")

def code_generation(system_prompt, image_idx, image_path, output_file, name_list = None, model="gemini-2.5-pro", MAX_RETRIES=1):
    """
    Call Gemini to process a single image and save the results.
    Args:
        system_prompt (str): System prompt string
        image_idx (int): Image index
        image_path (str): Path to the image file
        output_file (str): Path to the output file (JSON or TXT)
        model: Gemini model object
        max_retries (int): Maximum number of retries if request fails
    Returns:
        bool: Whether the processing was successful
    """
    #system_prompt = MASKED_GEN_SYSTEM_PROMPT
    print("Code Generation is Processing...")
    if name_list != None:
        user_prompt = f"Here is the webpage screenshot. When generating component names, do **not** use any of the names in the following list: {str(name_list)}:"
    else:
        user_prompt = f"Here is the webpage screenshot."

    def encode_image(image_path):
      with open(image_path, "rb") as f:
          return base64.b64encode(f.read()).decode("utf-8")
    img_base64 = encode_image(image_path)

    content = None
    i = 0

    while content is None and i < MAX_RETRIES:
        i += 1
        completion = client.chat.completions.create(
            model= model,
            stream=False,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": [{"type": "text", "text": user_prompt},
                                             {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_base64}"}}]}
            ],
            max_tokens=32168,
            temperature=0,
            timeout=600
        )

        print(f"Response for image {image_idx}:")
        print(completion.choices[0].message)
        content = completion.choices[0].message.content
        prompt_tokens = completion.usage.prompt_tokens
        completion_tokens = completion.usage.completion_tokens
    # content = response.candidates[0].content.parts[0].text
    if not content:
        return False,0,0

    # Directly save full content as txt
    if content:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Saved Vue content for image {image_idx}")
        return True, prompt_tokens, completion_tokens


def enhanced_fix_generate(system_prompt, error_feedback: str, original_code_path, output_file,
                          gt_image_path, gen_image_path, model = "gemini-2.5-pro",MAX_RETRIES = 3):
    """
    Enhanced fix generation with error code snippets.

    Args:
        error_feedback: Natural language error feedback text or path to feedback file
        original_code_path: Path to the original Vue code file
        output_file: Path to save the fixed code
        gt_image_path: Path to ground truth image
        generated_image_path: Path to generated screenshot
        error_code_snippets: List of dictionaries containing error code snippets
            Each dict has: {'issue_num': int, 'type': str, 'vue_snippet': str, 'html_snippet': str, 'context': str}
        system_prompt: Custom system prompt for code fixing
        model: LLM model name
        MAX_RETRIES: Maximum number of API call retries

    Returns:
        bool: Whether the fixing was successful
    """
    print("Enhanced Fix Generation is Processing...")
    def encode_image(image_path):
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    with open(original_code_path, "r", encoding="utf-8") as f:
        original_code = f.read()

    if os.path.exists(error_feedback):
        with open(error_feedback, "r", encoding="utf-8") as f:
            feedback_text = f.read()
    else:
        feedback_text = error_feedback

    # Build error code snippets section

    if system_prompt is None:
        system_prompt = COMPONENT_FIX_SYSTEM_PROMPT

    user_prompt = f"""
    Here is the original Vue code that needs to be fixed:
    {original_code}
    ---
    Here is the error feedback describing what needs to be changed:
    {feedback_text}
    ---
    """

    messages = [{"role": "system", "content": system_prompt}]

    user_content = []


    # if gt_image_path and os.path.exists(gt_image_path):
    user_content.append(
        {"type": "text", "text": "GT + Red Boxes (target appearance with error locations #1, #2...):"})
    gt_img_base64 = encode_image(gt_image_path)
    user_content.append({
        "type": "image_url",
        "image_url": {"url": f"data:image/png;base64,{gt_img_base64}"}
    })

    # if gen_image_path and os.path.exists(gen_image_path):
    user_content.append(
        {"type": "text", "text": "Generated + Red Boxes (current output with errors marked #1, #2...):"})
    gen_img_base64 = encode_image(gen_image_path)
    user_content.append({
        "type": "image_url",
        "image_url": {"url": f"data:image/png;base64,{gen_img_base64}"}
    })


    user_content.append({"type": "text", "text": user_prompt})

    messages.append({"role": "user", "content": user_content})

    content = None
    i = 0
    result = {
        "success": False,
        "time": 0,
        "prompt_tokens": 0,
        "completion_tokens": 0
    }
    while content is None and i < MAX_RETRIES:
        i += 1
        try:
            t1 = time.time()
            completion = client.chat.completions.create(
                model=model,
                stream=False,
                messages=messages,
                max_tokens=16384,
                timeout=600,
                temperature=0
            )
            t2 = time.time()
            print("time consuming:", t2-t1)
            content = completion.choices[0].message.content
            if content is None:
                continue
            prompt_tokens = completion.usage.prompt_tokens
            completion_tokens = completion.usage.completion_tokens
            completion_dict = completion.model_dump()
            result = {
                "success": True,
                "time": t2 - t1,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens
            }
            # timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            # save_path = f"completion_{timestamp}.json"

            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(completion_dict, f, ensure_ascii=False, indent=2)

            print(f"Enhanced fix generation response:")
            print(completion.choices[0].message)
            content = completion.choices[0].message.content
            break
        except Exception as e:
            print(f"Error in enhanced_fix_generate (attempt {i}/{MAX_RETRIES}): {e}")
            if i >= MAX_RETRIES:
                return False, result
            time.sleep(2)

    if not content:
        return False, result

    # with open(output_file, "w", encoding="utf-8") as f:
    #     f.write(content)
    # print(f"Saved enhanced fixed code to: {output_file}")
    return True, result




def layout_fix(system_prompt, gt_image_path, gen_image_path, app_code, output_file, model="gemini-2.5-pro", MAX_RETRIES=1):
    print("Layout Fix is Processing...")
    def encode_image(image_path):
      with open(image_path, "rb") as f:
          return base64.b64encode(f.read()).decode("utf-8")

    gt_b64 = encode_image(gt_image_path)
    pred_b64 = encode_image(gen_image_path)
    user_prompt = f"""
Here is the current App.vue:
```vue
{app_code}
```
Please compare the attached Image A (ground truth, the first image) and Image B (current broken state, the second image), then return the corrected App.vue.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": [
            {"type": "text", "text": user_prompt},
            {"type": "text", "text": f"Image A (Ground Truth):"},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{gt_b64}"}},
            {"type": "text", "text": f"Image B (Broken Layout):"},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{pred_b64}"}}
        ]}
    ]
    content = None
    i = 0
    while content is None and i < MAX_RETRIES:
        i += 1
        completion = client.chat.completions.create(
            model= model,
            stream=False,
            messages=messages,
            max_tokens=32768,
            temperature=0,
            timeout=600
        )

        print(completion.choices[0].message)
        content = completion.choices[0].message.content
        prompt_tokens = completion.usage.prompt_tokens
        completion_tokens = completion.usage.completion_tokens
    # content = response.candidates[0].content.parts[0].text
    if not content:
        return False,0,0

    # Directly save full content as txt
    if content:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Saved Vue content for image")
        return True, prompt_tokens, completion_tokens



def code_generation_multipage(system_prompt, image_idx, image_paths, output_file, group_name_list,
                              name_list = None, model="gemini-2.5-pro", MAX_RETRIES=1):
    """
    Call Gemini to process a single image and save the results.
    Args:
        system_prompt (str): System prompt string
        image_idx (int): Image index
        image_path (str): Path to the image file
        output_file (str): Path to the output file (JSON or TXT)
        model: Gemini model object
        max_retries (int): Maximum number of retries if request fails
    Returns:
        bool: Whether the processing was successful
    """
    print("Code Generation is Processing...")

    def encode_image(image_path):
      with open(image_path, "rb") as f:
          return base64.b64encode(f.read()).decode("utf-8")

    img_list = []
    for image_path in image_paths:
        img_list.append(encode_image(image_path))

    if name_list != None:
        user_prompt = (
            "When generating component names, do NOT use any of the names in the following list: "
            f"{name_list}. "
            "If a name would conflict with this list, reuse the base name but append a numeric index, "
            "for example: content_1, content_2, etc."
            "Here are the webpage screenshot name list: "
            f"{group_name_list}. "
            "And the corresponding webpage list: "
        )
    else:
        user_prompt = f"Here is the webpage screenshot."


    content = None
    i = 0
    content_blocks = [{"type": "text", "text": user_prompt}]

    for img_base64 in img_list:
        content_blocks.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/png;base64,{img_base64}"
            }
        })

    while content is None and i < MAX_RETRIES:
        i += 1

        completion = client.chat.completions.create(
            model= model,
            stream=False,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content_blocks}
            ],
            max_tokens=16384,
            temperature=0,
            timeout=600
        )
        prompt_tokens = completion.usage.prompt_tokens
        completion_tokens = completion.usage.completion_tokens
        print(f"Response for image {image_idx}:")
        print(completion.choices[0].message)
        content = completion.choices[0].message.content

    # content = response.candidates[0].content.parts[0].text
    if not content:
        print("Fail!")
        return False, 0, 0

    # Directly save full content as txt
    if content:
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Saved Vue content for image {image_idx}")
        return True, prompt_tokens, completion_tokens


def bbox_json_generation(system_prompt, image_idx, image_path, output_file, model="gemini-2.5-pro", MAX_RETRIES=1):
    """
    Call Gemini to process a single image and save the results.
    Args:
        system_prompt (str): System prompt string
        image_idx (int): Image index
        image_path (str): Path to the image file
        output_file (str): Path to the output file (JSON or TXT)
        model: Gemini model object
        max_retries (int): Maximum number of retries if request fails
    Returns:
        dict: Whether the processing was successful
    """
    print("BBox Json Generation is Processing...")

    def encode_image(image_path):
      with open(image_path, "rb") as f:
          return base64.b64encode(f.read()).decode("utf-8")
    img_base64 = encode_image(image_path)

    content = None
    i = 0
    while content is None and i < MAX_RETRIES:
        i += 1
        completion = client.chat.completions.create(
            model=model,
            stream=False,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": [{"type": "text", "text": f"Here is the webpage screenshot."},
                                             {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_base64}"}}]}
            ],
            max_tokens=16384,
            timeout=600,
            temperature=0
        )

        print(f"Response for image {image_idx}:")
        print(completion.choices[0].message)
        content = completion.choices[0].message.content
        usage = completion.usage or {}
        prompt_tokens = getattr(usage, "prompt_tokens", 0)
        completion_tokens = getattr(usage, "completion_tokens", 0)
        total_tokens = getattr(usage, "total_tokens", 0)

    # content = response.candidates[0].content.parts[0].text
    if not content:
        result = {
            "success": False,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens":0
        }
        return result

    # Extract JSON code block
    else:
        match = re.search(r'```json(.*?)(```|$)', content, re.DOTALL)
        content_json = match.group(1).strip() if match else None
        if content_json:
            try:
                pred_boxes = json.loads(content_json)
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(pred_boxes, f, ensure_ascii=False, indent=2)
                print(f"Saved JSON prediction results for image {image_idx}")
                success = True
            except json.JSONDecodeError as e:
                print(f"JSON parsing error {image_idx}: {e}")
                success=False
        else:
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump([], f)
            print(f"No bounding boxes detected for image {image_idx}")
            success = True
        result = {
            "success":success,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens
            }
    return result

