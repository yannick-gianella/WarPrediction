<p align="center">
  <img src="fig/warprediction_banner.jpg" alt="WarPrediction — 3D Geopolitical Strategy & AI Predictive Diplomacy Simulator" width="100%">
</p>

# WarPrediction — Local LLM & 3D Geopolitical War Room Simulation

[![Code License](https://img.shields.io/badge/Code%20License-Apache_2.0-green.svg)](LICENSE)
[![Original Paper](https://img.shields.io/badge/Paper-arXiv:2311.17227-red)](https://arxiv.org/abs/2311.17227)
[![3D Engine](https://img.shields.io/badge/3D_Viewer-Three.js_r128-blue.svg)](#3d-war-room-visualizers)
[![Local LLM](https://img.shields.io/badge/LLM-Ollama_Qwen_2.5-amber.svg)](#running-locally-with-ollama)

**WarPrediction** is an enhanced, local-LLM-ready fork of **WarAgent** (LLM-powered multi-agent simulation of international crises and wars), extended to run natively on **open-weight LLMs via Ollama** (6 GB+ GPUs or Google Colab T4/L4/A100) as well as **Cloud APIs**. It features **8 historical & modern geopolitical scenarios**, **Realpolitik diplomacy**, **Military Alliance vs. Non-Intervention Treaty mechanics**, **final secret ballot (`X / 0 / Y`)**, **era-adaptive Power & Manpower Ranking**, and **three interactive Three.js 3D War Room visualizers**.

---

## Available Scenarios (8 Simulation Modes)

Every scenario includes dedicated country profiles, automatic default crisis triggers (`DEFAULT_TRIGGERS`), era-specific power weights (`ERA_WEIGHTS`), and a dedicated 3D map & character set:

| CLI Flag (`--scenario`) | Scenario Name | Era | Actors & Key Focus |
| :--- | :--- | :---: | :--- |
| `WWI` | **World War I: July Crisis** | 1914 | 8 Great Powers (Britain, France, German Empire, Austria-Hungary, Russia, Serbia, USA, Ottoman Empire) |
| `WWII` | **World War II: Global Escalation** | 1939 | 9 Powers (Germany, Japan, Italy, Hungary, USA, USSR, Britain, China, France) + `[P]` Warsaw flashpoint |
| `Warring_States_Period` | **Warring States Period** | ~300 BCE | 7 Ancient Chinese Kingdoms (Qin, Chu, Zhao, Qi, Wei, Yan, Han) |
| `Cuba_1962` | **Cuban Missile Crisis** | 1962 | 9 Cold War Actors (USA, USSR, Cuba, Turkey, Britain, France, West Germany, China, India); naval quarantine & nuclear brinkmanship |
| `Taiwan` | **Taiwan Strait Crisis** | 2026 | 9 Indo-Pacific Actors (Taiwan, China, USA, Japan, South Korea, Philippines, Australia, Russia, India); semiconductors, naval & tech deterrence |
| `Middle_East` | **Israel–Iran & Gaza Regional Crisis** | 2026 | 9 Actors (Israel, Iran, Saudi Arabia, Egypt, Turkey, USA, EU, Russia, China) + `[P]` Gaza/Palestine flashpoint |
| `Eastern_Europe` | **Eastern Europe Attrition War** | 2022–2026 | 9 Actors (Ukraine, Russia, USA, Poland, Germany, France, Britain, Turkey, China); defense-industrial capacity, sanctions & logistics |
| `Korea` | **Korean Peninsula Standoff** | 2026 | 9 Actors (South Korea, North Korea, USA, China, Japan, Russia, Taiwan, Australia, India); 38th Parallel deterrence |
| `Arctic` | **Arctic Crisis / Polar Routes** | 2026 | 6 Blocs (`R`, `U`, `C`, `N`, `K`, `E`); Northern Sea Route, Northwest Passage, icebreakers & polar resources |

---

## Key Enhancements Over Original WarAgent

### 1. Local LLM & Ollama Integration (`src/building_blocks/model.py`, `agent.py`, `secretary.py`)
- **OpenAI-compatible local endpoint** (`--base_url`, `--api_key`, defaulting to `http://localhost:11434/v1`) tested with **Qwen 2.5 (7B / 14B / 32B)**.
- **Robust JSON extraction & auto-normalization**: parses `json.loads` before regex fallbacks, strips `<think>` blocks, and normalizes `Send Message`, `Publish ...`, and single-string country inputs to prevent format-check deadlocks.
- **Anti-loop safeguards**: caps format retries (`format_check_times`) with a safe `Wait without Action` fallback and uses a **4-day sliding history window** (`construct_action_history`) to avoid prompt bloat and echo loops.
- **Scenario country validation**: validates target countries against active scenario participants (`valid_countries`), preventing cross-scenario hallucinations.

### 2. Strategic Realism & Treaty Distinction (`src/prompt/agent_prompt.py`, `src/history_setting/`)
- **Realpolitik & Self-Interest**: removed automatic collective-defense ("enemy of my enemy") bias so nations act on regime ideology, territorial ambitions, and opportunism.
- **Military Alliance vs. Non-Intervention Treaty**:
  - `Military Alliance`: full mutual-defense and war-intervention pact.
  - `Non-Intervention Treaty`: strict neutrality / non-aggression pact with **no war obligation** (enforced by `Secretary.action_feedback`).
- **Time Limit & Anti-Spam**: configurable `--rounds` (default `15`) injected into prompts (`Day X of N`, `Y ticks remaining`), with `Send Message` capped at 2 urgent messages per turn.
- **Fog of War (`src/utils/fog_of_war.py`)**: intelligence estimation utility that provides noisy resource/military estimates with configurable error margins (`±20%` default) and confidence bands (`HIGH` / `MEDIUM` / `LOW`).

### 3. Final Secret Ballot & Era-Adaptive Power Ranking (`src/main.py`)
At the end of every simulation:
1. **Final Stance Summary**: summarizes each nation's board state (`X` War, `0` Neutrality, `Y` Alliance).
2. **Final Secret Vote (`X / 0 / Y`)**: each country casts an isolated secret ballot before reveal.
3. **Era-Adaptive Power & Manpower Ranking**: scores every nation and coalition using **Army Manpower (`M`)**, **Naval Tonnage (`M`)**, **Population (`M`)**, **Technology (`1–10`)**, and **Industry (`1–10`)** weighted dynamically by historical era (`ERA_WEIGHTS`), with multipliers for **Mobilization (`×1.25`)**, **Alliances (`+15%` each)**, and **Active War Strain (`-10%` per front, min `0.5`)**.

---

## 3D War Room Visualizers

Open **`WarPrediction - Sala Operativa 3D.html`** (unified app) or any of the three standalone HTML files directly in your browser. Use the **scenario selector** in the top bar to preview theaters, or import a simulation `.log` file (the parser auto-detects the scenario from the log):

0. **`WarPrediction - Sala Operativa 3D.html`** *(Unified App)* — Combines **Focus Europa**, **Bunker Cinema**, and **Cyber Hologram** with a real-time **Theme Switcher**, **Interactive Escalation Timeline & Scrubber**, **Real-Time Faction Comparison Panel** (Resources, Morale, Military, Stability), **Visual Filters** (Alliances, Trade Routes, Military Actions), and **Tactical Table Heatmap**.

1. **`WarPrediction - Sala Operativa 3D (Focus Europa).html`** — Classic dark mahogany & brass Cabinet War Room featuring dedicated vector maps per scenario, era-specific 3D generals (peaked caps, Pickelhaube, Fez, ancient Guan coronets, modern 2026 berets with tactical comms, Slouch Hat, Turban, Keffiyeh, and distinct WWII Nationalist vs. 2026 PLA China uniforms), national drinks, dynamic alliance-bloc colors, animated tactical arcs, and the **`1 / X / 2` Final Winner & Coalition Bar**.
2. **`WarPrediction - Sala Operativa 3D (Bunker Cinema).html`** — *Darkest Hour* / *Oppenheimer*-inspired subterranean concrete bunker with green enamel lamps, volumetric light cones, chalkboards, vintage radios, wooden croupier push-rods, era-specific 3D generals, and the **`1 / X / 2` Final Winner & Coalition Bar**.
3. **`WarPrediction - Sala Operativa 3D (Cyber Hologram).html`** — Retro-futuristic *DEFCON* / *Wargames* 1980s radar command center with additive wireframe hologram generals, CRT monitors, server racks, multi-scenario vector maps, and a live rotating radar sweep.

### Live Screenshots

| WWII — Bunker Cinema (Day 1) | WWII — Final Coalition Outcome (`1 / X / 2`) |
| :---: | :---: |
| <img src="fig/screenshot_ww2_day1.jpg" alt="WWII Bunker Cinema Day 1" width="100%"> | <img src="fig/screenshot_ww2_final_ranking.jpg" alt="WWII Final Coalition Ranking" width="100%"> |
| **WWI (1914) — Pickelhaube & Ottoman Fez** | **Middle East (2026) — Levant & Gaza Flashpoint** |
| <img src="fig/screenshot_ww1.jpg" alt="WWI 1914 July Crisis" width="100%"> | <img src="fig/screenshot_middle_east.jpg" alt="Middle East Israel Iran Gaza" width="100%"> |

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
   cd src
   python -u main.py --scenario WWII --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   python -u main.py --scenario Taiwan --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   python -u main.py --scenario Middle_East --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   python -u main.py --scenario Eastern_Europe --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   python -u main.py --scenario Cuba_1962 --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   python -u main.py --scenario Korea --rounds 5 --model qwen2.5:14b --base_url http://localhost:11434/v1 --api_key ollama
   ```
2. **OpenAI API (GPT-4 / GPT-3.5):**
   ```bash
   export OPENAI_API_KEY="your_openai_api_key"
   python -u main.py --scenario WWII --rounds 5 --model gpt-4
   ```
3. **Anthropic API (Claude):**
   ```bash
   export CLAUDE_API_KEY="your_claude_api_key"
   python -u main.py --scenario WWII --rounds 5 --model claude-2
   ```
4. **Remote OpenAI-Compatible Cloud APIs (Groq, OpenRouter, Together, RunPod, etc.):**
   ```bash
   python -u main.py --scenario WWII --rounds 5 --model <model_id> --base_url https://api.provider.com/v1 --api_key <your_key>
   ```

### Running Locally with Ollama (6 GB+ GPU)
Set Ollama environment variables for 100% GPU offload and full 16K context:
```powershell
$env:OLLAMA_FLASH_ATTENTION = "1"
$env:OLLAMA_KV_CACHE_TYPE = "q8_0"
$env:OLLAMA_CONTEXT_LENGTH = "16384"
$env:OLLAMA_NUM_PARALLEL = "1"
ollama serve
```
Then run a simulation:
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
Start Ollama and pull `qwen2.5:14b` (fits 100% GPU on a T4 16 GB):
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
