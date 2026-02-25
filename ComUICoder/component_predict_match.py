import os
import json
from typing import List, Dict
from PIL import Image
import numpy as np


# =====================================================
# Config (ONLY CHANGE THESE PATHS)
# =====================================================
IMAGE_ROOT = r"D:\py_code\fyp\data_multipage"
PRED_ROOT = r"D:\py_code\fyp\VueGen\output_multi"
REF_ROOT = r"D:\py_code\fyp\data_multipage_filter"
OUTPUT_PATH = "component_metric_eval_vuegen.json"
FIXED_GRAY = np.array([128,128,128])
# =====================================================
# Geometry utils
# =====================================================
def area_ref(b):
    return max(0, b["x2"] - b["x1"]) * max(0, b["y2"] - b["y1"])

def area_pred(b):
    x1, y1, x2, y2 = b["bbox_2d"]
    return max(0, x2 - x1) * max(0, y2 - y1)

def intersection(ref, pred):
    px1, py1, px2, py2 = pred["bbox_2d"]

    x1 = max(ref["x1"], px1)
    y1 = max(ref["y1"], py1)
    x2 = min(ref["x2"], px2)
    y2 = min(ref["y2"], py2)

    if x2 <= x1 or y2 <= y1:
        return 0

    return (x2 - x1) * (y2 - y1)

def iou(ref, pred):
    inter = intersection(ref, pred)
    if inter <= 0:
        return 0.0

    area_r = area_ref(ref)
    area_p = area_pred(pred)

    union = area_r + area_p - inter
    if union <= 0:
        return 0.0

    return inter / union

# =====================================================
# Load reference (absolute pixel coords)
# =====================================================

def load_reference_json(path: str) -> List[Dict]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    boxes = []
    for item in data:
        x1, y1, x2, y2 = item["bbox_2d"]
        boxes.append({
            "id": str(item.get("label")),
            "x1": float(x1),
            "y1": float(y1),
            "x2": float(x2),
            "y2": float(y2)
        })
    return boxes

def load_pred_uied_json(path: str) -> List[Dict]:
    """
    {
        "bbox_2d": [x1, y1, x2, y2]
    }
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    boxes = []
    idx=0
    for compo in data.get("compos", []):
        idx+=1
        pos = compo["position"]
        boxes.append({
            "bbox_2d": [
                float(pos["column_min"]),
                float(pos["row_min"]),
                float(pos["column_max"]),
                float(pos["row_max"])
            ],
            "label": idx
        })
    for compo in data.get("texts", []):
        idx+=1
        pos = compo["position"]
        boxes.append({
            "bbox_2d": [
                float(pos["column_min"]),
                float(pos["row_min"]),
                float(pos["column_max"]),
                float(pos["row_max"])
            ],
            "label": idx
        })
    return boxes

# =====================================================
# Load unified prediction json (new multi-folder format)
# =====================================================

def load_all_predictions(pred_json_path: str) -> Dict[str, List[Dict]]:
    with open(pred_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    pred_map = {}
    # 遍历 folder
    for folder, files in data.items():
        for file_name, file_data in files.items():
            if not file_data.get("success", False):
                continue
            blocks = file_data.get("segmentation_blocks", [])
            boxes = []
            for idx, block in enumerate(blocks):
                x1, y1, x2, y2 = block["bbox"]
                boxes.append({
                    "id": str(idx),  # 用 block index 作为 id
                    "x1": float(x1),
                    "y1": float(y1),
                    "x2": float(x2),
                    "y2": float(y2)
                })
            # key = folder_file
            index = f"{folder}_{os.path.splitext(file_name)[0]}"
            pred_map[index] = boxes
    return pred_map


# =====================================================
# Scale predicted boxes (ratio -> pixel)
# =====================================================

def scale_pred_boxes(pred_boxes, img_w, img_h):
    return [{
        "id": b["id"],
        "x1": b["x1"] * img_w,
        "y1": b["y1"] * img_h,
        "x2": b["x2"] * img_w,
        "y2": b["y2"] * img_h,
    } for b in pred_boxes]

# =====================================================
# One-to-one IoU matching (GT-driven)
# =====================================================

# def one_to_one_match(gt_boxes: List[Dict], pred_boxes: List[Dict]):
#     matched_preds = set()
#     matches = []
#     iou_scores = []
#
#     for gt in gt_boxes:
#         best_iou = 0.0
#         best_pred = None
#
#         for pred in pred_boxes:
#             if pred["id"] in matched_preds:
#                 continue
#
#             cur_iou = iou(gt, pred)
#             if cur_iou > best_iou:
#                 best_iou = cur_iou
#                 best_pred = pred
#
#         if best_pred is not None and best_iou > 0:
#             matched_preds.add(best_pred["id"])
#             matches.append({
#                 "gt_id": gt["id"],
#                 "pred_id": best_pred["id"],
#                 "iou": best_iou
#             })
#             iou_scores.append(best_iou)
#         else:
#             matches.append({
#                 "gt_id": gt["id"],
#                 "pred_id": None,
#                 "iou": 0.0
#             })
#
#     TP = len(iou_scores)
#     FN = len(gt_boxes) - TP
#     FP = len(pred_boxes) - TP
#
#     precision = TP / (TP + FP) if (TP + FP) > 0 else 0.0
#     recall = TP / (TP + FN) if (TP + FN) > 0 else 0.0
#     accuracy = TP / (TP + FP + FN) if (TP + FP + FN) > 0 else 0.0
#     f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
#     mean_iou = sum(iou_scores) / len(iou_scores) if iou_scores else 0.0
#
#     return {
#         "TP": TP,
#         "FP": FP,
#         "FN": FN,
#         "precision": precision,
#         "recall": recall,
#         "accuracy": accuracy,
#         "f1": f1,
#         "mean_iou": mean_iou,
#         "matches": matches
#     }

from typing import List, Dict

def one_to_one_match(gt_boxes: List[Dict], pred_boxes: List[Dict]):
    matches = []
    iou_scores = []
    matched_pred_ids = set()  # 已经被匹配过的 pred（严格一对一）

    detailed_logs = []

    for gt in gt_boxes:
        best_iou = 0.0
        best_pred = None

        gt_log = {
            "gt_id": gt["id"],
            "all_candidates": [],
            "selected_pred": None
        }

        for pred in pred_boxes:
            if pred["label"] in matched_pred_ids:
                continue

            cur_iou = iou(gt, pred)

            if cur_iou > 0:
                gt_log["all_candidates"].append({
                    "pred_id": pred["label"],
                    "iou": cur_iou
                })

                if cur_iou > best_iou:
                    best_iou = cur_iou
                    best_pred = pred

        if best_pred is not None:
            matches.append({
                "gt_id": gt["id"],
                "pred_id": best_pred["label"],
                "iou": best_iou
            })
            iou_scores.append(best_iou)
            matched_pred_ids.add(best_pred["label"])

            gt_log["selected_pred"] = {
                "pred_id": best_pred["label"],
                "iou": best_iou
            }
        else:
            matches.append({
                "gt_id": gt["id"],
                "pred_id": None,
                "iou": 0.0
            })
            gt_log["selected_pred"] = None

        detailed_logs.append(gt_log)

    TP = len(iou_scores)
    FN = len(gt_boxes) - TP
    FP = len(pred_boxes) - len(matched_pred_ids)

    precision = TP / (TP + FP) if (TP + FP) > 0 else 0.0
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0.0
    accuracy = TP / (TP + FP + FN) if (TP + FP + FN) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    mean_iou = sum(iou_scores) / len(iou_scores) if iou_scores else 0.0

    return {
        "TP": TP,
        "FP": FP,
        "FN": FN,
        "precision": precision,
        "recall": recall,
        "accuracy": accuracy,
        "f1": f1,
        "mean_iou": mean_iou,
        "matches": matches,
        "matching_details": detailed_logs
    }



def count_meaningless_blocks(pred_boxes, folder_idx, file_idx, gray_color, uniform_std_thresh=5.0, gray_dist_thresh=12.0):
    image_path = os.path.join(IMAGE_ROOT, f"{folder_idx}_{file_idx}.png")
    img = Image.open(image_path).convert("RGB")
    img_np = np.array(img)
    gray_color = np.array(gray_color, dtype=np.float32)
    meaningless_count = 0
    for pred in pred_boxes:
        x1, y1, x2, y2 = map(int, pred["bbox_2d"])
        patch = img_np[y1:y2, x1:x2]
        patch_flat = patch.reshape(-1, 3).astype(np.float32)
        mean_color = patch_flat.mean(axis=0)
        color_std = patch_flat.std(axis=0).mean()
        if color_std >= uniform_std_thresh:
            continue
        gray_dist = np.linalg.norm(mean_color - gray_color)
        if gray_dist < gray_dist_thresh:
            continue
        meaningless_count += 1
        print(folder_idx, file_idx, pred["label"], mean_color)
    return meaningless_count, len(pred_boxes)






# =====================================================
# Full evaluation
# =====================================================
def evaluate_all():
    results = []

    total_TP = total_FP = total_FN = 0
    per_file_mean_ious = []
    total_meaningless = 0
    boxes=0
    for folder_idx in sorted([d for d in os.listdir(PRED_ROOT) if d.isdigit()], key=int):
        folder_path = os.path.join(PRED_ROOT, folder_idx)
        for file_idx in sorted([d for d in os.listdir(folder_path) if d.isdigit()], key=int):
            file_path = os.path.join(folder_path, file_idx)

            pred_json = os.path.join(file_path, f"{file_idx}_uied.json")
            index = f"{folder_idx}_{file_idx}"
            # ---------- Load prediction ----------
            with open(pred_json, "r", encoding="utf-8") as f:
                pred_boxes = json.load(f)
            pred_boxes = load_pred_uied_json(pred_json)
            boxes+=len(pred_boxes)

            ref_folder = os.path.join(REF_ROOT, folder_idx)
            ref_json_folder = os.path.join(ref_folder, f"page{file_idx}")
            ref_json = os.path.join(ref_json_folder, "coordinates.json")
            img_path = os.path.join(ref_folder, f"{file_idx}.png")

            if not os.path.exists(ref_json) or not os.path.exists(img_path):
                print(f"[WARN] Missing GT or image for {index}, mean_iou set to 0")
                continue

            # ----------meaningless blocks----------

            meaningless_cnt, total_cnt = count_meaningless_blocks(pred_boxes, folder_idx, file_idx, FIXED_GRAY)
            total_meaningless += meaningless_cnt

            gt_boxes = load_reference_json(ref_json)

            metrics = one_to_one_match(gt_boxes, pred_boxes)

            if metrics["matches"]:
                file_mean_iou = sum([m["iou"] for m in metrics["matches"]]) / len(metrics["matches"])
            else:
                file_mean_iou = 0.0
            per_file_mean_ious.append(file_mean_iou)

            total_TP += metrics["TP"]
            total_FP += metrics["FP"]
            total_FN += metrics["FN"]

            # results.append({
            #     "index": index,
            #     "num_gt": len(gt_boxes),
            #     "num_pred": len(pred_boxes),
            #     **metrics,
            #     "mean_iou": file_mean_iou
            # })
    # ===== Overall metrics =====
    overall_precision = total_TP / (total_TP + total_FP) if (total_TP + total_FP) > 0 else 0.0
    overall_recall = total_TP / (total_TP + total_FN) if (total_TP + total_FN) > 0 else 0.0
    overall_accuracy = total_TP / (total_TP + total_FP + total_FN) if (total_TP + total_FP + total_FN) > 0 else 0.0
    overall_f1 = (2 * overall_precision * overall_recall / (overall_precision + overall_recall)) \
        if (overall_precision + overall_recall) > 0 else 0.0

    overall_mean_iou = sum(per_file_mean_ious) / len(per_file_mean_ious) if per_file_mean_ious else 0.0
    print(boxes)
    print(total_meaningless)
    output = {
        # "overlap_ratio": overlap_ratio,
        # "adjust_ratio": adjust_ratio,
        "overall": {
            "TP": total_TP,
            "FP": total_FP,
            "FN": total_FN,
            "precision": overall_precision,
            "recall": overall_recall,
            "accuracy": overall_accuracy,
            "f1": overall_f1,
            "mean_iou": overall_mean_iou
        },
        #"results": results
    }

    with open(OUTPUT_PATH, "a", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
        f.write(",")

    print(f"[DONE] Evaluation saved to: {OUTPUT_PATH}")
    print(f"{overall_accuracy:.4f}")
    print(f"{overall_precision:.4f}")
    # print(f"{overall_recall:.4f}")
    print(f"{overall_f1:.4f}")
    print(f"{overall_mean_iou:.6f}")



# =====================================================
# Run
# =====================================================

if __name__ == "__main__":
    evaluate_all()
