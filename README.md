<p align="center">
  <img src="fig/warprediction_banner.jpg" alt="WarPrediction — 3D WWII Global Strategy & AI Predictive Diplomacy Simulator" width="100%">
</p>

# WarPrediction — Local LLM & 3D Geopolitical War Room Simulation

[![Code License](https://img.shields.io/badge/Code%20License-Apache_2.0-green.svg)](LICENSE)
[![Original Paper](https://img.shields.io/badge/Paper-arXiv:2311.17227-red)](https://arxiv.org/abs/2311.17227)
[![3D Engine](https://img.shields.io/badge/3D_Viewer-Three.js_r128-blue.svg)](#3d-war-room-visualizers)
[![Local LLM](https://img.shields.io/badge/LLM-Ollama_Qwen_2.5-amber.svg)](#running-locally-with-ollama)

**WarPrediction** is an enhanced, local-LLM-ready fork of **WarAgent** (LLM-powered multi-agent simulation of World Wars), extended to run natively on **open-weight LLMs via Ollama** (6 GB+ GPUs or Google Colab T4/L4/A100) as well as Cloud APIs, featuring **Realpolitik diplomacy**, **Military Alliance vs. Non-Intervention Treaty mechanics**, **final secret ballot (`X / 0 / Y`)**, **multi-factor WWII Power Ranking**, and **three interactive Three.js 3D War Room visualizers**.

---

## Key Enhancements Over Original WarAgent

### 1. Local LLM & Ollama Integration (`src/building_blocks/model.py`, `agent.py`, `secretary.py`)
- **OpenAI-compatible local endpoint** (`--base_url`, `--api_key`, default `http://localhost:11434/v1`) tested with **Qwen 2.5 (7B / 14B / 32B)**.
- **Robust JSON extraction & auto-normalization**: parses `json.loads` before regex fallbacks, strips `<think>` blocks, and normalizes `Send Message`, `Publish ...`, and single-string country inputs to avoid format-check deadlocks.
- **Anti-loop safeguards**: caps format retries (`format_check_times`) with safe `Wait without Action` fallback and uses a **4-day sliding history window** (`construct_action_history`) to prevent prompt bloat and echo loops.
- **Scenario country validation**: validates target countries against active scenario participants (`valid_countries`), preventing cross-scenario hallucinations (e.g. `Country Q` in WWII).

### 2. Strategic Realism & Treaty Distinction (`src/prompt/agent_prompt.py`, `history_setting/agent_profile_WWII.py`)
- **Realpolitik & Self-Interest**: removed automatic collective-defense ("enemy of my enemy") bias so nations act on regime ideology, territorial ambitions, and opportunism.
- **Military Alliance vs. Non-Intervention Treaty**:
  - `Military Alliance`: full mutual-defense & war-intervention pact.
  - `Non-Intervention Treaty`: strict neutrality / non-aggression pact with **no war obligation** (respected by `Secretary.action_feedback`).
- **Time Limit & Anti-Spam**: configurable `--rounds` (default `15`) injected into prompts (`Day X of N`, `Y ticks remaining`), with `Send Message` capped at 2 urgent messages per turn.
- **Cleaned WWII Profiles**: fixed historical/numeric inaccuracies in `agent_profile_WWII.py` and removed future-outcome spoilers.

### 3. Multi-Scenario Support & Era-Adaptive Power Ranking (`src/main.py`)
Supports **8 scenarios** (`WWI`, `WWII`, `Warring_States_Period`, `Taiwan`, `Middle_East`, `Eastern_Europe`, `Cuba_1962`, and `Korea`) with automatic scenario default triggers (`DEFAULT_TRIGGERS`) and era-adjusted power weights (`ERA_WEIGHTS`). At the end of the simulation:
1. **Final Stance Summary**: summarizes each nation's board state (`X` War, `0` Neutrality, `Y` Alliance).
2. **Final Secret Vote (`X / 0 / Y`)**: each country casts an isolated secret ballot before reveal.
3. **Final Power & Manpower Ranking**: scores every nation and coalition using scenario-specific metrics (**Army Manpower**, **Naval Tonnage**, **Population**, **Technology**, **Industry**) weighted by historical era (~300 BCE, 1914, 1939, 2026), with multipliers for **Mobilization (`×1.25`)**, **Alliances (`+15%` each)**, and **Active War Strain (`-10%` per front, min `0.5`)**.

---

## 3D War Room Visualizers

Open any of the three standalone HTML files directly in your browser — switch between all **8 scenarios** directly from the top bar (`WWII (1939)`, `WWI (1914)`, `Stati Combattenti`, `Taiwan 2026`, `Medio Oriente`, `Europa Orientale`, `Cuba 1962`, `Penisola Coreana`) or click **Importa Log Terminale → Carica file `.log`** (auto-detects the scenario from the log) to animate any simulation turn-by-turn:

1. **`WarPrediction - Sala Operativa 3D (Focus Europa).html`** — Classic dark mahogany & brass Cabinet War Room with era-specific 3D generals (WWII/WWI peaked caps, Pickelhaube, Fez, ancient Guan coronets, modern 2026 berets with tactical comms, Slouch Hat, Turban, and distinct WWII Nationalist vs. 2026 PLA China uniforms), typical national drinks, dynamic alliance-bloc colors, animated tactical arcs, and the **`1 / X / 2` Final Winner & Coalition Bar**.
2. **`WarPrediction - Sala Operativa 3D (Bunker Cinema).html`** — *Darkest Hour* / *Oppenheimer*-inspired subterranean concrete bunker with green enamel lamps, volumetric light cones, chalkboards, vintage radios, wooden croupier push-rods, era-specific 3D generals, and the **`1 / X / 2` Final Winner & Coalition Bar**.
3. **`WarPrediction - Sala Operativa 3D (Cyber Hologram).html`** — Retro-futuristic *DEFCON* / *Wargames* 1980s radar command center with additive wireframe hologram generals, CRT monitors, server racks, multi-scenario vector maps, and a live rotating radar sweep.

---

## QuickStart

### Installation
```bash
pip install -r requirements.txt
pip install git+https://github.com/dhh1995/PromptCoder.git
```

### Supported LLM Backends (Cloud APIs & Local Models)

WarPrediction supports **both** commercial cloud APIs and local/self-hosted open-weight models:

1. **Local / Self-Hosted LLMs (Ollama, LM Studio, vLLM, llama.cpp):**
   Any OpenAI-compatible server via `--base_url`, `--api_key`, and `--model` (defaults to Ollama on `http://localhost:11434/v1`):
   ```bash
   python -u main.py --scenario WWII --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   # Available scenarios: WWI, WWII, Warring_States_Period, Taiwan, Middle_East, Eastern_Europe, Cuba_1962, Korea
   python -u main.py --scenario Taiwan --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   python -u main.py --scenario Middle_East --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   python -u main.py --scenario Eastern_Europe --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   python -u main.py --scenario Cuba_1962 --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   python -u main.py --scenario Korea --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   ```
2. **OpenAI API (GPT-4 / GPT-3.5):**
   Set `OPENAI_API_KEY` (or pass `--model gpt-4` / `gpt-3.5`):
   ```bash
   export OPENAI_API_KEY="your_openai_api_key"
   python -u main.py --scenario WWII --rounds 5 --model gpt-4
   ```
3. **Anthropic API (Claude):**
   Set `CLAUDE_API_KEY` (or pass `--model claude-2`):
   ```bash
   export CLAUDE_API_KEY="your_claude_api_key"
   python -u main.py --scenario WWII --rounds 5 --model claude-2
   ```
4. **Remote OpenAI-Compatible Cloud APIs (Groq, OpenRouter, Together, RunPod, etc.):**
   Pass any custom `--base_url` and `--api_key`:
   ```bash
   python -u main.py --scenario WWII --rounds 5 --model <model_id> --base_url https://api.provider.com/v1 --api_key <your_key>
   ```

### Running Locally with Ollama (e.g. 6 GB+ GPU)
Set Ollama environment variables for 100% GPU offload and full 16K context:
```powershell
$env:OLLAMA_FLASH_ATTENTION = "1"
$env:OLLAMA_KV_CACHE_TYPE = "q8_0"
$env:OLLAMA_CONTEXT_LENGTH = "16384"
$env:OLLAMA_NUM_PARALLEL = "1"
ollama serve
```
Then run a WWII simulation:
```bash
cd src
python -u main.py --scenario WWII --rounds 5 --model qwen2.5:7b-instruct-q3_K_M --trigger "Country G invaded Country P and demanded territorial concessions in Europe"
```

### Running on Google Colab (T4 / L4 / A100)
```bash
!apt-get update -qq && apt-get install -y -qq zstd
!curl -fsSL https://ollama.com/install.sh | sh
!pip install -q openai json5 colorama anthropic regex networkx matplotlib scikit-learn git+https://github.com/dhh1995/PromptCoder.git
```
Start Ollama and pull `qwen2.5:14b` (fits 100% GPU on a free/low-cost T4 16 GB):
```python
import os, subprocess, time
os.environ["OLLAMA_FLASH_ATTENTION"] = "1"
os.environ["OLLAMA_KV_CACHE_TYPE"] = "q8_0"
os.environ["OLLAMA_CONTEXT_LENGTH"] = "12288"
os.environ["OLLAMA_NUM_PARALLEL"] = "1"
subprocess.Popen(["ollama", "serve"], stdout=open("/tmp/ollama.log", "w"), stderr=subprocess.STDOUT)
time.sleep(3)
!ollama pull qwen2.5:14b
```

---

## Credits & License
Based on **WarAgent** ([agiresearch/WarAgent](https://github.com/agiresearch/WarAgent), arXiv:2311.17227) by Wenyue Hua et al., licensed under **Apache 2.0** (see [LICENSE](LICENSE)).

```bibtex
@article{hua2023war,
  title={War and Peace (WarAgent): Large Language Model-based Multi-Agent Simulation of World Wars},
  author={Wenyue Hua and Lizhou Fan and Lingyao Li and Kai Mei and Jianchao Ji and Yingqiang Ge and Libby Hemphill and Yongfeng Zhang},
  year={2023},
  eprint={2311.17227},
  archivePrefix={arXiv},
  primaryClass={cs.AI}
}
```
