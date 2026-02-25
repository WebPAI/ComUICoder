import os
import time
import cv2
import numpy as np
from typing import List, Optional
from PIL import Image, ImageDraw, ImageFont
from collections import defaultdict
import shutil
from glob import glob
import re
import json
from utils import remove_and_rename
from UIED.run_single import uied
from APICall import bbox_json_generation
from ProcessTools import process_single_json
from MergeTools import merge_split_jsons_with_offset, adjust_main_boxes
from Prompts import *


class BoundingBox:
    def __init__(self, bbox_2d: List[int], label: str = None):
        self.bbox_2d = bbox_2d  # [x1, y1, x2, y2]
        self.label = label

# Function to draw bounding boxes
def plot_bounding_boxes(image_path: str, bounding_boxes: List[BoundingBox], output_path: Optional[str] = None) -> Image.Image:
    with Image.open(image_path) as im:
        im_with_boxes = im.copy().convert('RGBA')
        draw = ImageDraw.Draw(im_with_boxes)

        bright_colors = [
            (255, 0, 0),
            (0, 0, 255),
            (0, 200, 0),
            (255, 165, 0),
            (128, 0, 128),
            (0, 255, 255),
            (255, 20, 147),
            (0, 0, 0)
        ]

        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except IOError:
            font = ImageFont.load_default()

        for i, bbox in enumerate(bounding_boxes):
            x1, y1, x2, y2 = bbox.bbox_2d
            color = bright_colors[i % len(bright_colors)]

            for offset in range(4):
                draw.rectangle(
                    [(x1-offset, y1-offset), (x2+offset, y2+offset)],
                    outline=color
                )

            if bbox.label:
                try:
                    text_width, text_height = font.getsize(bbox.label)
                except AttributeError:
                    try:
                        left, top, right, bottom = font.getbbox(bbox.label)
                        text_width, text_height = right - left, bottom - top
                    except AttributeError:
                        text_width, text_height = len(bbox.label) * 8, 20

                draw.rectangle(
                    [(x1, y1-text_height-10), (x1+text_width+10, y1)],
                    fill=(255, 255, 255, 200)
                )
                draw.text((x1+5, y1-text_height-5), bbox.label, fill=color, font=font)

        if output_path:
            im_with_boxes.save(output_path)

        return im_with_boxes



class ComponentDetector:
    def __init__(self, image_path, split_save_dir, filename, debug=True):
        self.image_path = image_path
        self.split_save_dir = split_save_dir
        # self.file_idx = file_idx
        self.filename = filename
        self.DEBUG = debug
        self.base_name = filename


    def segmentation_bbox_call(self, root_dir, base_name):
        seg_dir = os.path.join(root_dir, f"{base_name}_split")
        uied_dir = os.path.join(seg_dir, "uied")

        # only when the uied is not called before
        if not os.path.exists(uied_dir):
            start_time = time.perf_counter()
            uied(seg_dir, seg_dir, is_ip=True, is_ocr=True, is_merge=True)
            remove_and_rename(seg_dir)
            end_time = time.perf_counter()
            uied_time = end_time - start_time
            uied_log = {
                "stage": "uied",
                "time": uied_time
            }
            log_json_path = os.path.join(seg_dir, "uied", "time_log.json")
            with open(log_json_path, "a", encoding="utf-8") as f:
                json.dump(uied_log, f, ensure_ascii=False, indent=2)

        filename_list = sorted(
            [f for f in os.listdir(seg_dir) if f.lower().endswith(".png")
             and "with_boxes" not in f.lower()
             and "masked_image" not in f.lower()]
        )
        for idx, file in enumerate(filename_list):
            partial_image_path = os.path.join(seg_dir, file)
            base_name = os.path.splitext(file)[0]
            json_file_path = os.path.join(seg_dir, f"{base_name}.json")
            image_path_with_box_merge = os.path.join(seg_dir, f"{base_name}_with_boxes.png")
            json_path_with_box_merge = os.path.join(seg_dir, f"{base_name}_positions_merge.json")
            if os.path.exists(json_path_with_box_merge):
                continue

            result = bbox_json_generation(SYSTEM_PROMPT_FOR_BBOX, idx, partial_image_path, json_file_path,  model="gemini-2.5-pro")
            success_flag = result["success"]

            group_boxes=None
            if success_flag:
                # Reprocess the model's output (Extract & Resize & Group)
                merge_json_path = process_single_json(json_file_path, partial_image_path, seg_dir, base_name)
                if merge_json_path:
                    with open(merge_json_path , "r", encoding="utf-8") as f:
                        group_boxes = json.load(f)
                if not group_boxes:
                    print("No group boxes found, skipping plotting.")
                else:
                    bounding_boxes = [BoundingBox(b["bbox_2d"], b.get("label", None)) for b in group_boxes]
                    if self.DEBUG:
                        plot_bounding_boxes(partial_image_path, bounding_boxes, image_path_with_box_merge)
                        print(f"Plotted bounding boxes saved to {image_path_with_box_merge}")

    def find_split_lines_color(self, min_ratio=0.35, max_ratio=0.65, threshold=30,
                               max_height=2500, basename=None, save_dir=None):
        '''
        Split a long web page image into multiple shorter pages to facilitate model processing and output.
        The method analyzes the image for color or brightness changes to detect potential split lines,
        allowing very tall pages to be divided into more manageable shorter segments.
        '''
        os.makedirs(save_dir, exist_ok=True)
        img = cv2.imread(self.image_path)
        h, w, c = img.shape
        print(f"original height: {h}")
        # color difference
        diff = np.linalg.norm(img[1:, :, :] - img[:-1, :, :], axis=2)  # shape: (h-1, w)
        split_lines = []

        def recursive_split(top, bottom, idx=0):
            height = bottom - top
            if height <= max_height:
                return
            lower_bound = int(top + min_ratio * height)
            upper_bound = int(top + max_ratio * height)
            best_line = None
            best_run = -1
            for y in range(lower_bound, upper_bound):
                row_diff = diff[y, :]
                mask = row_diff > threshold
                run = 0
                max_run = 0
                for val in mask:
                    if val:
                        run += 1
                    else:
                        max_run = max(max_run, run)
                        run = 0
                max_run = max(max_run, run)
                if max_run > best_run:
                    best_run = max_run
                    best_line = y
            if best_line is not None:
                split_lines.append(best_line)
                print(f"Find the split line: {best_line}px (Height={height})")
                recursive_split(top, best_line, idx + 1)
                recursive_split(best_line, bottom, idx + 1)

        recursive_split(0, h)

        img_with_lines = img.copy()
        for y in split_lines:
            cv2.line(img_with_lines, (0, y), (w, y), (0, 0, 255), 3)
        if self.DEBUG:
            save_path=os.path.join(save_dir,f"{basename}_with_segment_position.png")
            cv2.imwrite(save_path, img_with_lines)
            print(f"Image with split lines is save at {save_path}")

        split_lines_sorted = sorted([0] + split_lines + [h])
        for i in range(len(split_lines_sorted) - 1):
            top, bottom = split_lines_sorted[i], split_lines_sorted[i + 1]
            part = img[top:bottom, :]
            if self.DEBUG:
                save_path=os.path.join(save_dir, f"{basename}_split")
                os.makedirs(save_path, exist_ok=True)
                out_path = os.path.join(save_path,f"split_{i}.png")
                cv2.imwrite(out_path, part)
                print(f"Segmentation part saved: {out_path}, height={bottom - top}")

        json_path = os.path.join(save_dir, "split_lines.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump({
                "image_height": h,
                "split_lines": sorted(split_lines)
            }, f, indent=4, ensure_ascii=False)

        return split_lines


    def draw_boxes_from_json(self, json_path, img_path, output_path):
        if not os.path.exists(img_path):
            print(f"Error: Image not found: {img_path}")
            return
        img = cv2.imread(img_path)
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        for item in data:
            bbox = item.get("bbox_2d", None)
            label = item.get("label", "")
            if bbox and len(bbox) == 4:
                x1, y1, x2, y2 = map(int, bbox)
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 0, 255), 3)
                cv2.putText(img, label, (x1, max(y1 - 10, 0)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 0, 0), 2)

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        cv2.imwrite(output_path, img)
        print(f"Saved image with boxes: {output_path}")


    def process_page(self, overlap_ratio=0.4, adjust_ratio=0.4):
        # 1. Set paths
        seg_dir = os.path.join(self.split_save_dir, f"{self.base_name}_split")
        split_h_path = os.path.join(self.split_save_dir, "split_lines.json")
        # Note: This is the final bbox output JSON path for the cropped page!
        output_json_path = os.path.join(self.split_save_dir, f"{self.filename}_cropped.json")

        # 2. Find split lines
        self.find_split_lines_color(basename=self.base_name, save_dir=self.split_save_dir)

        # 3. Generate bbox and merge
        self.segmentation_bbox_call(self.split_save_dir, self.base_name)

        # 4. Merge split json
        if self.DEBUG:
            # load directly from the existed result
            ref_json_path = os.path.join(self.split_save_dir, f"{self.base_name}_uied.json")
            json_path = os.path.join(self.split_save_dir, f"{self.base_name}.json")
        else:
            ref_json_path = merge_split_jsons_with_offset(self.split_save_dir, seg_dir, self.filename, is_uied=True)
            json_path = merge_split_jsons_with_offset(self.split_save_dir, seg_dir, self.filename)

        # 5. Adjust main boxes
        adjust_main_boxes(json_path, ref_json_path, split_h_path, self.image_path, output_json_path,
                            overlap_ratio=overlap_ratio, adjust_ratio=adjust_ratio)

        # 6. Draw boxes on image
        if self.DEBUG:
            output_image_path = os.path.join(self.split_save_dir, f"{self.filename}_cropped.png")
            self.draw_boxes_from_json(output_json_path, self.image_path, output_image_path)

        return output_json_path