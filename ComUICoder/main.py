import torch
import os
import re
from collections import defaultdict
from PIL import Image
import json
import time
import shutil
from WebTools import render_single_vue_file
from UIED.run_single import uied
from Prompts import *
from component_predict_match import evaluate_all
from utils import remove_and_rename, crop_and_mask_image
from APICall import code_generation, bbox_json_generation, code_generation_multipage, enhanced_fix_generate, layout_fix
from ProcessTools import process_single_json, parse_vue_from_txt, post_process, parse_vue_from_txt_component
from MergeTools import compute_group_merge
from ComponentDetector import ComponentDetector
import clip
from FeedBacker import FeedBacker

device = "cuda" if torch.cuda.is_available() else "cpu"
clip_model, preprocess = clip.load("ViT-B/32", device=device)


def save_cluster_images(clusters_paths, base_tmp):
    """
    clusters_paths: List[List[str]]
    base_tmp: str
    """

    os.makedirs(base_tmp, exist_ok=True)

    for idx, cluster in enumerate(clusters_paths):
        cluster_dir = os.path.join(base_tmp, f"cluster_{idx+1}")
        if not os.path.exists(cluster_dir):
            os.makedirs(cluster_dir, exist_ok=True)

            for img_path in cluster:
                if not os.path.isfile(img_path):
                    print(f"Warning: file not found: {img_path}")
                    continue

                filename = os.path.basename(img_path)
                name, ext = os.path.splitext(filename)

                dst_path = os.path.join(cluster_dir, filename)
                counter = 1
                while os.path.exists(dst_path):
                    dst_path = os.path.join(cluster_dir, f"{name}_{counter}{ext}")
                    counter += 1

                shutil.copy2(img_path, dst_path)

        print(f"Copy Completion to {cluster_dir}!")


def batch_component_render(crop_dir, vue_component_dir):

    filename_list = [f for f in os.listdir(crop_dir) if f.lower().endswith((".vue"))]
    filename_list.sort(key=lambda fname: 0 if os.path.splitext(fname)[0].lower() == "masked_image" else 1)

    result_dir = os.path.join(crop_dir, "components")
    os.makedirs(result_dir, exist_ok=True)

    for idx, file in enumerate(filename_list):
        base_name = os.path.splitext(file)[0]
        screenshot_file_path = os.path.join(result_dir, f"{base_name}_gen.png")
        html_file_path = os.path.join(result_dir, f"{base_name}_gen.html")
        output_file_for_code = os.path.join(crop_dir, f"{base_name}.vue")
        if os.path.exists(html_file_path):
            continue
        if base_name == "masked_image":
            continue
        if "fix" in base_name:
            continue
        parse_vue_from_txt_component(output_file_for_code, vue_component_dir)
        try:
            render_single_vue_file(vue_component_dir, html_file_path,
                                   screenshot_file_path, component_flag=True)
        except:
            print("Failed to render components")
            continue



def extract_component_name(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    name_match = re.search(r'export\s+default\s*{[^}]*?\bname\s*:\s*[\'"]([^\'"]+)[\'"]', content, re.DOTALL)
    if name_match:
        comp_name = name_match.group(1).strip()
    else:
        name_match = re.search(r'defineOptions\(\s*{[^}]*name:\s*["\']([^"\']+)["\']', content)  # for original
        if name_match:
            comp_name = name_match.group(1).strip()
        else:
            comp_name = "UnknownComponent"
    return comp_name


def cropped_vue_gen_call_multi(clusters_keys, output_dir):
    name_list = []   # in case model generate duplicate names
    cluster_log={}
    page_block_counter = {}

    for idx, cluster in enumerate(clusters_keys):
        success_flag = True
        cluster_log[f"cluster_{idx+1}"]={}
        cluster_log[f"cluster_{idx+1}"]["generation"] = {}
        start_time = time.perf_counter()
        # if base_name == "masked_image":
        #     continue
        output_file_for_code = os.path.join(output_dir, f"cluster_{idx+1}.txt")

        group_name_list=[]
        page_dirs = set()
        for path in cluster:
            norm_path = os.path.normpath(path)
            page_dir = os.path.dirname(os.path.dirname(norm_path))
            page_dirs.add(page_dir)
            file_group = os.path.basename(page_dir)
            basename = os.path.splitext(os.path.basename(norm_path))[0]
            name = f"page_{file_group}_{basename}"
            group_name_list.append(name)
        print(page_dirs)
        print(group_name_list)
        # skip if the file has already existed
        # if os.path.exists(output_file_for_code):
        #     parse_vue_from_txt(output_file_for_code, vue_dir, "vue")
        #     continue
        cluster_log[f"cluster_{idx + 1}"]["generation"]["input_token"] = 0
        cluster_log[f"cluster_{idx + 1}"]["generation"]["output_token"] = 0
        if not os.path.exists(output_file_for_code):

                success_flag, input_token, output_token = code_generation_multipage(MULTI_COMPONENT_GEN_SYSTEM_PROMPT,idx,
                                                                                    cluster, output_file_for_code,
                                                                                    group_name_list, name_list, model="gemini-2.5-pro")
                cluster_log[f"cluster_{idx + 1}"]["generation"]["input_token"] = input_token
                cluster_log[f"cluster_{idx + 1}"]["generation"]["output_token"] = output_token

        try:
            name = extract_component_name(output_file_for_code)
            name_list.append(name)
            end_time = time.perf_counter()
            cluster_log[f"cluster_{idx + 1}"]["generation"]["time"] = end_time - start_time
        except:
            print("Failed!")
            continue

        if not success_flag:
            continue
        for i, page_dir in enumerate(page_dirs, start=1):
            page_key = f"page_{i}"
            if page_key not in page_block_counter:
                page_block_counter[page_key] = 0
            vue_dir = os.path.join(page_dir, "vue")
            os.makedirs(vue_dir, exist_ok=True)
            parse_vue_from_txt(output_file_for_code, vue_dir, "component")
            block_info=parse_vue_from_txt(output_file_for_code, vue_dir, "snippet", multipage_flag=True)
            for (page_number, base_name, (component, snippet)) in block_info:
                page_key = f"page_{page_number}"

                if page_key not in page_block_counter:
                    page_block_counter[page_key] = 0

                page_block_counter[page_key] += 1

        cluster_log["size"] = len(clusters_keys)

    return cluster_log


def get_area_ratio(cropped_json_path, image_path, target_label):
    with open(cropped_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for item in data:
        if item.get("label") == target_label:
            x1, y1, x2, y2 = item["bbox_2d"]
            bbox_area = max(0, x2 - x1) * max(0, y2 - y1)
            break
    else:
        return None

    with Image.open(image_path) as img:
        w, h = img.size

    return bbox_area / (w * h)

def compute_clip_image_similarity(img_path1, img_path2):
    img1 = preprocess(Image.open(img_path1).convert("RGB")).unsqueeze(0).to(device)
    img2 = preprocess(Image.open(img_path2).convert("RGB")).unsqueeze(0).to(device)

    feat1 = clip_model.encode_image(img1)
    feat2 = clip_model.encode_image(img2)

    feat1 = feat1 / feat1.norm(dim=-1, keepdim=True)
    feat2 = feat2 / feat2.norm(dim=-1, keepdim=True)

    return (feat1 @ feat2.T).item()


def main_multi(DEBUG=True):
    device = "cuda" if torch.cuda.is_available() else "cpu"
    multipage_dir = "./multipage_data"
    root_dir = "./output_multi"
    os.makedirs(root_dir, exist_ok=True)

    subfolders = sorted(
        [f for f in os.listdir(multipage_dir) if os.path.isdir(os.path.join(multipage_dir, f)) and f.isdigit()],
        key=lambda x: int(x)
    )
    # overlap_ratios = [0]
    for folder_idx, folder in enumerate(subfolders, start=1):
        log = {}
        if folder_idx > 1 or folder_idx < 1:
            continue
        print(f"Processing folder {folder}...")
        gt_folder_path = os.path.join(multipage_dir, folder)

        image_files = sorted(
            [f for f in os.listdir(gt_folder_path) if f.lower().endswith(('.jpg', '.png'))],
            key=lambda x: int(re.findall(r'\d+', x)[0])
        )
        total_images = len(image_files)
        all_items=[]
        item_dict = {}

        gen_folder_path = os.path.join(root_dir, folder)

        for file_idx, filename in enumerate(image_files, start=1):
            # if file_idx > 4 or file_idx < 4:
            #     continue
            print(f"Processing image {file_idx}/{total_images}...")
            # set paths
            img_path = os.path.join(gt_folder_path, filename)
            base_name, _ = os.path.splitext(filename)
            split_save_dir = os.path.join(gen_folder_path, str(file_idx))
            crop_output_dir = os.path.join(split_save_dir,f"{file_idx}_cropped")
            masked_frame_path = os.path.join(split_save_dir,f"masked_image.txt")
            vue_dir = os.path.join(split_save_dir, "vue")
            os.makedirs(vue_dir, exist_ok=True)
            output_json_path = os.path.join(split_save_dir, f"{base_name}_cropped.json")
            uied_output_root = os.path.join(split_save_dir, "uied")

            ###########################################
            # Component Detection and Generation Part #
            ###########################################
            detector = ComponentDetector(img_path,split_save_dir, base_name, debug=True)
            # page_log = {}
            detector.process_page()

    # This part is for parameter analysis
    # evaluate_all(overlap_ratio=overlap_ratio, adjust_ratio=adjust_ratio)

            # crop the image
            items, masked_path = crop_and_mask_image(img_path, output_json_path, crop_output_dir, mask_color=(200, 200, 200))
            # Code Generation for masked frame
            if not os.path.exists(masked_frame_path):
                _, input_token, output_token = code_generation(MASKED_GEN_SYSTEM_PROMPT, file_idx, masked_path,
                                                               masked_frame_path, model="gemini-2.5-pro")
            parse_vue_from_txt(masked_frame_path, vue_dir, "vue")
            # merge components to clusters
            if not os.path.exists(uied_output_root):
                uied(crop_output_dir, split_save_dir, is_ip=True, is_ocr=True, is_merge=True, is_draw_edges=True, PAD=30)
                remove_and_rename(split_save_dir)
            for crop_path, bbox in items:
                base = os.path.basename(crop_path)
                key = f"{file_idx}_{base}"
                json_base = base.replace(".png", ".json")
                # NOTE: You may need to modify this json path to the correct path of the uied output
                json_path = os.path.join(split_save_dir,"uied",f"{folder}_{file_idx}_{file_idx}_cropped_{json_base}")
                item_dict[key] = [crop_path, bbox, json_path]
        if DEBUG:
            print(item_dict)

        sim_matrix, clusters_keys = compute_group_merge(item_dict, device)
        cluster_dir = os.path.join(gen_folder_path,"clusters")
        if not os.path.exists(cluster_dir):
            os.makedirs(cluster_dir, exist_ok=True)
            save_cluster_images(clusters_keys, cluster_dir)

        # Generate code for clusters
        cropped_vue_gen_call_multi(clusters_keys, cluster_dir)

        # Render
        for file_idx, filename in enumerate(image_files, start=1):
            split_save_dir = os.path.join(gen_folder_path, str(file_idx))
            vue_dir = os.path.join(split_save_dir, "vue")
            post_process(vue_dir)
            screenshot_file_path = os.path.join(split_save_dir, f"{file_idx}.png")
            html_file_path = os.path.join(split_save_dir, f"{file_idx}.html")
            render_single_vue_file(vue_dir, html_file_path, screenshot_file_path)

        ############
        # Fix Part #
        ############
        # Render components
        # NOTE: You can choose to render components belong to the page
        #       that is about to be fixed only (which can save time)
        for file_idx, filename in enumerate(image_files, start=1):
            if file_idx != 3:
                continue
            split_save_dir = os.path.join(root_dir, folder, str(file_idx))
            gt_block_image_dir = os.path.join(split_save_dir, f"{file_idx}_cropped")
            block_code_dir = os.path.join(split_save_dir, "blocks")
            block_code_files = [f for f in os.listdir(block_code_dir) if f.lower().endswith(('.vue')) and "fixed" not in f]
            vue_dir = os.path.join(split_save_dir, "vue")
            vue_component_dir = os.path.join(vue_dir, "components")
            os.makedirs(vue_component_dir, exist_ok=True)
            batch_component_render(block_code_dir, vue_component_dir)

            # Compute the similarity score between GEN and GT components
            results = []
            for block_code in block_code_files:
                base_name = os.path.splitext(block_code)[0]
                if "masked" in base_name:
                    continue
                gen_block_dir = os.path.join(block_code_dir, f"components")
                gt_block_image_path = os.path.join(gt_block_image_dir, f"{base_name}.png")
                gen_block_image_path = os.path.join(gen_block_dir, f"{base_name}_gen.png")
                cropped_json = os.path.join(split_save_dir, f"{file_idx}_cropped.json")
                image_path = os.path.join(gt_folder_path, f"{file_idx}.png")
                area_ratio = get_area_ratio(cropped_json, image_path, base_name)
                if area_ratio:
                    clip_score = compute_clip_image_similarity(gt_block_image_path, gen_block_image_path)
                    result = {"score": clip_score * (1 - area_ratio),
                              "label": base_name,
                              "gt_image_path": gt_block_image_path,
                              "gen_image_path": gen_block_image_path}
                    results.append(result)

            # Choose the two worst components that require fixing
            # (You can modify the number of component that require fixing)
            top2_fix = sorted(results, key=lambda x: x["score"])[:2]
            print(results)

            for candidate in top2_fix:
                gt_image_path = candidate["gt_image_path"]
                gen_image_path = candidate["gen_image_path"]
                base_name=candidate["label"]
                print(f"FIXING {base_name}....: ")
                output_dir = os.path.join(block_code_dir,f"{base_name}_feedback")
                feed_backer = FeedBacker(gt_image_path=gt_image_path, gen_image_path=gen_image_path,
                                         output_dir=output_dir)
                feed_backer.run_uied()
                # Identify the inconsistencies
                inconsistencies = feed_backer.find_inconsistencies()
                # Generate the reports based on the inconsistency
                feed_backer.generate_reports(inconsistencies=inconsistencies)
                # Generate fix results
                feedback_file = os.path.join(output_dir, "mllm_instructions.txt")
                fix_results_path = os.path.join(block_code_dir, f"{base_name}_fixed.json")
                original_code_path = os.path.join(block_code_dir, f"{base_name}.vue")
                screenshot_file_path = os.path.join(block_code_dir, "components", f"{base_name}_fixed.png")
                html_file_path = os.path.join(block_code_dir, "components", f"{base_name}_fixed.html")
                if not os.path.exists(fix_results_path):
                    enhanced_fix_generate(COMPONENT_FIX_SYSTEM_PROMPT,error_feedback=feedback_file,
                                        gen_image_path=gen_image_path, gt_image_path=gt_image_path,
                                        output_file=fix_results_path,  original_code_path=original_code_path)
                # Render the fixed UI
                with open(fix_results_path, "r", encoding="utf-8") as fs:
                    completion = json.loads(fs.read())
                    content = completion["choices"][0]["message"]["content"]
                    # print(content)
                    pattern = re.compile(r"\[CODE\](.*?)\[/CODE\]", re.DOTALL)
                    code_blocks = pattern.findall(content)
                    code_blocks = code_blocks[0].strip()

                    fixed_code_path = os.path.join(block_code_dir, f"{base_name}_fixed.vue")
                    with open(fixed_code_path, "w", encoding="utf-8") as fs:
                        fs.write(code_blocks)

                    parse_vue_from_txt_component(fixed_code_path, vue_component_dir)
                    if not os.path.exists(screenshot_file_path):
                        render_single_vue_file(vue_component_dir, html_file_path,
                                               screenshot_file_path, True)

            # Render the whole page after component fixing
            txt_files = [f for f in os.listdir(block_code_dir) if f.lower().endswith(('.vue'))]
            basename_map = defaultdict(list)
            for f in txt_files:
                name = os.path.splitext(f)[0]
                basename_map[name].append(f)
            fix_basenames = set()
            for name in basename_map:
                if name.endswith("_fixed"):
                    base = name.rsplit("_fixed", 1)[0]
                    fix_basenames.add(base)

            filtered_files = []
            for f in txt_files:
                name = os.path.splitext(f)[0]
                if name in fix_basenames:
                    continue
                filtered_files.append(f)
            filtered_files.sort(
                key=lambda fname: 0 if os.path.splitext(fname)[0].lower() == "masked_image" else 1)

            masked_image_path = os.path.join(split_save_dir, f"masked_image.txt")
            parse_vue_from_txt(masked_image_path, vue_dir, "vue")

            for txt_file in filtered_files:
                txt_base_name, _ = os.path.splitext(txt_file)
                output_file_for_code = os.path.join(block_code_dir, f"{txt_base_name}.vue")
                print(txt_base_name)
                parse_vue_from_txt(output_file_for_code, vue_dir, "component")
                parse_vue_from_txt(output_file_for_code, vue_dir, "snippet")

            content = post_process(vue_dir)
            if DEBUG:
                screenshot_file_path = os.path.join(split_save_dir, f"{file_idx}_temp.png")
                html_file_path = os.path.join(split_save_dir, f"{file_idx}_temp.html")
                render_single_vue_file(vue_dir, html_file_path, screenshot_file_path)
            gt_image_path = os.path.join(gt_folder_path, f"{file_idx}.png")
            gen_image_path = os.path.join(split_save_dir, f"{file_idx}_temp.png")
            final_output_path = os.path.join(split_save_dir, f"{file_idx}_fixed.vue")
            # Layout fixing
            if not os.path.exists(final_output_path):
                layout_fix(LAYOUT_FIX_SYSTEM_PROMPT, gt_image_path, gen_image_path, content,
                                                        final_output_path, model="gemini-2.5-pro")

            parse_vue_from_txt(final_output_path, vue_dir, "app")
            post_process(vue_dir)
            html_file_path = os.path.join(split_save_dir, f"{file_idx}_fixed.html")
            screenshot_file_path = os.path.join(split_save_dir, f"{file_idx}_fixed.png")
            # Render the final page
            render_single_vue_file(split_save_dir, html_file_path, screenshot_file_path)
            print(f"Processing complete for file {folder}_{file_idx}")
            print("="*80)


if __name__ == "__main__":
    main_multi()