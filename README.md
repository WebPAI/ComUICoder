# ComUICoder: Component-based Reusable UI Code Generation for Complex Websites via Semantic Segmentation and Element-wise Feedback

Quick links: [Paper](https://arxiv.org/abs/2602.19276) | [Prompts](./ComUICoder/Prompts.py) | [Annotation Guideline](./annotation/) | [Huggingface Dataset](https://huggingface.co/datasets/whale99/ComUIBench)

- ComUICoder: Our framework
- annotation: Annotation guidelines for website selection, UI block annotation and grouping.
- assets: figures for overview and examples

---

## 📜 Introduction

Multimodal Large Language Models (MLLMs) have demonstrated strong performance on the UI-to-code task, which aims to generate UI code from design mock-ups. However, when applied to long and complex websites, they often struggle with fragmented segmentation, redundant code generation for repetitive components, and frequent UI inconsistencies. To systematically investigate and address these challenges, we introduce ComUIBench, a new multi-page complex webpage benchmark with component annotations, designed to evaluate MLLMs’ ability to generate reusable UI code in realistic website scenarios. Building upon this benchmark, we propose ComUICoder, a component-based UI code generation framework that emphasizes semantic-aware segmentation, code reuse, and fine-grained refinement. Specifically, ComUICoder incorporates (1) Hybrid Semantic-aware Block Segmentation for accurate UI semantic coherent block detection, (2) Visual-aware Graph-based Block Merge to consolidate structurally similar components within and across webpages for reusable implementation, and (3) Priority-based Element-wise Feedback to refine generated code and reduce element-level inconsistencies. Extensive experiments demonstrate that ComUICoder significantly improves overall generation quality and code reusability on complex multipage websites.

![overview](./assets/overview.png)


## 🛠️ Setup


### 1. Dataset Preparation

First, download our multipage website dataset from the following link:
[Google Drive Download](https://drive.google.com/file/d/1J64BRvXYAUL0ClT80hP26BHxNYRcgZ4L/view?usp=sharing)

If you want to download the dataset with component annotation, please use [Huggingface Dataset](https://huggingface.co/datasets/whale99/ComUIBench).

After downloading, extract and place the data into the `./multipage_data` directory. Ensure the directory structure follows this format:

```text
ComUICoder/
└── multipage_data/
    ├── 1/                  # Folder Index (e.g., Website 1)
    │   ├── 1.png           # Screenshot of Page 1
    │   ├── 1.html          # HTML source of Page 1
    │   ├── 2.png           
    │   └── ...
    ├── 2/                  # Folder Index (e.g., Website 2)
    │   ├── 1.png
    │   └── ...
    └── ...
```
### 2. Environment Setup
We recommend creating a new Python environment to avoid conflicts with your system packages. To install all necessary Python dependencies, run the following command in your terminal: `pip install -r requirements.txt`

Taking screenshots and running evaluations also need to install browsers `playwright install`

### 3. Frontend Setup (Vue)
Run the following commands:
```
cd my-vue-app
npm install
```
This command will automatically create a `node_modules/` directory and install all required packages listed in package.json


## 📖 Running

[comment]: <> (Follow the instructions below to set up the dataset and environment to run ComUICoder.)

[comment]: <> (### 3. Running ComUICoder)

[comment]: <> (Follow these steps to configure and execute the code generation pipeline:)

### Step 1: Configuration
Open `config.py` and update the local paths to match your environment. Ensure you also set your LLM API Key correctly.

### Step 2: API Client Setup
Open `APICall.py` and modify the client configuration (e.g., base URL) to match your service provider.


### Step 3: Web Driver Install

Install the firefox web driver [geckodriver](https://github.com/mozilla/geckodriver) and put it into the folder `ComUICoder/Tool`


### Step 4: Start the UI Review Server
ComUICoder utilizes a web-based interface for visualizing and providing feedback. Start the development server by running:
```
cd my-vue-app
npm run dev
```
Note: npm run dev starts the local development server, allowing the multimodal feedback loop to communicate between the code and the UI.

### Step 5: Execute Main Pipeline
Run `main.py` to start the component-based code generation process


## 📈 Evaluation

To evaluate your results, follow these steps:
### Step 0: Environment Setup
To install all necessary Python dependencies for evaluation, run the following command in your terminal: 
```
cd eval
pip install -r requirements.txt
```

### Step 1: Create a prediction folder
This folder should contain only the generated images and their corresponding HTML files.

### Step 2: Create a groundtruth folder
This folder should contain only the ground truth images and their corresponding HTML files.

### Step 3: Copy HTML files
You also need to copy the HTML files into a separate folder. For reference, see the comment on line 63 in `multi_processing_eval.py`.

### Step 4: Update paths in multi_processing_eval.py

1. `result_path`: Evaluation results will be saved in this path.

2. `orig_reference_dir`: Set this to the folder containing your ground truth files.

3. `test_dirs`: Set this to the folder containing predicted files.

### Step 5: Run evaluation
After setting up the folders and paths, run the following commands to perform the evaluation:
```
cd eval
run Design2Code/metrics/multi_processing_eval.py
```


## 🧩 Examples


### Generation Example

Here are three webpage examples generated by ComUICoder. The first row is the segmentation results and the second row is the generation results.

UICopilot yields inaccurate bounding boxes, while DCGen, LatCoder, and LayoutCoder tend to over-fragment semantically coherent UI blocks (e.g., the footer) or produce meaningless regions (e.g., blank blocks). In contrast, ComUICoder accurately identifies semantically coherent blocks. 
Baseline methods exhibit noticeable inconsistencies in layout, size, color, and element positioning, whereas ComUICoder largely alleviates these issues by leveraging high-quality HSBS segmentation and fine-grained PEF feedback.


![generation_example1](./assets/generation_example1.png)
![generation_example1](./assets/generation_example2-1.png)
![generation_example1](./assets/generation_example2-2.png)
![generation_example1](./assets/generation_example3-1.png)
![generation_example1](./assets/generation_example3-2.png)


### FeedBack Example

Without feedback (b), the generated webpage exhibits multiple critical defects: wrong alignment in the header section where the three feature cards are mispositioned, missing elements in the pricing table, wrong size of the call-toaction button (“See a Demo”), and missing pagination elements at the bottom of the feature comparison table. These issues significantly degrade the visual fidelity and functional completeness of

the generated webpage. In contrast, when the feedback mechanism is activated (c), ComUICoder successfully corrects all identified defects, producing a webpage that achieves perfect alignment with the ground truth. The header cards are properly positioned, all pricing table elements are present, the call-to-action button displays the correct size and styling, and pagination controls are fully rendered. This case study demonstrates that our feedback mechanism effectively identifies and rectifies generation errors, substantially improving the overall quality and accuracy of the generated UI code.

![feeback_example](./assets/feedback_example.png)

## Baseline Methods

For baseline methods, we use the official implementations based on their code repo:
[WebCoder-1B](https://huggingface.co/xcodemind/webcoder/tree/main)
[WebSight-8B](https://huggingface.co/HuggingFaceM4/VLM_WebSight_finetuned)
[Design2Code](https://github.com/NoviScl/Design2Code)
[UICopilot](https://github.com/CGCL-codes/naturalcc/tree/main/examples/uicopilot)
[DCGen](https://github.com/WebPAI/DCGen)
[LatCoder](https://github.com/CGCL-codes/naturalcc/tree/main/examples/latcoder)
[LayoutCoder](https://github.com/ay7u1009/LayoutCoder)

## 🔥 Citation

```
@inproceedings{xiao2026comuicoder,
    author = {Xiao, Jingyu and Qin, Jiantong and Li, Shuoqi and Lam, Man Ho and Wan, Yuxuan and Huang, Jen-tse and Huo, Yintong and Lyu, Michael R.},
    title = {Component-based Reusable UI Code Generation for Complex Websites via Semantic Segmentation and Fine-grained Feedback},
    year = {2026},
    isbn = {9798400722592},
    publisher = {Association for Computing Machinery},
    address = {New York, NY, USA},
    url = {https://doi.org/10.1145/3770855.3817689},
    doi = {10.1145/3770855.3817689},
    booktitle = {Proceedings of the 32nd ACM SIGKDD Conference on Knowledge Discovery and Data Mining V.2},
    pages = {5638–5649},
    numpages = {12},
    keywords = {code generation, mllms, web development},
    location = {Republic of Korea},
    series = {KDD '26}
}
```
