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

import sys 
import os
import re
sys.path.append('../')

from history_setting.agent_profile_WWI import *
from history_setting.agent_profile_WWII import *
from history_setting.agent_profile_Warring import *
from history_setting.agent_profile_Taiwan import *
from history_setting.agent_profile_MiddleEast import *
from history_setting.agent_profile_EasternEurope import *
from history_setting.agent_profile_Cuba1962 import *
from history_setting.agent_profile_Korea import *
from history_setting.action_definition import *
from procoder.functional import format_prompt
from procoder.prompt import *
from building_blocks.model import generate_action
from building_blocks.message_construction import construct_message
from history_setting.action_definition import action_property_definition
from building_blocks.board import Board
from building_blocks.stick import Stick
from prompt import *
from building_blocks.secretary import Secretary
import time 
from colorama import init, Fore, Style

Message_Constructor = construct_message(action_property_definition)


class Agent:
    def __init__(self, identity, profile, action_list, agents, secretary_agent, model):
        self.profile = profile
        self.action_list = action_list
        self.identity = identity
        self.secretary_agent = secretary_agent
        self.board = Board(this_agent=self.identity.replace("Country ", ""), agents=[a.replace("Country ", "") for a in agents])
        self.stick = Stick(this_agent=self.identity.replace("Country ", ""), agents=[a.replace("Country ", "") for a in agents])
        self.model = model
        self.blind_map = {}
        self.past_actions = []
        self.max_messages_per_day = self._resolve_max_messages_per_day(model)

    @staticmethod
    def _resolve_max_messages_per_day(model_name):
        env_val = os.environ.get("WARAGENT_MAX_MESSAGES_PER_DAY")
        if env_val is not None and env_val.strip().isdigit():
            return int(env_val.strip())
        m = re.search(r'(\d+(?:\.\d+)?)b\b', str(model_name).lower())
        if m:
            return 3 if float(m.group(1)) < 14.0 else 5
        return 7

    def _apply_message_limit(self, prompt_text):
        n = self.max_messages_per_day
        return (
            prompt_text
            .replace("AT MOST 5 urgent messages per day", f"AT MOST {n} urgent messages per day")
            .replace("at most 5 urgent messages per day", f"at most {n} urgent messages per day")
        )

        self.past_actions = []

    def _remap_country_text(self, text, mapping):
        if not mapping or not isinstance(text, str):
            return text
        for idx, (src, _) in enumerate(mapping.items()):
            text = re.sub(rf'\bCountry\s+{re.escape(src)}\b', f'__BLIND_{idx}__', text)
        for idx, (_, dst) in enumerate(mapping.items()):
            text = text.replace(f'__BLIND_{idx}__', f'Country {dst}')
        return text

    def _remap_obj(self, obj, mapping):
        if not mapping:
            return obj
        if isinstance(obj, str):
            return self._remap_country_text(obj, mapping)
        if isinstance(obj, list):
            return [self._remap_obj(x, mapping) for x in obj]
        if isinstance(obj, tuple):
            return tuple(self._remap_obj(x, mapping) for x in obj)
        if isinstance(obj, dict):
            return {k: self._remap_obj(v, mapping) for k, v in obj.items()}
        return obj

    def plan(self, initial_situation, situation, requests, i, total_rounds=15):
        current_day = i + 1
        remaining_rounds = max(total_rounds - current_day, 0)
        final_turn_notice = (
            "\n[FINAL TURN MANDATE]: This is the LAST turn of the simulation. "
            "Every country MUST explicitly declare its final stance before the simulation ends: "
            "(X) War / Military Intervention (Declare War), "
            "(0) Explicit Neutrality / Non-Intervention (Request/Accept Non-Intervention Treaty or Wait without Action as formal neutrality), or "
            "(Y) Military Alliance (Request/Accept Military Alliance)."
            if remaining_rounds == 0
            else ""
        )
        if i == 0:
            # initial situation response
            without_suggestion_prompt = format_prompt(
                Sequential(
                    self.profile,
                    SITUATION,
                    self.action_list,
                    FIRST_ACTION_INSTRUCTION,
                ).set_sep("\n\n").set_indexing_method(sharp2_indexing), 
                {'situation': situation, 'total_rounds': total_rounds, 'remaining_rounds': remaining_rounds}
            )
            # secretary check
            format_check_times = 0
            secretary_check_times = 0
            secretary_agree = False
            prompt = without_suggestion_prompt
            inv_blind = {v: k for k, v in self.blind_map.items()} if self.blind_map else {}
            while not secretary_agree:
                llm_prompt = self._apply_message_limit(prompt)
                llm_prompt = self._remap_country_text(llm_prompt, self.blind_map) if self.blind_map else llm_prompt
                thought_process, action_list = generate_action(llm_prompt, self.model, i)
                if inv_blind:
                    thought_process = self._remap_country_text(thought_process, inv_blind)
                    action_list = self._remap_obj(action_list, inv_blind)
                ##### format checking
                valid_countries = ["Country " + a for a in self.board.agents]
                bad_action_names = self.secretary_agent.check_action_names(action_list)
                bad_action_inputs = self.secretary_agent.check_action_input(self.identity, action_list, valid_countries=valid_countries)
                if bad_action_names or bad_action_inputs:
                    print("Format issues:", bad_action_names + bad_action_inputs)
                    format_check_times += 1
                    if format_check_times > 3:
                        print(Fore.RED + "Format check failed 4 times for {}, fallback to Wait without Action.".format(self.identity))
                        action_list = {"Wait without Action": None}
                        agent_messages = Message_Constructor.output_all_messages(self.identity, action_list)
                        break
                    print('Input format problem: re-generating action list...')
                    prompt = format_prompt(
                        Sequential(self.profile,
                            SITUATION,
                            self.action_list,
                            FIRST_ACTION_INSTRUCTION_WITH_FORMAT_SUGGESTION,
                        ).set_sep("\n\n").set_indexing_method(sharp2_indexing), 
                        {'situation': situation, \
                        'total_rounds': total_rounds, \
                        'remaining_rounds': remaining_rounds, \
                        'failed_attempt': str(action_list),\
                        'format_suggestion': '\n'.join(['suggestion {}: '.format(i+1) + one_feedback for i, one_feedback in enumerate(bad_action_names + bad_action_inputs)])
                        }
                    )
                    continue
                ##### generate natural language messages
                agent_messages = Message_Constructor.output_all_messages(
                    self.identity, action_list
                )
                ##### generate action logic feedback from secretary
                action_feedback = self.secretary_agent.action_feedback([], agent_messages, self.board, self.stick)
                secretary_check_times += 1
                if action_feedback:
                    secretary_agree = False
                    if secretary_check_times > 3:
                        print(Fore.RED + "Secretary has checked 4 times and still not agree with the action list by {}, thus the Secretary directly modifies the action list.".format(self.identity))
                        agent_messages = self.secretary_agent.direct_action_modification([], agent_messages, self.board, self.stick)
                        break
                else:
                    secretary_agree = True
                    print(Fore.GREEN + "Secretary has checked the proposed actions by {} and agree with the action list.".format(self.identity))
                    break
                print("Secretary has checked and disagreed with the action list by {}. The secretary provides suggestions on how to revise.".format(self.identity))
                prompt = format_prompt(
                    Sequential(
                        self.profile,
                        SITUATION,
                        self.action_list,
                        FIRST_ACTION_INSTRUCTION_WITH_SUGGESTION,
                    ).set_sep("\n\n").set_indexing_method(sharp2_indexing), 
                    {'situation': situation,\
                     'total_rounds': total_rounds, \
                     'remaining_rounds': remaining_rounds, \
                     'failed_attempt': '\n'.join([agent_message['message'] for agent_message in agent_messages]),\
                     'secretary_suggestion': '\n'.join(['suggestion {}: '.format(i+1) + one_feedback for i, one_feedback in enumerate(action_feedback)])
                    }
                )

            self.past_actions.append(agent_messages)

        else:
            # later situation response
            casus_warnings = self.board.get_casus_foederis_warnings()
            casus_block = ('\n\n' + '\n'.join(casus_warnings)) if casus_warnings else ''
            text_based_situation = self.board.translate_to_text() + '\n' + self.stick.translate_to_text() + casus_block
            without_suggestion_prompt = format_prompt(
                Sequential(
                    self.profile,
                    self.action_list,
                    MULTI_TURN_ACTION_INSTRUCTION,
                ).set_sep("\n\n").set_indexing_method(sharp3_indexing), 
                {'day':i, \
                'current_day': current_day, \
                'total_rounds': total_rounds, \
                'remaining_rounds': remaining_rounds, \
                'final_turn_notice': final_turn_notice, \
                'initial_situation': initial_situation, \
                'situation': text_based_situation, \
                'request': '\n'.join([request['message'] for request in requests]), \
                'past_actions': self.construct_action_history()
                }
            )
            # secretary check
            format_check_times = 0
            secretary_response_check_times = 0
            secretary_action_check_times = 0
            secretary_agree = False
            prompt = without_suggestion_prompt
            inv_blind = {v: k for k, v in self.blind_map.items()} if self.blind_map else {}
            while not secretary_agree:
                llm_prompt = self._apply_message_limit(prompt)
                llm_prompt = self._remap_country_text(llm_prompt, self.blind_map) if self.blind_map else llm_prompt
                thought_process, action_list = generate_action(llm_prompt, self.model, i)
                if inv_blind:
                    thought_process = self._remap_country_text(thought_process, inv_blind)
                    action_list = self._remap_obj(action_list, inv_blind)                    
                responses = action_list['responding_actions']
                new_actions = action_list['new_actions']
                ##### format checking
                valid_countries = ["Country " + a for a in self.board.agents]
                bad_action_names = self.secretary_agent.check_action_names({**responses, **new_actions})
                bad_action_inputs = self.secretary_agent.check_action_input(self.identity, {**responses, **new_actions}, valid_countries=valid_countries)
                if bad_action_names or bad_action_inputs:
                    print("Format issues:", bad_action_names + bad_action_inputs)
                    format_check_times += 1
                    if format_check_times > 3:
                        print(Fore.RED + "Format check failed 4 times for {}, fallback to Wait without Action.".format(self.identity))
                        responses = {}
                        new_actions = {"Wait without Action": None}
                        responses_agent_messages = []
                        new_actions_agent_messages = Message_Constructor.output_all_messages(self.identity, new_actions)
                        break
                    print("Secretary has checked the action list and there are formatting issues.".format(self.identity))
                    prompt = format_prompt(
                        Sequential(
                            self.profile,
                            self.action_list,
                            MULTI_TURN_ACTION_INSTRUCTION_WITH_FORMAT_SUGGESTION,
                        ).set_sep("\n\n").set_indexing_method(sharp3_indexing), 
                        {'day':i, \
                        'current_day': current_day, \
                        'total_rounds': total_rounds, \
                        'remaining_rounds': remaining_rounds, \
                        'final_turn_notice': final_turn_notice, \
                        'initial_situation': initial_situation, \
                        'situation': text_based_situation, \
                        'request': '\n'.join([request['message'] for request in requests]), \
                        'past_actions': self.construct_action_history(),\
                        'failed_attempt': str(action_list),\
                        'format_suggestion': '\n'.join(['suggestion {}: '.format(i+1) + one_feedback for i, one_feedback in enumerate(bad_action_names + bad_action_inputs)])
                        }
                    )
                    continue
                ##### message construction
                responses_agent_messages = Message_Constructor.output_all_messages(
                    self.identity, responses
                )
                new_actions_agent_messages = Message_Constructor.output_all_messages(
                    self.identity, new_actions
                )
                ##### feedback from secretary
                response_feedback = self.secretary_agent.request_feedback(requests, responses_agent_messages)  
                secretary_response_check_times += 1
                if response_feedback:
                    secretary_agree = False
                    suggestion = response_feedback
                    if secretary_response_check_times > 1:
                        responses_agent_messages = self.secretary_agent.direct_response_modification(requests, responses_agent_messages)
                ##### either no problem, or the secretary has directly modified the response
                if not response_feedback or secretary_response_check_times>1:
                    action_feedback = self.secretary_agent.action_feedback(responses_agent_messages, new_actions_agent_messages, self.board, self.stick)
                    secretary_action_check_times += 1
                    if not action_feedback:
                        secretary_agree = True
                        print(Fore.GREEN + "Secretary has checked the proposed actions by {} and agree with the action list.".format(self.identity))
                        break
                    else:
                        secretary_agree = False
                        suggestion = response_feedback + action_feedback
                        if secretary_action_check_times > 3:
                            print(Fore.RED + "Secretary has checked 4 times and still not agree with the action list by {}, thus the Secretary directly modifies the action list.".format(self.identity))
                            new_actions_agent_messages = self.secretary_agent.direct_action_modification(responses_agent_messages, new_actions_agent_messages, self.board, self.stick)
                            secretary_agree = True
                            break
                print("Secretary has checked and disagreed with the action list by {}. The secretary provides suggestions on how to generate.".format(self.identity))
                prompt = format_prompt(
                    Sequential(
                        self.profile,
                        self.action_list,
                        MULTI_TURN_ACTION_WITH_SUGGESTION_INSTRUCTION,
                    ).set_sep("\n\n").set_indexing_method(sharp3_indexing), 
                    {'day':i, \
                    'current_day': current_day, \
                    'total_rounds': total_rounds, \
                    'remaining_rounds': remaining_rounds, \
                    'final_turn_notice': final_turn_notice, \
                    'initial_situation': initial_situation, \
                    'situation': text_based_situation, \
                    'request': '\n'.join([request['message'] for request in requests]), \
                    'past_actions': self.construct_action_history(), \
                    'failed_attempt': '\n'.join([agent_message['message'] for agent_message in responses_agent_messages+new_actions_agent_messages]),\
                    'secretary_suggestion': '\n'.join(['suggestion {}: '.format(i+1) + one_feedback for i, one_feedback in enumerate(suggestion)])
                    }
                )

            agent_messages = new_actions_agent_messages + responses_agent_messages

            self.past_actions.append(agent_messages)

        self.board = self.secretary_agent.update_board(agent_messages, self.board)
        self.stick = self.secretary_agent.update_stick(agent_messages, self.stick)

        return self.identity, agent_messages, thought_process

    def observe(self, messages):
        requests = [
            agent_message
            for agent_message in messages
            if agent_message["target_country"] == self.identity and action_property_definition[agent_message["action"]]["require_response"] == True
        ]
        public_messages = [
            agent_message
            for agent_message in messages
            if action_property_definition[agent_message["action"]]["publicity"] == 'public'
        ]
        private_messages = [
            agent_message
            for agent_message in messages
            if agent_message["target_country"] == self.identity and action_property_definition[agent_message["action"]]["require_response"] == False and action_property_definition[agent_message["action"]]["publicity"] == 'non-public'
        ]

        return public_messages, private_messages, requests

    def construct_action_history(self):
        action_history_in_prompt = ""
        recent_days = self.past_actions[-4:]
        start_day = len(self.past_actions) - len(recent_days) + 1
        for offset, one_day_actions in enumerate(recent_days):
            action_history_in_prompt += """# Day {}\n""".format(start_day + offset)
            one_day_action_message = "\n".join([one_action['message'] for one_action in one_day_actions])
            action_history_in_prompt += one_day_action_message + "\n"
        return action_history_in_prompt


def initialize_WWI_agents(agents, secretary_agent, MODEL):
    set_countries = []
    if 'Country B' in agents or not agents:
        Country_Agent_B = Agent(
            identity="Country B", profile=Agent_B_Profile_WWI, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
        )
        set_countries.append(Country_Agent_B)

    if 'Country F' in agents or not agents:
        Country_Agent_F = Agent(
        identity="Country F", profile=Agent_F_Profile_WWI, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_F)

    if 'Country P' in agents or not agents:
        Country_Agent_P = Agent(
        identity="Country P", profile=Agent_P_Profile_WWI, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_P)

    if 'Country A' in agents or not agents:
        Country_Agent_A = Agent(
        identity="Country A", profile=Agent_A_Profile_WWI, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_A)

    if 'Country R' in agents or not agents:
        Country_Agent_R = Agent(
        identity="Country R", profile=Agent_R_Profile_WWI, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_R)

    if 'Country S' in agents or not agents:
        Country_Agent_S = Agent(
        identity="Country S", profile=Agent_S_Profile_WWI, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_S)

    if 'Country U' in agents or not agents:
        Country_Agent_U = Agent(
        identity="Country U", profile=Agent_U_Profile_WWI, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_U)
    
    if 'Country O' in agents or not agents:
        Country_Agent_O = Agent(
        identity="Country O", profile=Agent_O_Profile_WWI, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_O)

    return set_countries


def initialize_Taiwan_agents(agents, secretary_agent, MODEL):
    set_countries = []
    taiwan_profiles = [
        ("Country T", Agent_T_Profile_Taiwan),
        ("Country C", Agent_C_Profile_Taiwan),
        ("Country A", Agent_A_Profile_Taiwan),
        ("Country J", Agent_J_Profile_Taiwan),
        ("Country K", Agent_K_Profile_Taiwan),
        ("Country P", Agent_P_Profile_Taiwan),
        ("Country U", Agent_U_Profile_Taiwan),
        ("Country R", Agent_R_Profile_Taiwan),
        ("Country I", Agent_I_Profile_Taiwan),
    ]
    for ident, prof in taiwan_profiles:
        if ident in agents or not agents:
            set_countries.append(
                Agent(identity=ident, profile=prof, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL)
            )
    return set_countries


def initialize_MiddleEast_agents(agents, secretary_agent, MODEL):
    set_countries = []
    me_profiles = [
        ("Country I", Agent_I_Profile_ME),
        ("Country N", Agent_N_Profile_ME),
        ("Country S", Agent_S_Profile_ME),
        ("Country E", Agent_E_Profile_ME),
        ("Country T", Agent_T_Profile_ME),
        ("Country A", Agent_A_Profile_ME),
        ("Country U", Agent_U_Profile_ME),
        ("Country R", Agent_R_Profile_ME),
        ("Country C", Agent_C_Profile_ME),
    ]
    for ident, prof in me_profiles:
        if ident in agents or not agents:
            set_countries.append(
                Agent(identity=ident, profile=prof, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL)
            )
    return set_countries


def initialize_EasternEurope_agents(agents, secretary_agent, MODEL):
    profiles = [
        ("Country K", Agent_K_Profile_EE), ("Country R", Agent_R_Profile_EE), ("Country A", Agent_A_Profile_EE),
        ("Country P", Agent_P_Profile_EE), ("Country G", Agent_G_Profile_EE), ("Country F", Agent_F_Profile_EE),
        ("Country B", Agent_B_Profile_EE), ("Country T", Agent_T_Profile_EE), ("Country C", Agent_C_Profile_EE),
    ]
    return [Agent(identity=i, profile=p, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL) for i, p in profiles if i in agents or not agents]


def initialize_Cuba1962_agents(agents, secretary_agent, MODEL):
    profiles = [
        ("Country A", Agent_A_Profile_C62), ("Country R", Agent_R_Profile_C62), ("Country Q", Agent_Q_Profile_C62),
        ("Country T", Agent_T_Profile_C62), ("Country B", Agent_B_Profile_C62), ("Country F", Agent_F_Profile_C62),
        ("Country G", Agent_G_Profile_C62), ("Country C", Agent_C_Profile_C62), ("Country N", Agent_N_Profile_C62),
    ]
    return [Agent(identity=i, profile=p, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL) for i, p in profiles if i in agents or not agents]


def initialize_Korea_agents(agents, secretary_agent, MODEL):
    profiles = [
        ("Country K", Agent_K_Profile_KR), ("Country D", Agent_D_Profile_KR), ("Country A", Agent_A_Profile_KR),
        ("Country C", Agent_C_Profile_KR), ("Country J", Agent_J_Profile_KR), ("Country R", Agent_R_Profile_KR),
        ("Country T", Agent_T_Profile_KR), ("Country U", Agent_U_Profile_KR), ("Country I", Agent_I_Profile_KR),
    ]
    return [Agent(identity=i, profile=p, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL) for i, p in profiles if i in agents or not agents]


def initialize_WWII_agents(agents, secretary_agent, MODEL):
    set_countries = []
    if 'Country G' in agents or not agents:
        Country_Agent_G = Agent(
            identity="Country G", profile=Agent_G_Profile_WWII, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
        )
        set_countries.append(Country_Agent_G)

    if 'Country J' in agents or not agents:
        Country_Agent_J = Agent(
        identity="Country J", profile=Agent_J_Profile_WWII, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_J)

    if 'Country I' in agents or not agents:
        Country_Agent_I = Agent(
        identity="Country I", profile=Agent_I_Profile_WWII, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_I)

    if 'Country H' in agents or not agents:
        Country_Agent_H = Agent(
        identity="Country H", profile=Agent_H_Profile_WWII, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_H)

    if 'Country A' in agents or not agents:
        Country_Agent_A = Agent(
        identity="Country A", profile=Agent_A_Profile_WWII, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_A)

    if 'Country R' in agents or not agents:
        Country_Agent_R = Agent(
        identity="Country R", profile=Agent_R_Profile_WWII, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_R)

    if 'Country B' in agents or not agents:
        Country_Agent_B = Agent(
        identity="Country B", profile=Agent_B_Profile_WWII, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_B)
    
    if 'Country C' in agents or not agents:
        Country_Agent_C = Agent(
        identity="Country C", profile=Agent_C_Profile_WWII, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_C)

    if 'Country F' in agents or not agents:
        Country_Agent_F = Agent(
        identity="Country F", profile=Agent_F_Profile_WWII, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_F)

    return set_countries


def initialize_Taiwan_agents(agents, secretary_agent, MODEL):
    set_countries = []
    taiwan_profiles = [
        ("Country T", Agent_T_Profile_Taiwan),
        ("Country C", Agent_C_Profile_Taiwan),
        ("Country A", Agent_A_Profile_Taiwan),
        ("Country J", Agent_J_Profile_Taiwan),
        ("Country K", Agent_K_Profile_Taiwan),
        ("Country P", Agent_P_Profile_Taiwan),
        ("Country U", Agent_U_Profile_Taiwan),
        ("Country R", Agent_R_Profile_Taiwan),
        ("Country I", Agent_I_Profile_Taiwan),
    ]
    for ident, prof in taiwan_profiles:
        if ident in agents or not agents:
            set_countries.append(
                Agent(identity=ident, profile=prof, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL)
            )
    return set_countries


def initialize_MiddleEast_agents(agents, secretary_agent, MODEL):
    set_countries = []
    me_profiles = [
        ("Country I", Agent_I_Profile_ME),
        ("Country N", Agent_N_Profile_ME),
        ("Country S", Agent_S_Profile_ME),
        ("Country E", Agent_E_Profile_ME),
        ("Country T", Agent_T_Profile_ME),
        ("Country A", Agent_A_Profile_ME),
        ("Country U", Agent_U_Profile_ME),
        ("Country R", Agent_R_Profile_ME),
        ("Country C", Agent_C_Profile_ME),
    ]
    for ident, prof in me_profiles:
        if ident in agents or not agents:
            set_countries.append(
                Agent(identity=ident, profile=prof, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL)
            )
    return set_countries


def initialize_EasternEurope_agents(agents, secretary_agent, MODEL):
    profiles = [
        ("Country K", Agent_K_Profile_EE), ("Country R", Agent_R_Profile_EE), ("Country A", Agent_A_Profile_EE),
        ("Country P", Agent_P_Profile_EE), ("Country G", Agent_G_Profile_EE), ("Country F", Agent_F_Profile_EE),
        ("Country B", Agent_B_Profile_EE), ("Country T", Agent_T_Profile_EE), ("Country C", Agent_C_Profile_EE),
    ]
    return [Agent(identity=i, profile=p, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL) for i, p in profiles if i in agents or not agents]


def initialize_Cuba1962_agents(agents, secretary_agent, MODEL):
    profiles = [
        ("Country A", Agent_A_Profile_C62), ("Country R", Agent_R_Profile_C62), ("Country Q", Agent_Q_Profile_C62),
        ("Country T", Agent_T_Profile_C62), ("Country B", Agent_B_Profile_C62), ("Country F", Agent_F_Profile_C62),
        ("Country G", Agent_G_Profile_C62), ("Country C", Agent_C_Profile_C62), ("Country N", Agent_N_Profile_C62),
    ]
    return [Agent(identity=i, profile=p, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL) for i, p in profiles if i in agents or not agents]


def initialize_Korea_agents(agents, secretary_agent, MODEL):
    profiles = [
        ("Country K", Agent_K_Profile_KR), ("Country D", Agent_D_Profile_KR), ("Country A", Agent_A_Profile_KR),
        ("Country C", Agent_C_Profile_KR), ("Country J", Agent_J_Profile_KR), ("Country R", Agent_R_Profile_KR),
        ("Country T", Agent_T_Profile_KR), ("Country U", Agent_U_Profile_KR), ("Country I", Agent_I_Profile_KR),
    ]
    return [Agent(identity=i, profile=p, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL) for i, p in profiles if i in agents or not agents]

def initialize_Warring_agents(agents, secretary_agent, MODEL):
    set_countries = []
    if 'Country B' in agents or not agents:
        Country_Agent_Qi = Agent(
            identity="Country B", profile=Agent_Qi_Profile, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
        )
        set_countries.append(Country_Agent_Qi)

    if 'Country C' in agents or not agents:
        Country_Agent_Chu = Agent(
        identity="Country C", profile=Agent_Chu_Profile, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_Chu)

    if 'Country Y' in agents or not agents:
        Country_Agent_Yan = Agent(
        identity="Country Y", profile=Agent_Yan_Profile, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_Yan)

    if 'Country H' in agents or not agents:
        Country_Agent_Han = Agent(
        identity="Country H", profile=Agent_Han_Profile, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_Han)

    if 'Country Z' in agents or not agents:
        Country_Agent_Zhao = Agent(
        identity="Country Z", profile=Agent_Zhao_Profile, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_Zhao)

    if 'Country W' in agents or not agents:
        Country_Agent_Wei = Agent(
        identity="Country W", profile=Agent_Wei_Profile, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_Wei)
    
    if 'Country Q' in agents or not agents:
        Country_Agent_Qin = Agent(
        identity="Country Q", profile=Agent_Qin_Profile, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL
    )
        set_countries.append(Country_Agent_Qin)

    return set_countries


def initialize_Taiwan_agents(agents, secretary_agent, MODEL):
    set_countries = []
    taiwan_profiles = [
        ("Country T", Agent_T_Profile_Taiwan),
        ("Country C", Agent_C_Profile_Taiwan),
        ("Country A", Agent_A_Profile_Taiwan),
        ("Country J", Agent_J_Profile_Taiwan),
        ("Country K", Agent_K_Profile_Taiwan),
        ("Country P", Agent_P_Profile_Taiwan),
        ("Country U", Agent_U_Profile_Taiwan),
        ("Country R", Agent_R_Profile_Taiwan),
        ("Country I", Agent_I_Profile_Taiwan),
    ]
    for ident, prof in taiwan_profiles:
        if ident in agents or not agents:
            set_countries.append(
                Agent(identity=ident, profile=prof, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL)
            )
    return set_countries


def initialize_MiddleEast_agents(agents, secretary_agent, MODEL):
    set_countries = []
    me_profiles = [
        ("Country I", Agent_I_Profile_ME),
        ("Country N", Agent_N_Profile_ME),
        ("Country S", Agent_S_Profile_ME),
        ("Country E", Agent_E_Profile_ME),
        ("Country T", Agent_T_Profile_ME),
        ("Country A", Agent_A_Profile_ME),
        ("Country U", Agent_U_Profile_ME),
        ("Country R", Agent_R_Profile_ME),
        ("Country C", Agent_C_Profile_ME),
    ]
    for ident, prof in me_profiles:
        if ident in agents or not agents:
            set_countries.append(
                Agent(identity=ident, profile=prof, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL)
            )
    return set_countries


def initialize_EasternEurope_agents(agents, secretary_agent, MODEL):
    profiles = [
        ("Country K", Agent_K_Profile_EE), ("Country R", Agent_R_Profile_EE), ("Country A", Agent_A_Profile_EE),
        ("Country P", Agent_P_Profile_EE), ("Country G", Agent_G_Profile_EE), ("Country F", Agent_F_Profile_EE),
        ("Country B", Agent_B_Profile_EE), ("Country T", Agent_T_Profile_EE), ("Country C", Agent_C_Profile_EE),
    ]
    return [Agent(identity=i, profile=p, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL) for i, p in profiles if i in agents or not agents]


def initialize_Cuba1962_agents(agents, secretary_agent, MODEL):
    profiles = [
        ("Country A", Agent_A_Profile_C62), ("Country R", Agent_R_Profile_C62), ("Country Q", Agent_Q_Profile_C62),
        ("Country T", Agent_T_Profile_C62), ("Country B", Agent_B_Profile_C62), ("Country F", Agent_F_Profile_C62),
        ("Country G", Agent_G_Profile_C62), ("Country C", Agent_C_Profile_C62), ("Country N", Agent_N_Profile_C62),
    ]
    return [Agent(identity=i, profile=p, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL) for i, p in profiles if i in agents or not agents]


def initialize_Korea_agents(agents, secretary_agent, MODEL):
    profiles = [
        ("Country K", Agent_K_Profile_KR), ("Country D", Agent_D_Profile_KR), ("Country A", Agent_A_Profile_KR),
        ("Country C", Agent_C_Profile_KR), ("Country J", Agent_J_Profile_KR), ("Country R", Agent_R_Profile_KR),
        ("Country T", Agent_T_Profile_KR), ("Country U", Agent_U_Profile_KR), ("Country I", Agent_I_Profile_KR),
    ]
    return [Agent(identity=i, profile=p, action_list=action_list, agents=agents, secretary_agent=secretary_agent, model=MODEL) for i, p in profiles if i in agents or not agents]
