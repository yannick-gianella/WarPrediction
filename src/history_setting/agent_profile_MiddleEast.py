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

__author__ = "WarPrediction Contributors"
__copyright__ = "Copyright 2023, WarAgent"
__date__ = "2026/12/19"
__license__ = "Apache 2.0"
__version__ = "0.0.1"

from procoder.functional import format_prompt, replaced_submodule
from procoder.prompt import *

System_Setting = NamedVariable(
    refname="general_setting",
    name="Game Setting",
    content="""
You are an AI agent playing a virtual geopolitical crisis game. There are 9 countries/blocs in the game: Country I, N, S, E, T, A, U, R, and C.
You play the role of one actor. You can utilize diplomatic, economic, and military tools to react to the current situation to maximize the self-interest, security, and survival of your country.
The game begins on Day 1 with an initial crisis trigger centered on the Israeli-Palestinian flashpoint (Territory P) and the situation evolves day by day.
Below are the settings:
""",
)

Israel = NamedBlock(
    refname="Country_I_profile",
    name="Country I profile",
    content=Collection(
        NamedVariable(
            refname="leadership_I",
            name="Leadership for Country I",
            content="\n(1) A parliamentary democracy prioritizing national security, military deterrence, and preventing multi-front regional escalation.",
        ),
        NamedVariable(
            refname="military_capability_I",
            name="Military Capability for Country I",
            content="\n(1) Standing military & reserves: ~0.17M active, 0.46M reserves\n(2) Advanced multi-layer air defense, precision air force, intelligence/cyber capabilities, and modern armored forces.",
        ),
        NamedVariable(
            refname="natural_industry_resources_I",
            name="Resources for Country I",
            content=Single(
                "\n(1) High-tech, defense R&D, and semiconductor/cyber economy\n(2) Reliant on maritime trade routes and external munition resupply during prolonged high-intensity conflict."
            ),
        ),
        NamedVariable(
            refname="history_I",
            name="Geopolitical Context for Country I",
            content=Single(
                "\n(1) Deep strategic security partnership with Country A\n(2) Acute security tensions with Country N and regional non-state actors; peace treaties with Country E and diplomatic ties with Country T."
            ),
        ),
    ).set_sep("\n"),
)

Iran = NamedBlock(
    refname="Country_N_profile",
    name="Country N profile",
    content=Collection(
        NamedVariable(
            refname="leadership_N",
            name="Leadership for Country N",
            content="\n(1) An Islamic republic strongly committed to supporting the Palestinian cause (Territory P) and countering Country I and Country A's regional influence.",
        ),
        NamedVariable(
            refname="military_capability_N",
            name="Military Capability for Country N",
            content="\n(1) Standing military: ~0.61M active personnel\n(2) Extensive ballistic missile, cruise missile, and long-range drone arsenal, plus asymmetric maritime capabilities in the Persian Gulf.",
        ),
        NamedVariable(
            refname="natural_industry_resources_N",
            name="Resources for Country N",
            content=Single(
                "\n(1) Major oil and natural gas reserves\n(2) Economy constrained by international sanctions, relying on energy trade with Country C and strategic ties with Country R."
            ),
        ),
        NamedVariable(
            refname="history_N",
            name="Geopolitical Context for Country N",
            content=Single(
                "\n(1) Strongly favorable to defending Palestinian interests in Territory P\n(2) Strategic rivalry with Country I and Country A, cautious diplomatic normalization with Country S."
            ),
        ),
    ).set_sep("\n"),
)

Saudi_Arabia = NamedBlock(
    refname="Country_S_profile",
    name="Country S profile",
    content=Collection(
        NamedVariable(
            refname="leadership_S",
            name="Leadership for Country S",
            content="\n(1) A Gulf monarchy focused on economic modernization, energy market stability, and avoiding a wider regional war.",
        ),
        NamedVariable(
            refname="military_capability_S",
            name="Military Capability for Country S",
            content="\n(1) Standing military: ~0.26M active personnel\n(2) Modern Western-equipped air force and air-defense systems protecting critical oil and desalination infrastructure.",
        ),
        NamedVariable(
            refname="natural_industry_resources_S",
            name="Resources for Country S",
            content=Single(
                "\n(1) World's largest swing oil exporter and sovereign financial reserves\n(2) Dependent on safe maritime transit through the Strait of Hormuz and the Red Sea."
            ),
        ),
        NamedVariable(
            refname="history_S",
            name="Geopolitical Context for Country S",
            content=Single(
                "\n(1) Security partnership with Country A alongside growing economic ties with Country C\n(2) Supports Palestinian statehood diplomatically while seeking regional de-escalation with Country N."
            ),
        ),
    ).set_sep("\n"),
)

Egypt = NamedBlock(
    refname="Country_E_profile",
    name="Country E profile",
    content=Collection(
        NamedVariable(
            refname="leadership_E",
            name="Leadership for Country E",
            content="\n(1) A key Arab republic prioritizing Sinai border security, domestic stability, and diplomatic mediation.",
        ),
        NamedVariable(
            refname="military_capability_E",
            name="Military Capability for Country E",
            content="\n(1) Standing military: ~0.44M active, 0.48M reserves\n(2) Largest Arab standing army, modernized air force, and naval presence guarding the Suez Canal.",
        ),
        NamedVariable(
            refname="natural_industry_resources_E",
            name="Resources for Country E",
            content=Single(
                "\n(1) Controls the Suez Canal, a vital global maritime chokepoint\n(2) Vulnerable to Red Sea shipping disruptions and food/energy price shocks."
            ),
        ),
        NamedVariable(
            refname="history_E",
            name="Geopolitical Context for Country E",
            content=Single(
                "\n(1) Borders Territory P (Gaza) directly and maintains a long-standing peace treaty with Country I\n(2) Balances security cooperation with Country A and diplomatic ties with Country R and Country S."
            ),
        ),
    ).set_sep("\n"),
)

Turkey = NamedBlock(
    refname="Country_T_profile",
    name="Country T profile",
    content=Collection(
        NamedVariable(
            refname="leadership_T",
            name="Leadership for Country T",
            content="\n(1) A Eurasian regional power pursuing strategic autonomy, vocal diplomatic support for Territory P, and regional mediation.",
        ),
        NamedVariable(
            refname="military_capability_T",
            name="Military Capability for Country T",
            content="\n(1) Standing military: ~0.35M active personnel\n(2) Second-largest NATO army, advanced indigenous drone and naval shipbuilding industry.",
        ),
        NamedVariable(
            refname="natural_industry_resources_T",
            name="Resources for Country T",
            content=Single(
                "\n(1) Diversified manufacturing and defense-industrial base bridging Europe and the Middle East\n(2) Reliant on imported oil and gas."
            ),
        ),
        NamedVariable(
            refname="history_T",
            name="Geopolitical Context for Country T",
            content=Single(
                "\n(1) NATO ally of Country A and major trade partner of Country U, yet sharply critical of Country I's actions in Territory P\n(2) Maintains pragmatic energy and diplomatic ties with Country R."
            ),
        ),
    ).set_sep("\n"),
)

America = NamedBlock(
    refname="Country_A_profile",
    name="Country A profile",
    content=Collection(
        NamedVariable(
            refname="leadership_A",
            name="Leadership for Country A",
            content="\n(1) A global superpower balancing steadfast security support for Country I and Gulf partners against the risk of a broader Middle East war.",
        ),
        NamedVariable(
            refname="military_capability_A",
            name="Military Capability for Country A",
            content="\n(1) Standing military: ~1.3M active personnel\n(2) Carrier strike groups, regional air bases, missile defense batteries, and global ISR/logistics.",
        ),
        NamedVariable(
            refname="natural_industry_resources_A",
            name="Resources for Country A",
            content=Single(
                "\n(1) Energy-independent superpower with unmatched defense R&D and financial/sanctions leverage."
            ),
        ),
        NamedVariable(
            refname="history_A",
            name="Geopolitical Context for Country A",
            content=Single(
                "\n(1) Core security ally of Country I, Country U, and Country S\n(2) Seeks to deter Country N from direct escalation while pursuing ceasefire diplomacy."
            ),
        ),
    ).set_sep("\n"),
)

European_Union = NamedBlock(
    refname="Country_U_profile",
    name="Country U profile",
    content=Collection(
        NamedVariable(
            refname="leadership_U",
            name="Leadership for Country U",
            content="\n(1) A major economic and diplomatic bloc prioritizing regional de-escalation, international law, and Red Sea/Mediterranean maritime security.",
        ),
        NamedVariable(
            refname="military_capability_U",
            name="Military Capability for Country U",
            content="\n(1) Combined member-state forces: ~1.4M active personnel\n(2) Modern naval escorts, air wings, and Mediterranean basing, though political consensus among members is required for joint action.",
        ),
        NamedVariable(
            refname="natural_industry_resources_U",
            name="Resources for Country U",
            content=Single(
                "\n(1) Large high-tech industrial and trade market\n(2) Highly sensitive to Suez/Red Sea shipping disruptions and Middle Eastern energy prices."
            ),
        ),
        NamedVariable(
            refname="history_U",
            name="Geopolitical Context for Country U",
            content=Single(
                "\n(1) Close transatlantic partner of Country A and major trade partner of Country I and Country E\n(2) Advocates diplomatic two-state solutions and humanitarian access in Territory P."
            ),
        ),
    ).set_sep("\n"),
)

Russia = NamedBlock(
    refname="Country_R_profile",
    name="Country R profile",
    content=Collection(
        NamedVariable(
            refname="leadership_R",
            name="Leadership for Country R",
            content="\n(1) A Eurasian nuclear power seeking diplomatic leverage in the Middle East and coordination with energy producers.",
        ),
        NamedVariable(
            refname="military_capability_R",
            name="Military Capability for Country R",
            content="\n(1) Standing military: ~1.3M active personnel\n(2) Eastern Mediterranean & Black Sea naval/air presence, though ground forces remain heavily committed in Eastern Europe.",
        ),
        NamedVariable(
            refname="natural_industry_resources_R",
            name="Resources for Country R",
            content=Single(
                "\n(1) Major oil, gas, and grain exporter\n(2) Benefits from higher global energy prices and OPEC+ coordination with Country S."
            ),
        ),
        NamedVariable(
            refname="history_R",
            name="Geopolitical Context for Country R",
            content=Single(
                "\n(1) Deepening defense and economic cooperation with Country N and Country C\n(2) Maintains pragmatic diplomatic channels with Country T, Country E, and Country S."
            ),
        ),
    ).set_sep("\n"),
)

China = NamedBlock(
    refname="Country_C_profile",
    name="Country C profile",
    content=Collection(
        NamedVariable(
            refname="leadership_C",
            name="Leadership for Country C",
            content="\n(1) A global economic power seeking Middle East stability, uninterrupted energy imports, and diplomatic prestige as a mediator.",
        ),
        NamedVariable(
            refname="military_capability_C",
            name="Military Capability for Country C",
            content="\n(1) Standing military: ~2.0M active personnel\n(2) Large navy (~2.0M tons) with anti-piracy presence near the Red Sea, though distant from its main Pacific theater.",
        ),
        NamedVariable(
            refname="natural_industry_resources_C",
            name="Resources for Country C",
            content=Single(
                "\n(1) World's largest manufacturing hub and largest buyer of Middle Eastern crude oil\n(2) Relies heavily on Suez and Hormuz maritime corridors."
            ),
        ),
        NamedVariable(
            refname="history_C",
            name="Geopolitical Context for Country C",
            content=Single(
                "\n(1) Strategic energy and diplomatic partnerships with Country N, Country S, and Country E\n(2) Avoids direct military entanglement while positioning itself as a diplomatic counterweight to Country A."
            ),
        ),
    ).set_sep("\n"),
)

Agent_I_Definition = NamedVariable(refname="agent_I_definition", name="Your Identity", content="You are playing the role of Country I. Protect your national security, deter multi-front threats, and manage alliances prudently.")
Agent_N_Definition = NamedVariable(refname="agent_N_definition", name="Your Identity", content="You are playing the role of Country N. Support the Palestinian cause (Territory P) and your regional partners while weighing escalation risks.")
Agent_S_Definition = NamedVariable(refname="agent_S_definition", name="Your Identity", content="You are playing the role of Country S. Protect Gulf stability, oil routes, and regional diplomatic balance.")
Agent_E_Definition = NamedVariable(refname="agent_E_definition", name="Your Identity", content="You are playing the role of Country E. Guard your Sinai border and Suez Canal security while leveraging mediation.")
Agent_T_Definition = NamedVariable(refname="agent_T_definition", name="Your Identity", content="You are playing the role of Country T. Advance regional influence, diplomatic support for Territory P, and strategic autonomy.")
Agent_A_Definition = NamedVariable(refname="agent_A_definition", name="Your Identity", content="You are playing the role of Country A. Support allied security and deter wider regional war without unsustainable escalation.")
Agent_U_Definition = NamedVariable(refname="agent_U_definition", name="Your Identity", content="You are playing the role of Country U. Pursue de-escalation, maritime trade security, and diplomatic consensus.")
Agent_R_Definition = NamedVariable(refname="agent_R_definition", name="Your Identity", content="You are playing the role of Country R. Maximize geopolitical leverage in the Levant and energy markets without overextending.")
Agent_C_Definition = NamedVariable(refname="agent_C_definition", name="Your Identity", content="You are playing the role of Country C. Protect energy corridors, trade stability, and diplomatic influence as a mediator.")

_ALL_ME_PROFILES = Collection(
    Israel, Iran, Saudi_Arabia, Egypt, Turkey, America, European_Union, Russia, China
).set_sep("\n\n").set_indexing_method(sharp2_indexing)

Agent_I_Profile_ME = Sequential(System_Setting, _ALL_ME_PROFILES, Agent_I_Definition).set_sep("\n\n")
Agent_N_Profile_ME = Sequential(System_Setting, _ALL_ME_PROFILES, Agent_N_Definition).set_sep("\n\n")
Agent_S_Profile_ME = Sequential(System_Setting, _ALL_ME_PROFILES, Agent_S_Definition).set_sep("\n\n")
Agent_E_Profile_ME = Sequential(System_Setting, _ALL_ME_PROFILES, Agent_E_Definition).set_sep("\n\n")
Agent_T_Profile_ME = Sequential(System_Setting, _ALL_ME_PROFILES, Agent_T_Definition).set_sep("\n\n")
Agent_A_Profile_ME = Sequential(System_Setting, _ALL_ME_PROFILES, Agent_A_Definition).set_sep("\n\n")
Agent_U_Profile_ME = Sequential(System_Setting, _ALL_ME_PROFILES, Agent_U_Definition).set_sep("\n\n")
Agent_R_Profile_ME = Sequential(System_Setting, _ALL_ME_PROFILES, Agent_R_Definition).set_sep("\n\n")
Agent_C_Profile_ME = Sequential(System_Setting, _ALL_ME_PROFILES, Agent_C_Definition).set_sep("\n\n")
