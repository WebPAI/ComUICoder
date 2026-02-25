import sys
sys.setrecursionlimit(10000)

from visual_score import visual_eval_v3_multi
from multiprocessing import Pool
import contextlib, joblib
from joblib import Parallel, delayed
from tqdm import tqdm
import numpy as np
import json
import os
import shutil

@contextlib.contextmanager
def tqdm_joblib(tqdm_object):
    """Context manager to patch joblib to report into tqdm progress bar given as argument"""
    class TqdmBatchCompletionCallback(joblib.parallel.BatchCompletionCallBack):
        def __call__(self, *args, **kwargs):
            tqdm_object.update(n=self.batch_size)
            return super().__call__(*args, **kwargs)

    old_batch_callback = joblib.parallel.BatchCompletionCallBack
    joblib.parallel.BatchCompletionCallBack = TqdmBatchCompletionCallback
    try:
        yield tqdm_object
    finally:
        joblib.parallel.BatchCompletionCallBack = old_batch_callback
        tqdm_object.close()


def print_multi_score(multi_score):
    _, final_size_score, final_matched_text_score, final_position_score, final_text_color_score, final_clip_score, \
        clip_score, ssim_score, mae_score, tree_bleu_score = multi_score
    print(f"{final_size_score:.4f}")
    print(f"{final_matched_text_score:.4f}")
    print(f"{final_position_score:.4f}")
    print(f"{final_text_color_score:.4f}")
    print(f"{final_clip_score:.4f}")
    print(f"{clip_score:.4f}")
    print(f"{ssim_score:.4f}")
    print(f"{mae_score:.4f}")
    print(f"{tree_bleu_score:.4f}")
    print()
    # print()
    # print("Block-Match: ", final_size_score)
    # print("Block-Text: ", final_matched_text_score)
    # print("Block-Position: ", final_position_score)
    # print("Block-Color: ", final_text_color_score)
    # print("Block-CLIP: ", final_clip_score)
    # print("CLIP: ", clip_score)
    # print("SSIM: ", ssim_score)
    # print("MAE SCORE: ", mae_score)
    # print("Tree Bleu: ", tree_bleu_score)
    # print("--------------------------------\n")

if __name__ == "__main__":
    debug = False
    multiprocessing = True
    result_path = "eval_results.json"
    orig_reference_dir = r"D:\py_code\fyp\data_multipage"
    eval_name = "testset_final"

    # copy the original reference directory to a new directory
    # because we will be creating new screenshots
    reference_dir = "..\\testset_final_" + eval_name
    os.makedirs(reference_dir, exist_ok=True)
    for filename in os.listdir(orig_reference_dir):
        if filename.endswith(".html") or filename == "rick.jpg":
            shutil.copy(os.path.join(orig_reference_dir, filename), os.path.join(reference_dir, filename))
    print ("copied original reference directory to ", reference_dir)

    test_dirs = {
        # "VueGen": r"D:\py_code\fyp\VueGen\testing\test",
        # "ours": r"D:\py_code\fyp\VueGen\output_e2e\comp",
        "d2c": r"D:\py_code\fyp\Design2Code\comp_aug"
    }

    file_name_list = []

    ## check if the file is in all prediction directories
    for filename in os.listdir(reference_dir):
        if filename.endswith(".html"):
            if all([os.path.exists(os.path.join(test_dirs[key], filename)) for key in test_dirs]):
                file_name_list.append(filename)

    print ("total #egs: ", len(file_name_list))

    input_lists = []
    for filename in file_name_list:

        input_pred_list = [os.path.join(test_dirs[key], filename) for key in test_dirs]
        original = os.path.join(reference_dir, filename)

        input_list = [input_pred_list, original]
        input_lists.append(input_list)

    # print ("input_list: ", input_lists)
    if multiprocessing:
        with tqdm_joblib(tqdm(total=len(input_lists))) as progress_bar:
            return_score_lists = list(tqdm(Parallel(n_jobs=8)(delayed(visual_eval_v3_multi)(input_list, log_path=result_path, debug=debug) for input_list in input_lists), total=len(input_lists)))
    else:
        return_score_lists = []
        for input_list in tqdm(input_lists):
            return_score_list = visual_eval_v3_multi(input_list, log_path=result_path, debug=debug)
            return_score_lists.append(return_score_list)
        # print ("return lists: ", return_score_lists)

    res_dict = {}
    for key in test_dirs:
        res_dict[key] = {}

    for i, filename in enumerate(file_name_list):
        idx = 0
        return_score_list = return_score_lists[i]
        # print ("return score list: ", return_score_list)
        if return_score_list:
            for key in test_dirs:
                if multiprocessing:
                    matched, final_score, multi_score, whole_img_score = return_score_list[idx]
                else:
                    matched = return_score_list[idx][0]
                    final_score = return_score_list[idx][1]
                    multi_score = return_score_list[idx][2]
                    whole_img_score = return_score_list[idx][3]
                idx += 1
                current_score = [final_score] + [item for item in multi_score] + [item for item in whole_img_score]
                res_dict[key][filename] = current_score
        else:
            print (filename + " didn't get a score")
            for key in test_dirs:
                res_dict[key][filename] = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]

    # ## cache all scores
    # with open(r"D:\py_code\fyp\Design2Code\Design2Code\metrics\res_dict_{}.json".format(eval_name), "w") as f:
    #     json.dump(res_dict, f, indent=4)

    for key in test_dirs:
        print(key)
        values = list(res_dict[key].values())
        # print (values)
        current_res = np.mean(np.array(values), axis=0)
        # print(current_res)
        print_multi_score(current_res)
