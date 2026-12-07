# Start here: using your project in VS Code (with Claude Code)

Preview this page nicely: press `Ctrl+Shift+V` while it is open.

## 1. Open the project (every time)
Double-click **`OPEN_MAJOR_PROJECT_IN_VSCODE.bat`** in `D:\major project`.
(If it says VS Code was not found: open VS Code, then *File > Open Workspace from File...* and choose `MAJOR_PROJECT.code-workspace`.)

The left sidebar (the **Explorer**, `Ctrl+Shift+E`) now shows six numbered sections:

| Section in the sidebar | Real folder | What is inside |
|---|---|---|
| `0_ROOT_guides_and_maps` | `D:\major project` | this guide, `CLAUDE.md`, folder map, the PDF report, `phase2.pptx` |
| **`1_TRAINED_MODELS`** | `trained_models` | **every trained model**, `MODELS_INDEX.md`, `try_model.py` |
| `2_vitals_reading_A_B_C` | `vitals_monitor_reading` | training code for Models A and B, the whole pipeline, robot link, datasets, the Python environment |
| `3_corridor_obstacle_detector` | `obstacle_detection_corridor` | obstacle detector: dataset builder, training, results |
| `4_robot_design_CAD` | `design` | robot CAD (STEP files), drawings, drilling templates |
| `5_project_docs` | `project_docs` | all notes and results (model A, B, C, hardware, plans) |

## 2. First time only: install the extensions
VS Code shows a pop-up "Do you want to install the recommended extensions?". Click **Install**. That adds **Python**, **Python Debugger** and **Claude Code**.
If you missed it: `Ctrl+Shift+X`, search the name, click Install. Or double-click `INSTALL_CLAUDE_CODE_IN_VSCODE.bat` to install Claude Code in one step.

Check the Python environment: bottom-right of VS Code must show `venv_yolo`.
If not: `Ctrl+Shift+P`, type `Python: Select Interpreter`, choose `...\00_shared_environment\venv_yolo\Scripts\python.exe`.
This one environment (with PyTorch, Ultralytics, EasyOCR) is used for **everything**.

## 3. Where is each trained model?
Open `1_TRAINED_MODELS` and read **`MODELS_INDEX.md`** first. In short:

| You want | Open |
|---|---|
| Model A (finds the monitor screen) | `01_vitals_screen_detector_A\A_v2_..._DEFAULT.pt` (v1 is the older one) |
| Model B (finds the number boxes) | `02_vitals_region_detector_B\B_v2_..._DEFAULT.pt` |
| Model C (reads digits) | no weights, it is EasyOCR: `2_vitals_reading_A_B_C\04_pipeline_A_plus_B\vital_reader.py` |
| Obstacle detector | `04_corridor_obstacle_detector\obstacle_v1_yolov8n.pt` |

A `.pt` file is binary, so VS Code cannot show it as text. You *run* it instead (next section).
The training code, datasets and accuracy plots stay in the original folders (2_ and 3_). Do **not** move or rename them: the launchers find each other by path.

## 4. How to run things
**A. Try one model quickly (best for learning and for showing your professor)**
1. Press **`F5`** (or click the Run and Debug icon on the left, the triangle with a bug).
2. In the drop-down at the top choose **A. Try ONE trained model**, press the green triangle.
3. Pick the model (A2, B2, OBS ...). Type a picture path, or press Enter on an empty box to use the demo photos.
4. Pictures with the boxes drawn are saved in `trained_models\_try_output\<model>\`. Open them by clicking.

**B. Run the whole system (A then B then C) on the demo photos**
Run and Debug drop-down: **C. Whole vitals system**. Or double-click `vitals_monitor_reading\04_pipeline_A_plus_B\demo_pipeline.bat`.
Other entries in the same drop-down: your own image (D), live webcam (E), obstacle detector evaluation (F), laptop vision server for the robot (G).

**C. Run any single Python file**
Open it, then click the **triangle at the top right** of the editor. Or open the terminal (`` Ctrl+` ``) and type, for example:
```
python trained_models\try_model.py B2
```
**D. Run a `.bat` file**
Double-click it in Windows File Explorer. Or in the VS Code terminal type its name, for example `.\demo_pipeline.bat`.
Training `.bat` files (`run_model_a2.bat`, `run_obstacle.bat`) take hours on your GPU: do not start them by accident.

## 5. Claude Code inside VS Code
1. Make sure the extension is installed (step 2). Needs VS Code 1.94 or newer (*Help > About*).
2. Open Claude Code: click the **orange spark icon** at the top right of the editor (a file must be open), or the **Claude Code** button in the bottom-right status bar, or `Ctrl+Shift+P` then "Claude Code".
3. First time: choose a sign-in method and finish in the browser (your normal Claude account is enough).
4. It now sits in a panel beside your code. It automatically reads **`CLAUDE.md`** in `D:\major project`, which explains this whole project, so you do not have to repeat yourself.

Useful habits:
- Type `@` and a file name to point Claude at a file, for example *"explain @pipeline_ab.py in simple words"*.
- Select some code and press `Alt+K` to attach those exact lines.
- Right-click a file in the Explorer, then **Claude Code: Add to Chat**.
- `Alt+Y` jumps between your editor and the Claude box. `Shift+Alt+Y` opens it in a new tab.
- By default Claude asks before it edits a file or runs a command. Read what it proposes and accept only if it makes sense to you.
- Good first questions: *"Where is the code that picks Model A v2?"*, *"What does try_model.py do, line by line?"*, *"Why is chair detection weak and how do I fix it?"*
- Keep `CLAUDE.md` current: when something important changes (a retrain, a new model), ask Claude to update it.

## 6. If something goes wrong
| Problem | Fix |
|---|---|
| `No module named ultralytics` (or torch, easyocr) | Wrong Python. Select the `venv_yolo` interpreter (step 2). |
| Terminal says `python` not found | Close the terminal, open a new one (`` Ctrl+Shift+` ``). The workspace adds `venv_yolo` automatically. |
| Folder looks empty or sections missing | Close VS Code and open it with `OPEN_MAJOR_PROJECT_IN_VSCODE.bat`, not with *Open Folder*. |
| Claude spark icon missing | Restart VS Code, or `Ctrl+Shift+P` then **Developer: Reload Window**. |
| Weights copies look old after retraining | Double-click `trained_models\refresh_copies.bat`. |

## 7. Honest notes
- The scripts `try_model.py` and `inspect_all_models.py` were checked for syntax and for their path logic, but they could not be run on a real GPU while being prepared. Your first run on the laptop is their real test; if it errors, paste the last lines into Claude Code.
- The pipeline and launchers still read the weights from their original folders. The copies in `trained_models` are for finding, trying and showing models.
