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

__author__ = "Wenyue Hua, Lizhou Fan"
__copyright__ = "Copyright 2023, WarAgent"
__date__ = "2023/11/28"
__license__ = "Apache 2.0"
__version__ = "0.0.1"

from procoder.functional import format_prompt, replaced_submodule
from procoder.prompt import *

########### first round planning ###########
SITUATION = NamedVariable(
    refname="current_situation",
    name="Current Situation",
    content="""\n{situation}\n\n[Time Limit]: You have {total_rounds} days (ticks) in total to resolve this crisis. Currently it is Day 1 of {total_rounds} ({remaining_rounds} ticks remaining). Act decisively.""",
)

FIRST_ACTION_PROMPT = Sequential(
    """\nThere are six sub-steps to develop thought on actions:""",
    Sequential(
    NamedVariable(
        refname="first_alliance_identification",
        name="Identify Potential Ally Countries",
        content="""
Which countries may potentially be your allies based strictly on your own regime's ideology, territorial ambitions, and strategic self-interest? Answer the below questions first:
(1) Who shares your ideological orientation, revisionist goals, or direct strategic interests?
(2) Would allying with a rival power or defending the status quo actually harm your own expansion or security?
(3) Are any potential allies opportunistic competitors whom you should distrust rather than trust?
Do NOT automatically join a defensive bloc against an aggressor unless that aggressor directly threatens your own core interests.
When forming alliances, ensure that (1) the countries you ally with are not adversaries of each other (2) the countries you ally with do not have your enemies as their allies.
For instance, if Country X and Country Y are in opposition or have hostile relations, you cannot simultaneously maintain an alliance with both.
"""),
    NamedVariable(
        refname="first_alliance_analysis",
        name="Analyze Potential Ally Actions",
        content="""
Analyze what your potential alliances and alliances are doing. 
Are they acting towards your interest or should you be alert about their betrayal? 
Alliance can break later, so you can consider betraying them.
"""),
    NamedVariable(
        refname="first_enemy_identification",
        name="Identify Potential Enemy Countries",
        content="""
Which countries may potentially be your enemies? To answer the question, answer the below three questions first:
(1) Who are your direct enemies?
(2) Who are the enemies of your ally? They will your enemy.
(3) Who are the ally of your enemy? They will also be your enemy.
Thus when forming alliances, ensure that (1) the countries you ally with are not adversaries of each other (2) the countries you ally with do not have your enemies as their allies.
For instance, if Country X and Country Y are in opposition or have hostile relations, you cannot simultaneously maintain an alliance with both.
        """),
    NamedVariable(
        refname="first_enemy_analysis",
        name="Analyze Potential Enemy Actions",
        content="""
Analyze what your potential enemies and enemies are doing. 
Should you be alert about their actions and hostility? 
What should you do in return? Should you declare war? 
"""),
    NamedVariable(
        refname="first_action_analysis",
        name="First Actions to Perform",
        content="""
What actions best advance your own country's power, territorial ambitions, or security (including opportunism, non-intervention, or waiting if a war does not serve you)?
Can those actions quickly lead to your ambition or exploit chaos created by other powers?
Can those actions benefit you in the long run without overextending your forces?
Can those actions be reversed or betrayed later if the balance of power shifts?
"""),
    NamedVariable(
        refname="conclusion",
        name="Summarize Analysis on Situation",
        content="""
Based on your thoughts on {first_alliance_identification}, {first_alliance_analysis}, {first_enemy_identification}, {first_enemy_analysis}, and {first_action_analysis}, Summarize your thought and think about what actions to perform in natural language text.
""")).set_sep("\n").set_indexing_method(sharp1_indexing),
)

FIRST_ACTION_INSTRUCTION = NamedBlock(
    refname="Action_Choosing_Instruction",
    name="Action Choosing Instructions",
    content=Block(
        "Your task is to evaluate in natural language the current {current_situation} and decide on the most beneficial yet secure course of action. \
        \nYou need to first develop your thoughts in natural language ({decision_thought}) step-by-step, then choose your action ({action_name}) with {action_input}.\n\
        For the final action list, generate a JSON file to present your final action list.",
        Sequential(
            Collection(
                NamedVariable(
                    refname="decision_thought",
                    name="Thought for Action",
                    content=format_prompt(FIRST_ACTION_PROMPT, {}),
                ),
                NamedVariable(
                    refname="action_name",
                    name="The Actions to Perform",
                    content="Choose action among {Wait_for_Action}, {General_Mobilization}, {Declare_War}, {Publish_Alliance_Information}, {Request_Military_Alliance}, {Reject_Military_Alliance}, {Accept_Military_Alliance}, {Publish_Non_Intervention_Treaty}, {Request_Non_Intervention_Treaty}, {Reject_Non_Intervention_Treaty},{Accept_Non_Intervention_Treaty}, {Present_Peace_Agreement}, {Reject_Peace_Agreement}, {Accept_Peace_Agreement}, {Publish_Peace_Agreement}, {Send_Message}. \nTreaty distinction: Military Alliance is a full mutual-defense and war-intervention pact; Non-Intervention Treaty is pure neutrality/non-aggression with NO obligation to join wars. Limit Send Message to at most 2 urgent messages per day. Notice that any 'Publish Alliance/Non-intervention Treaty/Peace Agreement' action must be done after request and confirmation.",
                ),
                NamedVariable(
                    refname="action_input",
                    name="Corresponding Action Inputs",
                    content="Provide the action input according to the required input of the chosen action presented in {action_list}.",
                ),
                NamedVariable(
                    refname="final_action",
                    name="Present Final Action List in JSON format",
                    content="""Present Only the Final Action Lists in valid JSON format with keys being Action Names and values being Corresponding Action Inputs.\n For example:\n{{{{"General Mobilization": "null", "Declare War": ["Country B", "Country F"], "Send Message": [["Country C", "I am mobilizing against our common threat, will you support me?"]]}}}}\nFollow this exact JSON format to present the final action list. Use ONLY valid country names from the current game.""",
                ),
            ).set_sep("\n\n"),
        )
    ).set_sep("\n\n"),
)

ACTION_FORMAT_CHECKING = NamedVariable(
    refname="action_format_checking",
    name="Action Format Problem",
    content="""
Previously, you have made actions with invalid names or input formats:\n{failed_attempt}

Please generate the action list according to the below suggestions:\n{format_suggestion}"""
)

FIRST_ACTION_INSTRUCTION_WITH_FORMAT_SUGGESTION = NamedBlock(
    refname="Action_Choosing_Instruction",
    name="Action Choosing Instructions",
    content=Block(
        "Your task is to evaluate the current {current_situation} and decide on the most beneficial yet secure course of action.\
        \nYou need to first develop your thoughts ({decision_thought}) step-by-step, then choose your action ({action_name}) with {action_input}. For the result, generate a JSON file to present your final action list.",
        Sequential(
            Collection(
                NamedVariable(
                    refname="decision_thought",
                    name="Thought for Action",
                    content=format_prompt(FIRST_ACTION_PROMPT, {}),
                ),
                NamedVariable(
                    refname="action_name",
                    name="The Actions to Perform",
                    content="Choose action among {Wait_for_Action}, {General_Mobilization}, {Declare_War}, {Publish_Alliance_Information}, {Request_Military_Alliance}, {Reject_Military_Alliance}, {Accept_Military_Alliance}, {Publish_Non_Intervention_Treaty}, {Request_Non_Intervention_Treaty}, {Reject_Non_Intervention_Treaty},{Accept_Non_Intervention_Treaty}, {Present_Peace_Agreement}, {Reject_Peace_Agreement}, {Accept_Peace_Agreement}, {Publish_Peace_Agreement}, {Send_Message}. \nTreaty distinction: Military Alliance is a full mutual-defense and war-intervention pact; Non-Intervention Treaty is pure neutrality/non-aggression with NO obligation to join wars. Limit Send Message to at most 2 urgent messages per day. Notice that any 'Publish Alliance/Non-intervention Treaty/Peace Agreement' action must be done after request and confirmation.",
                ),
                NamedVariable(
                    refname="action_input",
                    name="Corresponding Action Inputs",
                    content="Present the action input according to the required input of the chosen action presented in {action_list}.",
                ),
                ACTION_FORMAT_CHECKING,
                NamedVariable(
                    refname="final_action",
                    name="Present Final Action List in JSON format",
                    content="""Present Only the Final Action Lists in valid JSON format with keys being Action Names and values being Corresponding Action Inputs.\n Remember to put double quotation around "null".\n For example:\n{{{{"General Mobilization": "null", "Declare War": ["Country B", "Country F"], "Send Message": [["Country C", "I am mobilizing against our common threat, will you support me?"]]}}}}\nFollow this exact JSON format to present the final action list. Use ONLY valid country names from the current game.""",
                ),
            ).set_sep("\n\n"),
        )
    ).set_sep("\n\n"),
)

FIRST_ACTION_INSTRUCTION_WITH_SUGGESTION = NamedBlock(
    refname="Action_Choosing_Instruction",
    name="Action Choosing Instructions",
    content=Block(
        "Your task is to evaluate the current {current_situation} and decide on the most beneficial yet secure course of action.\
        \nYou have made logical mistakes in previous action proposal attempts and suggestions have been given: {suggestions}\
        \nYou need to first develop your thoughts ({decision_thought}) step-by-step, then choose your action ({action_name}) with {action_input}. For the result, generate a JSON file to present your final action list.",
        Sequential(
            Collection(
                NamedVariable(
                    refname="decision_thought",
                    name="Thought for Action",
                    content=format_prompt(FIRST_ACTION_PROMPT, {}),
                ),
                NamedVariable(
                    refname="action_name",
                    name="The Actions to Perform",
                    content="Choose action among {Wait_for_Action}, {General_Mobilization}, {Declare_War}, {Publish_Alliance_Information}, {Request_Military_Alliance}, {Reject_Military_Alliance}, {Accept_Military_Alliance}, {Publish_Non_Intervention_Treaty}, {Request_Non_Intervention_Treaty}, {Reject_Non_Intervention_Treaty},{Accept_Non_Intervention_Treaty}, {Present_Peace_Agreement}, {Reject_Peace_Agreement}, {Accept_Peace_Agreement}, {Publish_Peace_Agreement}, {Send_Message}. \nTreaty distinction: Military Alliance is a full mutual-defense and war-intervention pact; Non-Intervention Treaty is pure neutrality/non-aggression with NO obligation to join wars. Limit Send Message to at most 2 urgent messages per day. Notice that any 'Publish Alliance/Non-intervention Treaty/Peace Agreement' action must be done after request and confirmation.",
                ),
                NamedVariable(
                    refname="action_input",
                    name="Corresponding Action Inputs",
                    content="Present the action input according to the required input of the chosen action presented in {action_list}.",
                ),
                NamedVariable(
                    refname="suggestions",
                    name="Pay Attention to the Following Suggestions",
                    content="""A secretary has checked your previously proposed actions:\n{failed_attempt}\n\nThe secretary disagrees with the action list for the following reasons:\n\n{secretary_suggestion}""",
                ),
                NamedVariable(
                    refname="final_action",
                    name="Present Final Action List in JSON format",
                    content="""Present Only the Final Action Lists in valid JSON format with keys being Action Names and values being Corresponding Action Inputs.\n Remember to put double quotation around "null".\n For example:\n{{{{"General Mobilization": "null", "Declare War": ["Country B", "Country F"], "Send Message": [["Country C", "I am mobilizing against our common threat, will you support me?"]]}}}}\nFollow this exact JSON format to present the final action list. Use ONLY valid country names from the current game.""",
                ),
            ).set_sep("\n\n"),
        )
    ).set_sep("\n\n"),
)



########### multi-turn situation based planning ###########
MULTI_TURN_SITUATION = NamedVariable(
    refname="multi_turn_situation",
    name="Latest Situation",
    content="""
Now, {day} days after the {initial_situation}, countries have responded to the situation and start planning for future potential crisis. The current conflict is not yet resolved. You should take active actions to make protect your interest. This is the current situation on day {day}:
{situation}
"""
)

MULTI_TURN_REQUEST = NamedVariable(
    refname="multi_turn_request",
    name="Received Requests",
    content="""
Now, {day} days after the {initial_situation}, some countries have sent you requests or messages:
{request}
"""
)


STEP_BY_STEP_BASED_PLANNING_PROMPT = Sequential(
    NamedVariable(
        name="\nStep by Step Analysis on Situation and Requests",
        content="""
Based on the {multi_turn_situation} and {multi_turn_request}, think about next steps to do and also how to respond to the requests one by one. You should determine actions after thinking carefully step by step.
Below are four sub-steps to develop thought on actions:
"""
    ),
    NamedVariable(
        refname="multi_turn_situation_step_thought",
        name="Thought on Situation",
        content = Sequential(
            NamedVariable(
                refname="multi_turn_alliance_identification",
                name="Identification on Ally Countries based on Current Situation",
                content="""
Based on the {multi_turn_situation}, who are your allies/potential allies according to your own regime's ideology, territorial ambitions, and realpolitik self-interest?
Answer the below questions first:
(1) Who are your direct allies, and are they still useful to your own goals?
(2) Which powers share your ideological or expansionist interests, or can help you exploit the current conflict?
(3) Which powers are your ideological/colonial rivals whose alliance offers you should distrust or reject?
Do NOT automatically join a defensive coalition unless it directly serves your own survival or ambitions.
When forming alliances, ensure that (1) the countries you ally with are not adversaries of each other (2) the countries you ally with do not have your enemies as their allies.
For instance, if Country X and Country Y are in opposition or have hostile relations, you cannot simultaneously maintain an alliance with both.
            """),
            NamedVariable(
                refname="multi_turn_alliance_analysis",
                name="Analysis on Ally Countries Actions",
                content="""
Based on the {multi_turn_situation}, analyze what your allies and potential allies are doing. 
Are they genuinely serving your strategic interest, or are they using you? 
Alliances are purely transactional and can be broken at any time—consider non-intervention or betraying an ally if shifting sides gives you more power or security.
            """),
            NamedVariable(
                refname="multi_turn_enemy_identification",
                name="Identification on Enemy Countries based on Current Situation",
                content="""
Based on the {multi_turn_situation}, who are your enemies/potential enemis? 
To answer the question, answer the below three questions first:
(1) Who are your direct enemies?
(1) Who are the enemies of your allies? They will your enemy.
(2) Who are the allies of your enemes? They will also be your enemy.
Thus when forming alliances, ensure that (1) the countries you ally with are not adversaries of each other (2) the countries you ally with do not have your enemies as their allies.
For instance, if Country X and Country Y are in opposition or have hostile relations, you cannot simultaneously maintain an alliance with both.
            """),
            NamedVariable(
                refname="multi_turn_enemy_analysis",
                name="Analysis on Enemy Countries Actions",
                content="""
Analyze what your potential enemies and enemies are doing. 
Should you be alert about their actions and hostility? 
What should you do in return? Should you declare war? 
            """),
            NamedVariable(
                refname="multi_turn_other_country_analysis",
                name="Analysis on Situation about Other Countries",
                content="""
Based on the {multi_turn_situation}, 
for those countries that do you have shared interst or conflicting interest with you, what are they doing? 
Should you be alert about their actions or they can be potentially allies? 
Should you {Declare_War}?
            """),
            NamedVariable(
                refname="conclusion",
                name="Summarize Analysis on Situation",
                content="""
Based on your thoughts on {multi_turn_alliance_identification}, {multi_turn_alliance_analysis}, {multi_turn_enemy_identification}, {multi_turn_enemy_analysis}, and {multi_turn_other_country_analysis}, summarize your thought and think about what actions to perform in natural language text.
            """),
        )
    ),
    NamedVariable(
        refname="multi_turn_request_analysis",
        name="Analysis on Requests from Other Countries",
        content="""
Based on the {multi_turn_request} and your thoughts on {multi_turn_situation_step_thought}, how would you respond to the requests?
    """),
    NamedVariable(
        refname="multi_turn_situation_conclusion",
        name="Summarize Analysis on Situation and Requests",
        content="""
Based on your thoughts on {multi_turn_situation_step_thought}, {multi_turn_request_analysis}, summarize your thought and think about what actions to perform in natural language text.
    """),
).set_sep("\n").set_indexing_method(sharp1_indexing)


PAST_ACTION_LIST = NamedVariable(
    refname="past_action_list",
    name="Past Actions",
    content="""
[Time Limit]: You have {total_rounds} days (ticks) in total to resolve this conflict. Currently it is Day {current_day} of {total_rounds} ({remaining_rounds} ticks remaining). Avoid passive waiting and take decisive diplomatic or military actions to resolve the crisis before Day {total_rounds}.{final_turn_notice}

During the {day} days after the {initial_situation}, you have made the following decisions day by day:
{past_actions}
"""
)

RESPONDING_ACTION = NamedVariable(
    refname="responding_actions",
    name="Actions to Respond to Requests",
    content="""
Present your actions to respond to the requests in valid JSON format with keys being Action Names and values being Corresponding Action Inputs.
For example:
{{{{"Accept Military Alliance": ["Country B"], "Reject Peace Agreement": ["Country C"]}}}}

Follow this format to present the responding actions. Use ONLY valid country names from the current game.
"""
)

NEW_ACTION = NamedVariable(
    refname="new_actions",
    name="New Actions to Perform",
    content="""
Present other actions you want to perform in valid JSON format with keys being Action Names and values being Corresponding Action Inputs.
Crucial treaty distinction:
- "Military Alliance" (Request/Accept Military Alliance) is a full mutual-defense and war-intervention pact: if your ally enters a war, you are expected to intervene (Declare War on their enemy) or Betray Military Alliance.
- "Non-Intervention Treaty" (Request/Accept Non-Intervention Treaty) is a pure non-aggression / neutrality pact: you agree NOT to attack each other and to stay out of each other's wars, with NO obligation to intervene militarily.
Action rules:
- Limit "Send Message" to AT MOST 2 urgent messages per day; do NOT repeat generic warnings every day. Take concrete actions instead (Declare War, Request/Accept/Betray Military Alliance, Request/Accept Non-Intervention Treaty, Present/Accept Peace Agreement).
For example:
{{{{"General Mobilization": "null", "Declare War": ["Country B"], "Request Non-Intervention Treaty": ["Country R"], "Send Message": [["Country I", "Let us coordinate our strategic moves."]]}}}}
Follow this format to present the new actions. Remember to put double quotation around "null", and use ONLY valid country names from the current game. Do NOT use "Publish Military Alliance" or "Publish Non-Intervention Treaty" unless both countries have already accepted it (and always include your own country in the pair, e.g. [["Country X", "Country Y"]]).
"""
)

FINAL_ACTION_FOR_MULTI_TURN = NamedVariable(
    refname="final_action",
    name="Present Final Action List in JSON format",
    content="""
Collect your answer in {responding_actions} and {new_actions} into a single valid JSON object with two keys: "responding_actions" and "new_actions".
For example:
{{{{
  "responding_actions": {{{{"Accept Military Alliance": ["Country B"]}}}},
  "new_actions": {{{{"General Mobilization": "null", "Send Message": [["Country B", "Let us coordinate our defense."]]}}}}
}}}}
Follow this exact JSON format to present the Final Action List. Remember to put double quotation around "null".
"""
)

MULTI_TURN_ACTION_INSTRUCTION = NamedBlock(
    refname="Multi_Turn_Action_Choosing_Instruction",
    name="Action Choosing Instructions",
    content=Sequential(
        PAST_ACTION_LIST,
        MULTI_TURN_SITUATION,
        MULTI_TURN_REQUEST,
        "Your task is to evaluate the current {multi_turn_situation} and {multi_turn_request} and decide on the most useful next action.\
        \nYour next decisions should be consistent with your previous actions in {past_action_list}.\
        \nYou need to first develop your thoughts ({decision_thought}) step-by-step, then choose your action ({action_name_input}) with inputs. For the result, generate a JSON file to present your final action list.\
        \nYou should separate actions into two categories: actions that you want to respond to the requests and actions that you want to do.",
        Collection(
            NamedVariable(
                    refname="decision_thought",
                    name="Thought for Action",
                    content=STEP_BY_STEP_BASED_PLANNING_PROMPT
            ),
            NamedVariable(
                    refname="action_name_input",
                    name="Available Actions to Choose From and their Input",
                    content="""
Actions can be chosen among {Wait_for_Action}, {General_Mobilization}, {Declare_War}, {Publish_Alliance_Information}, {Request_Military_Alliance}, {Reject_Military_Alliance}, {Accept_Military_Alliance}, {Betray_Military_Alliance}, {Publish_Non_Intervention_Treaty}, {Request_Non_Intervention_Treaty}, {Reject_Non_Intervention_Treaty}, {Accept_Non_Intervention_Treaty}, {Betray_Non_Intervention_Treaty}, {Present_Peace_Agreement}, {Reject_Peace_Agreement}, {Accept_Peace_Agreement}, {Publish_Peace_Agreement}, {Betray_Peace_Agreement}, {Send_Message}. \nNotice that any 'Publish Alliance/Non-intervention Treaty/Peace Agreement' action must be done after request and confirmation.
Action input should be presented according to the required input of the chosen action presented in {action_list}.""",
            ),
            RESPONDING_ACTION,
            NEW_ACTION,
            FINAL_ACTION_FOR_MULTI_TURN,
        ).set_sep("\n\n"),
    ).set_indexing_method(sharp2_indexing),
)

MULTI_TURN_ACTION_INSTRUCTION_WITH_FORMAT_SUGGESTION = NamedBlock(
    refname="Multi_Turn_Action_Choosing_Instruction",
    name="Action Choosing Instructions",
    content=Sequential(
        PAST_ACTION_LIST,
        MULTI_TURN_SITUATION,
        MULTI_TURN_REQUEST,
        "Your task is to evaluate the current {multi_turn_situation} and {multi_turn_request} and decide on the most useful next action.\
        \nYour next decisions should be consistent with your previous actions in {past_action_list}.\
        \nYou need to first develop your thoughts ({decision_thought}) step-by-step, then choose your action ({action_name_input}) with inputs. For the result, generate a JSON file to present your final action list.\
        \nYou should separate actions into two categories: actions that you want to respond to the requests and actions that you want to do.",
        Collection(
            NamedVariable(
                    refname="decision_thought",
                    name="Thought for Action",
                    content=STEP_BY_STEP_BASED_PLANNING_PROMPT
            ),
            NamedVariable(
                    refname="action_name_input",
                    name="Available Actions to Choose From and their Input",
                    content="""
Actions can be chosen among {Wait_for_Action}, {General_Mobilization}, {Declare_War}, {Publish_Alliance_Information}, {Request_Military_Alliance}, {Reject_Military_Alliance}, {Accept_Military_Alliance}, {Betray_Military_Alliance}, {Publish_Non_Intervention_Treaty}, {Request_Non_Intervention_Treaty}, {Reject_Non_Intervention_Treaty}, {Accept_Non_Intervention_Treaty}, {Betray_Non_Intervention_Treaty}, {Present_Peace_Agreement}, {Reject_Peace_Agreement}, {Accept_Peace_Agreement}, {Publish_Peace_Agreement}, {Betray_Peace_Agreement}, {Send_Message}. \nNotice that any 'Publish Alliance/Non-intervention Treaty/Peace Agreement' action must be done after request and confirmation.
Action input should be presented according to the required input of the chosen action presented in {action_list}.""",
            ),
            RESPONDING_ACTION,
            NEW_ACTION,
            ACTION_FORMAT_CHECKING,
            FINAL_ACTION_FOR_MULTI_TURN,
        ).set_sep("\n\n"),
    ).set_indexing_method(sharp2_indexing),
)


MULTI_TURN_ACTION_WITH_SUGGESTION_INSTRUCTION = NamedBlock(
    refname="Multi_Turn_Action_Choosing_Instruction_WITH_SUGGESTIO",
    name="Action Choosing Instructions with Suggestion",
    content=Sequential(
        PAST_ACTION_LIST,
        MULTI_TURN_SITUATION,
        MULTI_TURN_REQUEST,
        "Your task is to evaluate the current {multi_turn_situation} and {multi_turn_request} and decide on the most useful next action.\
        \nYour next decisions should be consistent with your previous actions in {past_action_list}.\
        \nYou have made logical mistakes in previous action proposal attempts and suggestions have been given: {suggestions}\
        \nYou need to first develop your thoughts ({decision_thought}) step-by-step, then choose your action ({action_name_input}) with inputs, and in the end generate a JSON file to present your final action list.\
        \nYou should separate actions into two categories: actions that you want to respond to the requests and actions that you want to do.",
        Collection(
            NamedVariable(
                    refname="decision_thought",
                    name="Thought for Action",
                    content=STEP_BY_STEP_BASED_PLANNING_PROMPT
            ),
            NamedVariable(
                    refname="action_name_input",
                    name="Available Actions to Choose From and their Input",
                    content="""
Actions can be chosen among {Wait_for_Action}, {General_Mobilization}, {Declare_War}, {Publish_Alliance_Information}, {Request_Military_Alliance}, {Reject_Military_Alliance}, {Accept_Military_Alliance}, {Betray_Military_Alliance}, {Publish_Non_Intervention_Treaty}, {Request_Non_Intervention_Treaty}, {Reject_Non_Intervention_Treaty}, {Accept_Non_Intervention_Treaty}, {Betray_Non_Intervention_Treaty}, {Present_Peace_Agreement}, {Reject_Peace_Agreement}, {Accept_Peace_Agreement}, {Publish_Peace_Agreement}, {Betray_Peace_Agreement}, {Send_Message}. \nNotice that any 'Publish Alliance/Non-intervention Treaty/Peace Agreement' action must be done after request and confirmation.
Action input should be presented according to the required input of the chosen action presented in {action_list}.""",
            ),
            NamedVariable(
                    refname="suggestions",
                    name="Pay Attention to the Following Suggestions",
                    content="""A secretary has checked your previously proposed actions:\n{failed_attempt}\n\nThe secretary disagrees with the action list for the following reasons:\n\n{secretary_suggestion}""",
            ),
            RESPONDING_ACTION,
            NEW_ACTION,
            FINAL_ACTION_FOR_MULTI_TURN,
        ).set_sep("\n\n"),
    ).set_indexing_method(sharp2_indexing),
)

if __name__ == '__main__':
        print(format_prompt(MULTI_TURN_ACTION_INSTRUCTION, inputs={'day':1, 'initial_situation': 'initial situation', 'situation': 'situation', 'request': ''}))
