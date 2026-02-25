import os
import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
from difflib import SequenceMatcher
from utils import remove_and_rename
from uied_detection import detect_widgets_uied
from report_generation import generate_mllm_instructions, generate_enhanced_mllm_instructions, generate_detailed_report


def extract_code_snippet(vue_code: str, search_text: str, context_lines: int = 3) -> str:
    """Extract code snippet around the search text."""
    if not vue_code or not search_text:
        return ""

    lines = vue_code.split('\n')
    for i, line in enumerate(lines):
        if search_text.lower() in line.lower():
            start = max(0, i - context_lines)
            end = min(len(lines), i + context_lines + 1)
            return '\n'.join(lines[start:end])

    return ""


class FeedBacker:
    def __init__(self, gt_image_path, gen_image_path, output_dir):
        self.gt_image_path = gt_image_path
        self.gen_image_path = gen_image_path
        self.output_dir = output_dir
        self.gt_widgets = {}
        self.gen_widgets = {}
        self.gen_image = None
        self.gt_image = None

        # if output_dir is None:
        #     output_dir = os.path.dirname(gt_image_path)

    def generate_reports(self, inconsistencies):
        report = generate_detailed_report(inconsistencies)
        with open(f"{self.output_dir}/inconsistency_report.txt", "w", encoding="utf-8") as f:
            f.write(report)

        instructions = generate_mllm_instructions(inconsistencies)
        print("=== Standard Instructions ===")
        print(instructions)

        # Enhanced instructions with context
        enhanced_instructions = generate_enhanced_mllm_instructions(
            inconsistencies,
            include_context=True,
            include_severity=True
        )
        print("\n=== Enhanced Instructions ===")
        print(enhanced_instructions)

        # Save to file
        with open(f"{self.output_dir}/mllm_instructions.txt", "w", encoding="utf-8") as f:
            f.write(enhanced_instructions)

    def draw_issue_bbox(self, image: np.ndarray, bbox, issue_id: int, num_issues: int,
                        label_prefix: str = ""):
        """
        Draw a red bounding box with issue ID on the image.

        Args:
            image: The image to draw on (modified in place)
            bbox: Bounding box object with x1, y1, x2, y2 attributes
            issue_id: The issue number to display
            num_issues: Number of issues for this widget (affects label)
            label_prefix: Prefix for the label (e.g., "MISSING", "EXTRA", "FIX", "REF")
        """
        # Red color for issues
        color = (0, 0, 255)  # BGR format: pure red
        thickness = 3

        # Draw rectangle
        cv2.rectangle(image,
                      (int(bbox.x1), int(bbox.y1)),
                      (int(bbox.x2), int(bbox.y2)),
                      color, thickness)

        # Prepare label text
        if label_prefix:
            label = f"{label_prefix} #{issue_id}"
        else:
            label = f"#{issue_id}"

        if num_issues > 1:
            label += f" ({num_issues})"

        # Calculate text size and position
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.7
        font_thickness = 2
        text_size = cv2.getTextSize(label, font, font_scale, font_thickness)[0]

        # Position label at top-left of bbox with background
        label_x = int(bbox.x1)
        label_y = int(bbox.y1) - 10

        # Ensure label is within image bounds
        if label_y < text_size[1] + 10:
            label_y = int(bbox.y1) + text_size[1] + 10

        # Draw background rectangle for text
        bg_x1 = label_x
        bg_y1 = label_y - text_size[1] - 5
        bg_x2 = label_x + text_size[0] + 10
        bg_y2 = label_y + 5

        cv2.rectangle(image, (bg_x1, bg_y1), (bg_x2, bg_y2), color, -1)

        # Draw text in white
        cv2.putText(image, label, (label_x + 5, label_y),
                    font, font_scale, (255, 255, 255), font_thickness)

    # def draw_issue_bbox(self, image: np.ndarray, bbox, issue_id: int, num_issues: int):
    #     """
    #     Draw a red bounding box with issue ID on the image.
    #
    #     Args:
    #         image: The image to draw on (modified in place)
    #         bbox: Bounding box object with x1, y1, x2, y2 attributes
    #         issue_id: The issue number to display
    #         num_issues: Number of issues for this widget (affects color intensity)
    #     """
    #     # Red color with intensity based on number of issues
    #     color = (0, 0, 255)  # BGR format: pure red
    #     thickness = 3
    #
    #     # Draw rectangle
    #     cv2.rectangle(image,
    #                   (int(bbox.x1), int(bbox.y1)),
    #                   (int(bbox.x2), int(bbox.y2)),
    #                   color, thickness)
    #
    #     # Prepare label text
    #     label = f"#{issue_id}"
    #     if num_issues > 1:
    #         label += f" ({num_issues} issues)"
    #
    #     # Calculate text size and position
    #     font = cv2.FONT_HERSHEY_SIMPLEX
    #     font_scale = 0.8
    #     font_thickness = 2
    #     text_size = cv2.getTextSize(label, font, font_scale, font_thickness)[0]
    #
    #     # Position label at top-left of bbox with background
    #     label_x = int(bbox.x1)
    #     label_y = int(bbox.y1) - 10
    #
    #     # Ensure label is within image bounds
    #     if label_y < text_size[1] + 10:
    #         label_y = int(bbox.y1) + text_size[1] + 10
    #
    #     # Draw background rectangle for text
    #     bg_x1 = label_x
    #     bg_y1 = label_y - text_size[1] - 5
    #     bg_x2 = label_x + text_size[0] + 10
    #     bg_y2 = label_y + 5
    #
    #     cv2.rectangle(image, (bg_x1, bg_y1), (bg_x2, bg_y2), color, -1)
    #
    #     # Draw text in white
    #     cv2.putText(image, label, (label_x + 5, label_y),
    #                 font, font_scale, (255, 255, 255), font_thickness)

    def run_uied(self) -> Dict:
        """
        Evaluate a single component using UIED detection.
        Args:
            gt_image_path: Path to ground truth image
            generated_image_path: Path to generated screenshot
            vue_code_path: Path to Vue code file
            output_dir: Output directory for UIED results and inconsistency report
        Returns:
            Evaluation result dictionary with match_score and widget info
        """

        self.gt_image = cv2.imread(self.gt_image_path)
        self.gen_image = cv2.imread(self.gen_image_path) if os.path.exists(self.gen_image_path) else None

        if self.gt_image is None:
            print(f"Failed to load GT image: {self.gt_image_path}")
            return None

        if self.gen_image is None:
            print(f"Failed to load generated image: {self.gen_image_path}")
            return {'match_score': 0.0, 'gt_widgets': {}, 'gen_widgets': {}, 'inconsistencies': []}

        # uied_dir=os.path.join(self.output_dir,"uied")
        # if os.path.exists(uied_dir):
        #     print(f"UIED result has already existed, loading...")

        print(f"  Running UIED on GT image...")
        self.gt_widgets = detect_widgets_uied(self.gt_image_path, output_dir=self.output_dir, granularity='medium',
                                              merge_threshold=10)
        print(f"  Running UIED on Generated image...")
        self.gen_widgets = detect_widgets_uied(self.gen_image_path, output_dir=self.output_dir, granularity='medium',
                                               merge_threshold=10)
        remove_and_rename(self.output_dir)
        print(f"  GT widgets: {len(self.gt_widgets)}, Gen widgets: {len(self.gen_widgets)}")


    def find_inconsistencies(self, vue_code_path: str = None) -> List[Dict]:
        """
        Find inconsistencies between GT and generated widgets.
        Groups multiple issues for the same matched widget pair.
        Also detects unmatched GT widgets that need to be added.
        """

        gt_shape = self.gt_image.shape[:2]
        gen_shape = self.gen_image.shape[:2]

        inconsistencies = []
        vue_code = ""
        if vue_code_path and os.path.exists(vue_code_path):
            with open(vue_code_path, 'r', encoding='utf-8') as f:
                vue_code = f.read()

        matched_gen_ids = set()
        matched_gt_ids = set()  # Track which GT widgets have been matched
        issue_counter = 1  # Global issue counter for numbering

        for gt_id, gt_widget in self.gt_widgets.items():
            gt_texts = gt_widget.texts if hasattr(gt_widget, 'texts') else []
            gt_text = ' '.join(gt_texts).strip()
            gt_bbox = gt_widget.bbox

            # Normalize GT bbox
            gt_cx = (gt_bbox.x1 + gt_bbox.x2) / 2 / gt_shape[1]
            gt_cy = (gt_bbox.y1 + gt_bbox.y2) / 2 / gt_shape[0]
            gt_w = (gt_bbox.x2 - gt_bbox.x1) / gt_shape[1]
            gt_h = (gt_bbox.y2 - gt_bbox.y1) / gt_shape[0]

            best_match = None
            best_score = 0.0

            has_text = bool(gt_text)

            for gen_id, gen_widget in self.gen_widgets.items():
                gen_texts = gen_widget.texts if hasattr(gen_widget, 'texts') else []
                gen_text = ' '.join(gen_texts).strip()
                gen_bbox = gen_widget.bbox

                # Normalize gen bbox
                gen_cx = (gen_bbox.x1 + gen_bbox.x2) / 2 / gen_shape[1]
                gen_cy = (gen_bbox.y1 + gen_bbox.y2) / 2 / gen_shape[0]
                gen_w = (gen_bbox.x2 - gen_bbox.x1) / gen_shape[1]
                gen_h = (gen_bbox.y2 - gen_bbox.y1) / gen_shape[0]

                if has_text:
                    # For widgets with text, primarily match by text
                    if gen_text:
                        text_sim = SequenceMatcher(None, gt_text.lower(), gen_text.lower()).ratio()
                    else:
                        text_sim = 0.0
                    match_score = text_sim
                else:
                    # For widgets without text, match by position and size
                    # Position similarity
                    pos_dist = ((gt_cx - gen_cx) ** 2 + (gt_cy - gen_cy) ** 2) ** 0.5
                    pos_sim = max(0, 1 - pos_dist * 2)

                    # Size similarity
                    w_ratio = min(gt_w, gen_w) / max(gt_w, gen_w) if max(gt_w, gen_w) > 0 else 0
                    h_ratio = min(gt_h, gen_h) / max(gt_h, gen_h) if max(gt_h, gen_h) > 0 else 0
                    size_sim = (w_ratio + h_ratio) / 2

                    # Combined score for non-text widgets
                    match_score = 0.6 * pos_sim + 0.4 * size_sim

                if match_score > best_score:
                    best_score = match_score
                    best_match = {
                        'gen_id': gen_id,
                        'gen_widget': gen_widget,
                        'gen_text': gen_text,
                        'score': match_score,
                        'gen_cx': gen_cx,
                        'gen_cy': gen_cy,
                        'gen_w': gen_w,
                        'gen_h': gen_h
                    }

            # Check if match is good enough
            match_threshold = 0.3 if has_text else 0.5

            if best_match is None or best_score < match_threshold:
                # This GT widget will be handled in the "unmatched GT widgets" section below
                # Do not create issue here, just continue
                pass
            else:
                # Found a match, mark both as matched
                matched_gen_ids.add(best_match['gen_id'])
                matched_gt_ids.add(gt_id)

                gen_widget = best_match['gen_widget']
                gen_text = best_match['gen_text']
                gen_bbox = gen_widget.bbox

                # Collect all issues for this matched pair
                issues_list = []

                text_sim_threshold = 0.7
                # Check text mismatch (only for widgets with text)
                if has_text and gen_text:
                    text_sim = SequenceMatcher(None, gt_text.lower(), gen_text.lower()).ratio()
                    if text_sim < text_sim_threshold:
                        issues_list.append({
                            'type': 'TEXT_MISMATCH',
                            'description': f"Text mismatch: expected '{gt_text}', got '{gen_text}'",
                            'severity': 'MEDIUM',
                            'details': {
                                'expected': gt_text,
                                'actual': gen_text,
                                'similarity': text_sim
                            }
                        })
                elif has_text and not gen_text:
                    issues_list.append({
                        'type': 'TEXT_MISMATCH',
                        'description': f"Text missing: expected '{gt_text}', got empty",
                        'severity': 'HIGH',
                        'details': {
                            'expected': gt_text,
                            'actual': '',
                            'similarity': 0.0
                        }
                    })

                # Check position mismatch
                pos_dist = ((gt_cx - best_match['gen_cx']) ** 2 + (gt_cy - best_match['gen_cy']) ** 2) ** 0.5
                if pos_dist > 0.05:  # 5% threshold
                    issues_list.append({
                        'type': 'POSITION_MISMATCH',
                        'description': f"Position error: {pos_dist:.2%} distance from expected",
                        'severity': 'MEDIUM' if pos_dist < 0.15 else 'HIGH',
                        'details': {
                            'expected_position': (gt_cx, gt_cy),
                            'actual_position': (best_match['gen_cx'], best_match['gen_cy']),
                            'distance': pos_dist
                        }
                    })

                # Check size mismatch
                w_diff = abs(gt_w - best_match['gen_w']) / max(gt_w, best_match['gen_w']) if max(gt_w, best_match[
                    'gen_w']) > 0 else 0
                h_diff = abs(gt_h - best_match['gen_h']) / max(gt_h, best_match['gen_h']) if max(gt_h, best_match[
                    'gen_h']) > 0 else 0

                if w_diff > 0.3 or h_diff > 0.3:  # 30% threshold
                    issues_list.append({
                        'type': 'SIZE_MISMATCH',
                        'description': f"Size error: width {w_diff:.1%}, height {h_diff:.1%}",
                        'severity': 'MEDIUM' if (w_diff < 0.3 and h_diff < 0.3) else 'HIGH',
                        'details': {
                            'expected_size': (gt_w, gt_h),
                            'actual_size': (best_match['gen_w'], best_match['gen_h']),
                            'width_diff': w_diff,
                            'height_diff': h_diff
                        }
                    })

                # If there are any issues, create an issue group
                if issues_list:
                    issue_group = {
                        'issue_id': issue_counter,
                        'match_type': 'MATCHED_WITH_ISSUES',
                        'gt_text': gt_text,
                        'gen_text': gen_text,
                        'gt_bbox': [gt_bbox.x1, gt_bbox.y1, gt_bbox.x2, gt_bbox.y2],
                        'gen_bbox': [gen_bbox.x1, gen_bbox.y1, gen_bbox.x2, gen_bbox.y2],
                        'issues': issues_list,
                        'vue_code_snippet': extract_code_snippet(vue_code, gen_text or gt_text) if (
                                gen_text or gt_text) else None
                    }
                    inconsistencies.append(issue_group)

                    # Draw bounding box on both images
                    if self.gen_image is not None:
                        self.draw_issue_bbox(self.gen_image, gen_bbox, issue_counter, len(issues_list),
                                             label_prefix="FIX")

                    if self.gt_image is not None:
                        self.draw_issue_bbox(self.gt_image, gt_bbox, issue_counter, len(issues_list),
                                             label_prefix="REF")

                    issue_counter += 1

        # Check for unmatched widgets in ground truth (widgets that need to be added to generated)
        for gt_id, gt_widget in self.gt_widgets.items():
            if gt_id in matched_gt_ids:
                continue  # Already matched, skip

            gt_texts = gt_widget.texts if hasattr(gt_widget, 'texts') else []
            gt_text = ' '.join(gt_texts).strip()
            gt_bbox = gt_widget.bbox

            # Normalize GT bbox for display
            gt_cx = (gt_bbox.x1 + gt_bbox.x2) / 2 / gt_shape[1]
            gt_cy = (gt_bbox.y1 + gt_bbox.y2) / 2 / gt_shape[0]

            issue_group = {
                'issue_id': issue_counter,
                'match_type': 'MISSING',
                'gt_text': gt_text,
                'gen_text': '',
                'gt_bbox': [gt_bbox.x1, gt_bbox.y1, gt_bbox.x2, gt_bbox.y2],
                'gen_bbox': None,
                'issues': [{
                    'type': 'MISSING',
                    'description': f"Widget with text '{gt_text}' is missing in generated output" if gt_text else f"Widget at position ({gt_cx:.2f}, {gt_cy:.2f}) is missing in generated output",
                    'severity': 'HIGH'
                }],
                'vue_code_snippet': extract_code_snippet(vue_code, gt_text) if gt_text else None
            }
            inconsistencies.append(issue_group)

            # Draw bbox on GT image to show what needs to be added to generated
            if self.gt_image is not None:
                self.draw_issue_bbox(self.gt_image, gt_bbox, issue_counter, 1,
                                     label_prefix="MISSING")

            issue_counter += 1

        # Check for extra widgets in generated output (not in GT)
        for gen_id, gen_widget in self.gen_widgets.items():
            if gen_id in matched_gen_ids:
                continue

            gen_texts = gen_widget.texts if hasattr(gen_widget, 'texts') else []
            gen_text = ' '.join(gen_texts).strip()
            gen_bbox = gen_widget.bbox

            issue_group = {
                'issue_id': issue_counter,
                'match_type': 'EXTRA',
                'gt_text': '',
                'gen_text': gen_text,
                'gt_bbox': None,
                'gen_bbox': [gen_bbox.x1, gen_bbox.y1, gen_bbox.x2, gen_bbox.y2],
                'issues': [{
                    'type': 'EXTRA',
                    'description': f"Extra widget with text '{gen_text}' not in GT" if gen_text else f"Extra widget at position not in GT",
                    'severity': 'MEDIUM'
                }],
                'vue_code_snippet': extract_code_snippet(vue_code, gen_text) if gen_text else None
            }
            inconsistencies.append(issue_group)

            # Draw bounding box on generated image only (since it's not in GT)
            if self.gen_image is not None:
                self.draw_issue_bbox(self.gen_image, gen_bbox, issue_counter, 1,
                                     label_prefix="EXTRA")

            issue_counter += 1

        # Save annotated images
        annotated_gen_image_path = self.gen_image_path.replace("gen.png", "anno_gen.png")
        if self.gen_image is not None:
            cv2.imwrite(annotated_gen_image_path, self.gen_image)
            print(f"Annotated gen image saved to: {annotated_gen_image_path}")

        annotated_gt_image_path = self.gt_image_path.replace("gt.png", "anno_gt.png")
        if self.gt_image is not None:
            cv2.imwrite(annotated_gt_image_path, self.gt_image)
            print(f"Annotated gt image saved to: {annotated_gt_image_path}")

        return inconsistencies
