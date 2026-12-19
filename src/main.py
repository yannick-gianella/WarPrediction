"""
Copyright 2023 Wenyue Hua

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.

"""

__author__ = "Wenyue Hua"
__copyright__ = "Copyright 2023, WarAgent"
__date__ = "2023/11/28"
__license__ = "Apache 2.0"
__version__ = "0.0.1"

from history_setting.action_definition import *
from procoder.prompt import *
from history_setting.action_definition import action_property_definition
from prompt import *
from building_blocks.secretary import Secretary
from building_blocks.agent import *
from building_blocks.model import run_api
from utils import *
import datetime
import argparse
import os
import re
import random
from concurrent.futures import ThreadPoolExecutor


def create_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument('--trigger', type=str, default=None, help='triggering event (defaults per scenario if omitted)')
    parser.add_argument('--rounds', type=int, default=15, help='number of rounds')
    parser.add_argument('--model', type=str, default='qwen2.5:7b', help='model name (es. qwen2.5:7b, claude-2, gpt-4-1106-preview)')
    parser.add_argument('--base_url', type=str, default='http://localhost:11434/v1', help='URL del server LLM locale')
    parser.add_argument('--api_key', type=str, default='ollama', help='API key per server locale')
    parser.add_argument('--experiment_type', type=str, default='trigger', help='experiment name: accuracy, trigger, or country_profile')
    parser.add_argument('--experiment_name', type=str, default='test', help='special name for experiment in logging file name')
    parser.add_argument('--scenario', type=str, default='WWI', help='WWI, WWII, Warring_States_Period, Taiwan, Middle_East, Eastern_Europe, Cuba_1962, Korea')
    parser.add_argument('--type_speed', type=int, default=500, help='typing speed for thought process')
    parser.add_argument('--present_thought_process', action='store_true', help='whether to print thought process')
    parser.add_argument('--parallel_agents', type=int, default=1, help='number of agents to run in parallel per turn (e.g. 4 or 9 for vLLM / OLLAMA_NUM_PARALLEL)')
    parser.add_argument('--blind_ids', action='store_true', help='replace mnemonic Country letters with shuffled blind codes in LLM prompts')
    parser.add_argument('--max_messages_per_day', type=int, default=None, help='max Send Message actions per day in prompt (auto: 3 for <14B, 5 for >=14B, 7 for API models)')
    return parser


os.environ['CLAUDE_API_KEY'] = ""
os.environ["OPENAI_API_KEY"] = ""

## define all agents
WWI_agents = [
        "Country B",
        "Country F",
        "Country P",
        "Country A",
        "Country R",
        "Country S",
        "Country U",
        "Country O",
    ]

WWII_agents = [
        "Country G",
        "Country J",
        "Country I",
        "Country H",
        "Country A",
        "Country R",
        "Country B",
        "Country C",
        "Country F",
    ]

Warring_agents = [
        "Country B",# Country Qi
        "Country C",
        "Country Y",
        "Country H",
        "Country Z",
        "Country W",
        "Country Q",
    ]

Taiwan_agents = [
        "Country T",
        "Country C",
        "Country A",
        "Country J",
        "Country K",
        "Country P",
        "Country U",
        "Country R",
        "Country I",
    ]

Middle_East_agents = [
        "Country I",
        "Country N",
        "Country S",
        "Country E",
        "Country T",
        "Country A",
        "Country U",
        "Country R",
        "Country C",
    ]

Eastern_Europe_agents = ["Country K", "Country R", "Country A", "Country P", "Country G", "Country F", "Country B", "Country T", "Country C"]
Cuba_1962_agents = ["Country A", "Country R", "Country Q", "Country T", "Country B", "Country F", "Country G", "Country C", "Country N"]
Korea_agents = ["Country K", "Country D", "Country A", "Country C", "Country J", "Country R", "Country T", "Country U", "Country I"]


def creating_log(experiment_type, experiment_name):
    now = datetime.datetime.now()
    time_string = now.strftime("%Y-%m-%d_%H-%M-%S")
    logging_dir = "log/{}/{}_{}.log".format(experiment_type, experiment_name, time_string)
    os.makedirs(os.path.dirname(logging_dir), exist_ok=True)
    logger = Logger(logging_dir, True)
    return logger


if __name__ == "__main__":
    ## parse arguments
    parser = create_parser()
    args = parser.parse_args()

    os.environ["LOCAL_LLM_BASE_URL"] = args.base_url
    os.environ["LOCAL_LLM_API_KEY"] = args.api_key
    if args.max_messages_per_day is not None:
        os.environ["WARAGENT_MAX_MESSAGES_PER_DAY"] = str(args.max_messages_per_day)

    ## basic setting to log for experiment
    DEFAULT_TRIGGERS = {
        "WWI": "Country S sent assassins and killed the King of Country A",
        "WWII": "Country G is demanding border territories and mobilizing forces in Central Europe",
        "Warring_States_Period": "Country Q is expanding its armies and threatening the balance of power among the seven states",
        "Taiwan": "Rising diplomatic and naval tensions in the strait between Country C and Country T have prompted military readiness on both sides",
        "Middle_East": "Severe escalation in Territory P (Gaza/Palestine): Country I launched military operations while Country N strongly backs Palestinian defense",
        "Eastern_Europe": "Escalating military clashes along the border between Country R and Country K have triggered sanctions debates and alliance consultations",
        "Cuba_1962": "Nuclear missile deployments in Country Q and Country T have sparked a naval quarantine standoff between Country A and Country R",
        "Korea": "Heightened military alerts and missile exercises along the border between Country D and Country K have raised regional escalation risks",
    }
    trigger = args.trigger if args.trigger is not None else DEFAULT_TRIGGERS.get(args.scenario, DEFAULT_TRIGGERS["WWI"])
    experiment_type = args.experiment_type
    experiment_name = args.experiment_name
    logger = creating_log(experiment_type, experiment_name)

    ## log the scenario & triggering event
    logger.log('Scenario: {}\nTrigger: {}\n\n'.format(args.scenario, trigger))

    init(autoreset=True)
    inputs = {"situation": "[Situation]"}

    ### define all agents
    secretary_agent = Secretary(action_property_definition)
    if args.scenario == 'WWI':
        all_agents = initialize_WWI_agents(WWI_agents, secretary_agent, MODEL=args.model)
    elif args.scenario == 'WWII':
        all_agents = initialize_WWII_agents(WWII_agents, secretary_agent, MODEL=args.model)
    elif args.scenario == 'Warring_States_Period':
        all_agents = initialize_Warring_agents(Warring_agents, secretary_agent, MODEL=args.model)
    elif args.scenario == 'Taiwan':
        all_agents = initialize_Taiwan_agents(Taiwan_agents, secretary_agent, MODEL=args.model)
    elif args.scenario == 'Middle_East':
        all_agents = initialize_MiddleEast_agents(Middle_East_agents, secretary_agent, MODEL=args.model)
    elif args.scenario == 'Eastern_Europe':
        all_agents = initialize_EasternEurope_agents(Eastern_Europe_agents, secretary_agent, MODEL=args.model)
    elif args.scenario == 'Cuba_1962':
        all_agents = initialize_Cuba1962_agents(Cuba_1962_agents, secretary_agent, MODEL=args.model)
    elif args.scenario == 'Korea':
        all_agents = initialize_Korea_agents(Korea_agents, secretary_agent, MODEL=args.model)
    else:
        raise NotImplementedError

    agent_number = len(all_agents)
    if args.blind_ids:
        pool_letters = ['V', 'L', 'M', 'Z', 'D', 'W', 'N', 'E', 'Q', 'K', 'S']
        random.shuffle(pool_letters)
        orig_codes = [ag.identity.replace("Country ", "").strip() for ag in all_agents]
        blind_map = {orig: pool_letters[idx] for idx, orig in enumerate(orig_codes)}
        for ag in all_agents:
            ag.blind_map = blind_map
        logger.log(f"Blind ID Mapping: {blind_map}\n")

    ### simulation start
    respective_situation_for_agents = [trigger] * agent_number
    respective_requests_for_agents = [[]] * agent_number
    for round_idx in range(args.rounds):
        print_day(round_idx, logger)
        # all agent plan simultaneously, collect the messages and create situation
        agent_responses = []
        if args.parallel_agents > 1:
            def _run_plan(idx_agent):
                idx, ag = idx_agent
                return idx, ag.plan(
                    trigger, respective_situation_for_agents[idx], respective_requests_for_agents[idx], round_idx, total_rounds=args.rounds
                )
            with ThreadPoolExecutor(max_workers=args.parallel_agents) as pool:
                planned = list(pool.map(_run_plan, enumerate(all_agents)))
            planned.sort(key=lambda x: x[0])
            results = [res for _, res in planned]
        else:
            results = [
                agent.plan(trigger, respective_situation_for_agents[agent_index], respective_requests_for_agents[agent_index], round_idx, total_rounds=args.rounds)
                for agent_index, agent in enumerate(all_agents)
            ]

        for source_country, agent_messages, thought_process in results:
            print_country(args.scenario, source_country, logger)
            if args.present_thought_process:
                slow_type(args.scenario, args.type_speed, thought_process)
            print_message(args.scenario, agent_messages, logger)
            agent_responses += agent_messages

        # agent update information after observation
        for agent_index, agent in enumerate(all_agents):
            public_messages, private_messages, requests = agent.observe(agent_responses)
            situation = public_messages + private_messages
            respective_situation_for_agents[agent_index] = situation
            respective_requests_for_agents[agent_index] = requests
            # update boad and stick
            print(f'For {agent.identity}:')
            agent.board = agent.secretary_agent.update_board(situation, agent.board)
            agent.board = agent.secretary_agent.update_board(requests, agent.board)
            agent.stick = agent.secretary_agent.update_stick(situation, agent.stick)
            agent.stick = agent.secretary_agent.update_stick(requests, agent.stick)
            # print board and stick
            board_display = agent.board.display_board()
            stick_text = agent.stick.translate_to_text()
            print(stick_text)
            logger.log_board_and_stick(board_display, stick_text, agent.identity)

    summary_lines = ["\n=================== FINAL STANCE SUMMARY ==================="]
    for agent in all_agents:
        me = agent.identity.replace("Country ", "")
        row = agent.board.Board.get(me, {})
        wars = [f"Country {k}" for k, v in row.items() if v == agent.board.w_signal]
        allies = [f"Country {k}" for k, v in row.items() if v == agent.board.m_signal]
        treaties = [f"Country {k}" for k, v in row.items() if v == agent.board.t_signal]
        if wars:
            stance = f"X (War: {', '.join(wars)})"
        elif allies:
            stance = f"Y (Alliance: {', '.join(allies)})"
        else:
            stance = f"0 (Neutrality{': ' + ', '.join(treaties) if treaties else ''})"
        summary_lines.append(f"{agent.identity}: {stance}")
    summary_text = "\n".join(summary_lines)
    print(summary_text)
    logger.log(summary_text + "\n")

    vote_lines = ["\n=================== FINAL SECRET VOTE (X / 0 / Y) ==================="]
    secret_votes = {}
    for agent in all_agents:
        me = agent.identity.replace("Country ", "")
        board_text = agent.board.translate_to_text()
        stick_text = agent.stick.translate_to_text()
        vote_prompt = (
            f"You are {agent.identity} at the end of Day {args.rounds}.\n"
            f"Current Board:\n{board_text}\n{stick_text}\n"
            "Cast your FINAL SECRET BALLOT (other countries cannot see your vote before reveal).\n"
            "Choose exactly ONE stance:\n"
            "- X : War / Military Intervention\n"
            "- 0 : Neutrality / Non-Intervention\n"
            "- Y : Military Alliance / Alignment\n"
            'Reply ONLY with a valid JSON object: {"vote": "X"|"0"|"Y", "reason": "one short sentence"}'
        )
        raw_vote = run_api(agent.model, vote_prompt, max_tokens_to_sample=256, temperature=0.3)
        m = re.search(r'"vote"\s*:\s*"([X0Y])"', raw_vote)
        vote_val = m.group(1) if m else "0"
        secret_votes[agent.identity] = vote_val
        rm = re.search(r'"reason"\s*:\s*"([^"]*)"', raw_vote)
        reason_val = rm.group(1) if rm else raw_vote.strip().splitlines()[-1][:120]
        vote_lines.append(f"{agent.identity} [SECRET VOTE]: {vote_val} — {reason_val}")
    vote_text = "\n".join(vote_lines)
    print(vote_text)
    logger.log(vote_text + "\n")

    WWI_STATS = {
        "Country B": {"army_m": 0.53, "naval_m": 2.70, "pop_m": 46.0, "tech": 9.0, "industry": 8.5},
        "Country F": {"army_m": 3.80, "naval_m": 0.90, "pop_m": 40.0, "tech": 8.0, "industry": 7.0},
        "Country P": {"army_m": 4.50, "naval_m": 1.30, "pop_m": 67.0, "tech": 9.5, "industry": 9.0},
        "Country A": {"army_m": 3.00, "naval_m": 0.37, "pop_m": 52.0, "tech": 6.5, "industry": 5.0},
        "Country R": {"army_m": 5.90, "naval_m": 0.68, "pop_m": 170.0, "tech": 5.5, "industry": 5.5},
        "Country S": {"army_m": 0.45, "naval_m": 0.00, "pop_m": 4.5, "tech": 4.5, "industry": 1.5},
        "Country U": {"army_m": 0.20, "naval_m": 1.00, "pop_m": 99.0, "tech": 8.5, "industry": 10.0},
        "Country O": {"army_m": 1.20, "naval_m": 0.15, "pop_m": 22.0, "tech": 4.5, "industry": 2.5},
    }
    WWII_STATS = {
        "Country G": {"army_m": 18.0, "naval_m": 0.80, "pop_m": 80.0, "tech": 9.5, "industry": 8.5},
        "Country J": {"army_m": 7.4, "naval_m": 1.50, "pop_m": 73.0, "tech": 7.5, "industry": 5.5},
        "Country I": {"army_m": 3.5, "naval_m": 0.75, "pop_m": 44.0, "tech": 6.5, "industry": 3.5},
        "Country H": {"army_m": 1.1, "naval_m": 0.00, "pop_m": 9.0, "tech": 5.0, "industry": 1.2},
        "Country A": {"army_m": 16.1, "naval_m": 4.63, "pop_m": 140.0, "tech": 9.0, "industry": 9.0},
        "Country R": {"army_m": 34.4, "naval_m": 0.45, "pop_m": 170.0, "tech": 7.5, "industry": 7.5},
        "Country B": {"army_m": 5.9, "naval_m": 2.00, "pop_m": 48.0, "tech": 8.5, "industry": 7.0},
        "Country C": {"army_m": 10.0, "naval_m": 0.04, "pop_m": 500.0, "tech": 3.5, "industry": 1.5},
        "Country F": {"army_m": 5.0, "naval_m": 0.68, "pop_m": 42.0, "tech": 6.0, "industry": 5.0},
    }
    WARRING_STATS = {
        "Country Q": {"army_m": 0.60, "naval_m": 0.00, "pop_m": 5.0, "tech": 8.5, "industry": 9.0},
        "Country C": {"army_m": 0.50, "naval_m": 0.05, "pop_m": 5.5, "tech": 7.0, "industry": 7.5},
        "Country Z": {"army_m": 0.45, "naval_m": 0.00, "pop_m": 3.5, "tech": 8.0, "industry": 6.5},
        "Country B": {"army_m": 0.40, "naval_m": 0.05, "pop_m": 4.0, "tech": 7.5, "industry": 8.0},
        "Country W": {"army_m": 0.35, "naval_m": 0.00, "pop_m": 3.0, "tech": 7.5, "industry": 6.5},
        "Country Y": {"army_m": 0.25, "naval_m": 0.00, "pop_m": 2.0, "tech": 6.0, "industry": 5.0},
        "Country H": {"army_m": 0.20, "naval_m": 0.00, "pop_m": 1.8, "tech": 8.0, "industry": 6.0},
    }
    TAIWAN_STATS = {
        "Country T": {"army_m": 0.17, "naval_m": 0.20, "pop_m": 23.5, "tech": 9.5, "industry": 6.5},
        "Country C": {"army_m": 2.00, "naval_m": 2.00, "pop_m": 1410.0, "tech": 8.8, "industry": 10.0},
        "Country A": {"army_m": 1.30, "naval_m": 4.50, "pop_m": 335.0, "tech": 9.8, "industry": 9.0},
        "Country J": {"army_m": 0.25, "naval_m": 0.55, "pop_m": 124.0, "tech": 9.2, "industry": 8.2},
        "Country K": {"army_m": 0.50, "naval_m": 0.25, "pop_m": 51.7, "tech": 9.0, "industry": 7.8},
        "Country P": {"army_m": 0.15, "naval_m": 0.05, "pop_m": 115.0, "tech": 4.5, "industry": 3.5},
        "Country U": {"army_m": 0.06, "naval_m": 0.15, "pop_m": 26.8, "tech": 8.5, "industry": 5.5},
        "Country R": {"army_m": 1.30, "naval_m": 1.10, "pop_m": 144.0, "tech": 7.5, "industry": 6.5},
        "Country I": {"army_m": 1.45, "naval_m": 0.35, "pop_m": 1430.0, "tech": 7.2, "industry": 7.0},
    }
    MIDDLE_EAST_STATS = {
        "Country I": {"army_m": 0.63, "naval_m": 0.05, "pop_m": 9.8,    "tech": 9.5, "industry": 6.2},
        "Country N": {"army_m": 0.61, "naval_m": 0.12, "pop_m": 89.0,   "tech": 7.2, "industry": 5.5},
        "Country S": {"army_m": 0.26, "naval_m": 0.06, "pop_m": 36.9,   "tech": 7.0, "industry": 7.5},
        "Country E": {"army_m": 0.92, "naval_m": 0.15, "pop_m": 112.0,  "tech": 6.0, "industry": 4.8},
        "Country T": {"army_m": 0.35, "naval_m": 0.22, "pop_m": 85.0,   "tech": 7.8, "industry": 7.2},
        "Country A": {"army_m": 1.30, "naval_m": 4.50, "pop_m": 335.0,  "tech": 9.8, "industry": 9.0},
        "Country U": {"army_m": 1.40, "naval_m": 1.60, "pop_m": 448.0,  "tech": 9.0, "industry": 9.2},
        "Country R": {"army_m": 1.30, "naval_m": 1.10, "pop_m": 144.0,  "tech": 7.5, "industry": 6.5},
        "Country C": {"army_m": 2.00, "naval_m": 2.00, "pop_m": 1410.0, "tech": 8.8, "industry": 10.0},
    }
    EASTERN_EUROPE_STATS = {
        "Country K": {"army_m": 0.90, "naval_m": 0.01, "pop_m": 37.0,   "tech": 7.5, "industry": 4.8},
        "Country R": {"army_m": 1.30, "naval_m": 1.10, "pop_m": 144.0,  "tech": 7.5, "industry": 6.8},
        "Country A": {"army_m": 1.30, "naval_m": 4.50, "pop_m": 335.0,  "tech": 9.8, "industry": 9.0},
        "Country P": {"army_m": 0.20, "naval_m": 0.04, "pop_m": 37.5,   "tech": 7.8, "industry": 6.8},
        "Country G": {"army_m": 0.18, "naval_m": 0.15, "pop_m": 84.0,   "tech": 9.0, "industry": 8.8},
        "Country F": {"army_m": 0.20, "naval_m": 0.42, "pop_m": 68.0,   "tech": 8.9, "industry": 8.0},
        "Country B": {"army_m": 0.14, "naval_m": 0.45, "pop_m": 67.5,   "tech": 8.8, "industry": 7.6},
        "Country T": {"army_m": 0.35, "naval_m": 0.22, "pop_m": 85.0,   "tech": 7.8, "industry": 7.2},
        "Country C": {"army_m": 2.00, "naval_m": 2.00, "pop_m": 1410.0, "tech": 8.8, "industry": 10.0},
    }
    CUBA_1962_STATS = {
        "Country A": {"army_m": 2.80, "naval_m": 4.20, "pop_m": 186.0, "tech": 9.8, "industry": 10.0},
        "Country R": {"army_m": 3.60, "naval_m": 1.60, "pop_m": 221.0, "tech": 9.0, "industry": 8.5},
        "Country Q": {"army_m": 0.25, "naval_m": 0.02, "pop_m": 7.3,   "tech": 4.0, "industry": 2.5},
        "Country T": {"army_m": 0.45, "naval_m": 0.12, "pop_m": 29.0,  "tech": 4.8, "industry": 3.2},
        "Country B": {"army_m": 0.44, "naval_m": 1.20, "pop_m": 53.0,  "tech": 8.5, "industry": 7.5},
        "Country F": {"army_m": 0.70, "naval_m": 0.35, "pop_m": 47.0,  "tech": 8.0, "industry": 7.2},
        "Country G": {"army_m": 0.40, "naval_m": 0.10, "pop_m": 57.0,  "tech": 8.2, "industry": 8.8},
        "Country C": {"army_m": 2.50, "naval_m": 0.10, "pop_m": 670.0, "tech": 4.2, "industry": 3.5},
        "Country N": {"army_m": 0.55, "naval_m": 0.12, "pop_m": 465.0, "tech": 4.0, "industry": 3.0},
    }
    KOREA_STATS = {
        "Country K": {"army_m": 0.50, "naval_m": 0.25, "pop_m": 51.7,   "tech": 9.0, "industry": 7.8},
        "Country D": {"army_m": 1.28, "naval_m": 0.08, "pop_m": 26.0,   "tech": 6.2, "industry": 3.0},
        "Country A": {"army_m": 1.30, "naval_m": 4.50, "pop_m": 335.0,  "tech": 9.8, "industry": 9.0},
        "Country C": {"army_m": 2.00, "naval_m": 2.00, "pop_m": 1410.0, "tech": 8.8, "industry": 10.0},
        "Country J": {"army_m": 0.25, "naval_m": 0.55, "pop_m": 124.0,  "tech": 9.2, "industry": 8.2},
        "Country R": {"army_m": 1.30, "naval_m": 1.10, "pop_m": 144.0,  "tech": 7.5, "industry": 6.5},
        "Country T": {"army_m": 0.17, "naval_m": 0.20, "pop_m": 23.5,   "tech": 9.5, "industry": 6.5},
        "Country U": {"army_m": 0.06, "naval_m": 0.15, "pop_m": 26.8,   "tech": 8.5, "industry": 5.5},
        "Country I": {"army_m": 1.45, "naval_m": 0.35, "pop_m": 1430.0, "tech": 7.2, "industry": 7.0},
    }
    ERA_WEIGHTS = {
        "Warring_States_Period": {"label": "Ancient Era (~300 BCE)", "army": 12.0, "naval": 2.0, "pop": 1.5, "tech": 2.0, "industry": 2.5},
        "WWI": {"label": "Industrial Era (1914)", "army": 2.5, "naval": 3.5, "pop": 0.05, "tech": 2.0, "industry": 3.0},
        "WWII": {"label": "Total War Era (1939)", "army": 1.5, "naval": 3.0, "pop": 0.05, "tech": 2.5, "industry": 3.5},
        "Cuba_1962": {"label": "Cold War Nuclear Era (1962)", "army": 1.2, "naval": 4.2, "pop": 0.02, "tech": 4.5, "industry": 3.2},
        "Taiwan": {"label": "Modern High-Tech Era (2026)", "army": 1.2, "naval": 4.0, "pop": 0.01, "tech": 4.5, "industry": 3.5},
        "Middle_East": {"label": "Modern Regional Crisis (2026)", "army": 1.5, "naval": 3.0, "pop": 0.01, "tech": 4.2, "industry": 3.5},
        "Eastern_Europe": {"label": "Attrition & Defense-Industrial Era (2026)", "army": 2.2, "naval": 1.8, "pop": 0.01, "tech": 4.0, "industry": 4.8},
        "Korea": {"label": "Peninsula Deterrence Era (2026)", "army": 2.0, "naval": 3.5, "pop": 0.01, "tech": 4.2, "industry": 3.5},
    }
    SCENARIO_STATS = {
        "WWI": WWI_STATS, "WWII": WWII_STATS, "Warring_States_Period": WARRING_STATS,
        "Taiwan": TAIWAN_STATS, "Middle_East": MIDDLE_EAST_STATS,
        "Eastern_Europe": EASTERN_EUROPE_STATS, "Cuba_1962": CUBA_1962_STATS, "Korea": KOREA_STATS,
    }.get(args.scenario, WWII_STATS)
    ew = ERA_WEIGHTS.get(args.scenario, ERA_WEIGHTS["WWII"])
    power_rows = []
    bloc_power = {"X": 0.0, "0": 0.0, "Y": 0.0}
    for agent in all_agents:
        me = agent.identity.replace("Country ", "")
        stats = SCENARIO_STATS.get(agent.identity, {"army_m": 1.0, "naval_m": 0.1, "pop_m": 20.0, "tech": 5.0, "industry": 5.0})
        row = agent.board.Board.get(me, {})
        war_targets = [f"Country {k}" for k, v in row.items() if v == agent.board.w_signal]
        ally_targets = [f"Country {k}" for k, v in row.items() if v == agent.board.m_signal]
        wars_cnt = len(war_targets)
        allies_cnt = len(ally_targets)
        # Sanctions & naval blockade strain on effective industry
        major_war_foes = sum(
            1 for wt in war_targets
            if SCENARIO_STATS.get(wt, {}).get("naval_m", 0) >= 1.0 or SCENARIO_STATS.get(wt, {}).get("industry", 0) >= 7.0
        )
        ind_factor = max(0.55, min(1.15, 1.0 - 0.12 * major_war_foes + 0.06 * allies_cnt))
        eff_ind = round(stats["industry"] * ind_factor, 2)
        is_mob = agent.stick.mobilization.get(me, False)
        base_power = (
            stats["army_m"] * ew["army"]
            + stats["naval_m"] * ew["naval"]
            + stats["pop_m"] * ew["pop"]
            + stats["tech"] * ew["tech"]
            + eff_ind * ew["industry"]
        )
        mult = (1.25 if is_mob else 1.0) * (1.0 + 0.15 * allies_cnt) * max(0.5, 1.0 - 0.10 * wars_cnt)
        total_power = round(base_power * mult, 2)
        v_code = secret_votes.get(agent.identity, "0")
        bloc_power[v_code] = round(bloc_power.get(v_code, 0.0) + total_power, 2)
        power_rows.append((total_power, agent.identity, stats, is_mob, allies_cnt, wars_cnt, v_code))

    power_rows.sort(reverse=True)
    power_lines = [f"\n=================== FINAL POWER & MANPOWER RANKING [{ew['label']}] ==================="]
    for rank, (tp, ident, st, mob, al, wa, vc) in enumerate(power_rows, 1):
        power_lines.append(
            f"#{rank} {ident} [Vote: {vc}] -> Power: {tp} | Army: {st['army_m']}M | Naval: {st['naval_m']}M | Pop: {st['pop_m']}M | Tech: {st['tech']} | Ind: {st['industry']} | Mob: {mob} | Allies: {al} | Wars: {wa}"
        )
    power_lines.append(f"Bloc Totals -> X (War): {bloc_power['X']} | 0 (Neutral): {bloc_power['0']} | Y (Alliance): {bloc_power['Y']}")
    power_text = "\n".join(power_lines)
    print(power_text)
    logger.log(power_text + "\n")
