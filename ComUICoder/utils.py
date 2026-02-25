import json
from PIL import Image, ImageDraw, ImageFont
import os
import torch
import shutil

def remove_and_rename(uied_component_root):
    '''
    Remove the redundant dir created by uied and rename the final "merge" dir as "uied" dir
    '''
    for name in ["ip", "ocr"]:
        path = os.path.join(uied_component_root, name)
        if os.path.isdir(path):
            shutil.rmtree(path)
            print(f"[REMOVE] {path}")

        merge_dir = os.path.join(uied_component_root, "merge")
        uied_dir = os.path.join(uied_component_root, "uied")

        if os.path.isdir(merge_dir):
            if os.path.exists(uied_dir):
                path = os.path.join(uied_component_root, "merge")
                shutil.rmtree(path)
            else:
                os.rename(merge_dir, uied_dir)
                print(f"[RENAME] merge -> uied")


def crop_and_mask_image(image_path, json_path, output_dir, mask_color=(200, 200, 200)):
    '''
    Crop the image based on the bboxes and create the masked frame
    '''
    os.makedirs(output_dir, exist_ok=True)

    img = Image.open(image_path).convert("RGB")
    img_masked = img.copy()
    draw = ImageDraw.Draw(img_masked)

    with open(json_path, "r") as f:
        boxes = json.load(f)

    items=[]
    for i, item in enumerate(boxes):
        bbox = item["bbox_2d"]
        label = item.get("label")
        # crop
        cropped = img.crop((bbox[0], bbox[1], bbox[2], bbox[3]))
        cropped_path = os.path.join(output_dir, f"{label}.png")
        cropped.save(cropped_path)
        items.append([cropped_path,bbox])
        # mask
        draw.rectangle(bbox, fill=mask_color)

        # bbox
        box_width = bbox[2] - bbox[0]
        box_height = bbox[3] - bbox[1]

        font_size = 10
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except:
            font = ImageFont.load_default()

        while True:
            bbox_text = draw.textbbox((0, 0), label, font=font)
            text_w = bbox_text[2] - bbox_text[0]
            text_h = bbox_text[3] - bbox_text[1]

            if text_w > box_width/2 or text_h > box_height/2:
                font_size-=20
                break
            font_size += 10
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
                break

        text_x = bbox[0] + (box_width - text_w) / 2
        text_y = bbox[1] + (box_height - text_h) / 2
        draw.text((text_x, text_y), label, fill=(0, 0, 0), font=font)

    masked_path = os.path.join(output_dir, "masked_image.png")
    img_masked.save(masked_path)

    print(f"✅ Save {len(boxes)} cropped images and 1 masked frame to {output_dir}/")
    return items, masked_path

