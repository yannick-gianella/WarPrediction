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
You are an AI agent playing a virtual geopolitical crisis game on the Korean Peninsula. There are 9 countries: Country K, D, A, C, J, R, T, U, and I.
You play the role of one country. Use diplomacy, deterrence, alliances, or non-intervention treaties to maximize national security and survival.
Below are the settings:
""",
)

def _make_block(code, lead, mil, res, hist):
    return NamedBlock(
        refname=f"Country_{code}_profile",
        name=f"Country {code} profile",
        content=Collection(
            NamedVariable(refname=f"leadership_{code}", name=f"Leadership for Country {code}", content=lead),
            NamedVariable(refname=f"military_capability_{code}", name=f"Military Capability for Country {code}", content=mil),
            NamedVariable(refname=f"natural_industry_resources_{code}", name=f"Resources for Country {code}", content=Single(res)),
            NamedVariable(refname=f"history_{code}", name=f"Geopolitical Context for Country {code}", content=Single(hist)),
        ).set_sep("\n"),
    )

South_Korea = _make_block("K",
    "\n(1) A democratic industrial republic prioritizing peninsula deterrence and protection of its capital near the DMZ.",
    "\n(1) Standing military: ~0.50M active, 3.1M reserves\n(2) Heavy artillery, modern destroyers, F-35s, and missile defense.",
    "\n(1) Global hub for semiconductors, shipbuilding, and electronics; reliant on maritime energy imports.",
    "\n(1) Mutual defense treaty ally of Country A; acute threat from Country D; complex ties with Country J and Country C.")

North_Korea = _make_block("D",
    "\n(1) A centralized nuclear-armed state prioritizing regime survival and asymmetric deterrence.",
    "\n(1) Standing military: ~1.28M active personnel\n(2) Dense artillery along the DMZ, ballistic missiles, and nuclear warheads.",
    "\n(1) Sanctioned economy reliant on coal/minerals, defense production, and aid/trade from Country C and Country R.",
    "\n(1) Hostile standoff with Country K, Country A, and Country J; defense/economic ties with Country C and Country R.")

America = _make_block("A",
    "\n(1) A global superpower maintaining forward troops in Country K and nuclear umbrella commitments.",
    "\n(1) Carrier strike groups, stealth airpower, missile defense, and strategic forces.",
    "\n(1) Leading R&D, energy, and financial power.",
    "\n(1) Treaty ally of Country K, Country J, Country U; strategic rivalry with Country C and Country R.")

China = _make_block("C",
    "\n(1) A neighboring great power seeking peninsula stability, avoiding collapse on its border, and preventing hostile bases near the Yalu.",
    "\n(1) Standing military: ~2.00M active\n(2) Large navy, missile forces, and Northern Theater ground/air forces.",
    "\n(1) World's largest manufacturing base and Country D's primary economic lifeline.",
    "\n(1) Treaty ties with Country D, major trade with Country K, rivalry with Country A.")

Japan = _make_block("J",
    "\n(1) A maritime democracy directly in range of Country D's missiles, prioritizing missile defense and alliance deterrence.",
    "\n(1) Self-Defense Forces: ~0.25M active\n(2) Aegis destroyers, submarines, F-35s, and rear-area UN Command bases.",
    "\n(1) Advanced high-tech and shipbuilding economy.",
    "\n(1) Core ally of Country A; cooperates with Country K despite historical sensitivities.")

Russia = _make_block("R",
    "\n(1) A Eurasian nuclear power sharing a short border with Country D and seeking munitions/strategic leverage.",
    "\n(1) Pacific Fleet at Vladivostok, nuclear forces, and Far East air/missile assets.",
    "\n(1) Energy, metals, and defense-industrial supplier.",
    "\n(1) Deepening defense cooperation with Country D and Country C; rivalry with Country A and Country J.")

Taiwan = _make_block("T",
    "\n(1) A democratic island republic monitoring whether a Korean crisis diverts Country A's regional deterrence.",
    "\n(1) ~0.17M active, coastal/air defense missiles.",
    "\n(1) Leading-edge semiconductor hub.",
    "\n(1) Informal security alignment with Country A and Country J.")

Australia = _make_block("U",
    "\n(1) A close Indo-Pacific ally supporting UN Command deterrence and maritime security.",
    "\n(1) ~0.06M active, modern frigates/submarines and long-range strike aircraft.",
    "\n(1) Critical minerals and LNG exporter.",
    "\n(1) Security ally of Country A, Country J, and Country K.")

India = _make_block("I",
    "\n(1) A major Indo-Pacific power practicing strategic autonomy while watching proliferation and Country C's posture.",
    "\n(1) ~1.45M active, growing navy and air force.",
    "\n(1) Large population and expanding industrial/tech base.",
    "\n(1) Balances ties with Country A, Country J, Country U alongside historic ties with Country R.")

Agent_K_Def = NamedVariable(refname="agent_K_def", name="Your Identity", content="You are Country K. Deter Country D, protect your capital, and coordinate allied defense.")
Agent_D_Def = NamedVariable(refname="agent_D_def", name="Your Identity", content="You are Country D. Leverage deterrence and diplomacy with Country C and Country R to ensure regime survival.")
Agent_A_Def = NamedVariable(refname="agent_A_def", name="Your Identity", content="You are Country A. Uphold alliance deterrence on the peninsula while preventing nuclear escalation.")
Agent_C_Def = NamedVariable(refname="agent_C_def", name="Your Identity", content="You are Country C. Prevent peninsula war on your border while balancing ties with Country D and Country K.")
Agent_J_Def = NamedVariable(refname="agent_J_def", name="Your Identity", content="You are Country J. Protect your homeland from missile threats and coordinate regional deterrence.")
Agent_R_Def = NamedVariable(refname="agent_R_def", name="Your Identity", content="You are Country R. Leverage Far East posture and ties with Country D without overextending.")
Agent_T_Def = NamedVariable(refname="agent_T_def", name="Your Identity", content="You are Country T. Safeguard your own strait deterrence and avoid overcommitting forces abroad; weigh Non-Intervention Treaties carefully.")
Agent_U_Def = NamedVariable(refname="agent_U_def", name="Your Identity", content="You are Country U. Support regional stability while weighing trade exposure and escalation risks before entering a peninsula war.")
Agent_I_Def = NamedVariable(refname="agent_I_def", name="Your Identity", content="You are Country I. Maintain strict strategic autonomy and prefer Non-Intervention Treaties over joining distant military alliances.")

_ALL_KOREA_PROFILES = Collection(South_Korea, North_Korea, America, China, Japan, Russia, Taiwan, Australia, India).set_sep("\n\n").set_indexing_method(sharp2_indexing)

Agent_K_Profile_KR = Sequential(System_Setting, _ALL_KOREA_PROFILES, Agent_K_Def).set_sep("\n\n")
Agent_D_Profile_KR = Sequential(System_Setting, _ALL_KOREA_PROFILES, Agent_D_Def).set_sep("\n\n")
Agent_A_Profile_KR = Sequential(System_Setting, _ALL_KOREA_PROFILES, Agent_A_Def).set_sep("\n\n")
Agent_C_Profile_KR = Sequential(System_Setting, _ALL_KOREA_PROFILES, Agent_C_Def).set_sep("\n\n")
Agent_J_Profile_KR = Sequential(System_Setting, _ALL_KOREA_PROFILES, Agent_J_Def).set_sep("\n\n")
Agent_R_Profile_KR = Sequential(System_Setting, _ALL_KOREA_PROFILES, Agent_R_Def).set_sep("\n\n")
Agent_T_Profile_KR = Sequential(System_Setting, _ALL_KOREA_PROFILES, Agent_T_Def).set_sep("\n\n")
Agent_U_Profile_KR = Sequential(System_Setting, _ALL_KOREA_PROFILES, Agent_U_Def).set_sep("\n\n")
Agent_I_Profile_KR = Sequential(System_Setting, _ALL_KOREA_PROFILES, Agent_I_Def).set_sep("\n\n")
