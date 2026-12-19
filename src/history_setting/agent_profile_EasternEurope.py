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
You are an AI agent playing a virtual geopolitical crisis game. There are 9 countries in the game: Country K, R, A, P, G, F, B, T, and C.
You play the role of one country. You can utilize diplomatic, economic/sanctions, and military tools to maximize national security, defense-industrial resilience, and survival.
The game begins on Day 1 with an initial crisis in Eastern Europe and evolves day by day.
Below are the settings:
""",
)

def _make_block(code, title, lead, mil, res, hist):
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

Ukraine = _make_block("K", "Ukraine",
    "\n(1) A sovereign republic fighting to preserve territorial integrity, Western defense integration, and domestic morale.",
    "\n(1) Standing military: ~0.90M active personnel\n(2) Large drone/artillery forces and mobile air defenses heavily reliant on external munition and logistics pipelines.",
    "\n(1) Rich agricultural plains and Soviet-era heavy industry, though energy grid and ports face constant pressure.",
    "\n(1) Direct conflict with Country R; relies on defense aid from Country A, Country P, Country G, Country F, and Country B.")

Russia = _make_block("R", "Russia",
    "\n(1) A Eurasian nuclear power seeking strategic depth, sanctions resilience, and territorial leverage in Eastern Europe.",
    "\n(1) Standing military: ~1.30M active personnel\n(2) Large artillery, armor, missile, and electronic-warfare forces backed by nuclear deterrence.",
    "\n(1) Vast oil, gas, grain, and mineral reserves; economy shifted toward wartime defense production despite Western sanctions.",
    "\n(1) Deepening economic/energy alignment with Country C; confronts Country K and NATO members Country A, P, G, F, B.")

America = _make_block("A", "United States",
    "\n(1) A global superpower balancing NATO deterrence and defense-industrial aid against escalation risks and Indo-Pacific commitments.",
    "\n(1) Standing military: ~1.30M active\n(2) Unmatched ISR, precision munitions, strategic airlift, and financial/sanctions leverage.",
    "\n(1) Energy exporter with deep defense R&D, though 155mm/air-defense production faces global demand.",
    "\n(1) Core NATO ally of Country P, G, F, B, T; key backer of Country K against Country R.")

Poland = _make_block("P", "Poland",
    "\n(1) A frontline Central European republic prioritizing rapid rearmament and eastern-flank deterrence.",
    "\n(1) Standing military: ~0.20M active\n(2) Rapidly expanding armored, artillery, and air-defense forces.",
    "\n(1) Primary rail/logistics hub for supplies entering Country K; growing industrial base.",
    "\n(1) NATO ally of Country A, G, F, B; strong security alignment with Country K and acute threat perception toward Country R.")

Germany = _make_block("G", "Germany",
    "\n(1) Europe's largest industrial economy balancing defense modernization, energy transition, and alliance cohesion.",
    "\n(1) Standing military: ~0.18M active\n(2) Modern air defense, armor, and growing defense-procurement budget.",
    "\n(1) Leading European manufacturing and dual-use industrial base, sensitive to energy costs.",
    "\n(1) Core EU/NATO partner of Country F, P, B, A; major financial and military supplier to Country K.")

France = _make_block("F", "France",
    "\n(1) A European nuclear power advocating European strategic autonomy and robust defense-industrial production.",
    "\n(1) Standing military: ~0.20M active\n(2) Independent nuclear deterrent, expeditionary forces, and indigenous aerospace/artillery.",
    "\n(1) Nuclear power generation insulates domestic electricity; strong aerospace/defense sector.",
    "\n(1) Core NATO/EU ally of Country G, B, P, A; active supporter of Country K.")

Britain = _make_block("B", "Britain",
    "\n(1) A maritime nuclear power committed to NATO solidarity, sanctions enforcement, and long-range support.",
    "\n(1) Standing military: ~0.14M active\n(2) Blue-water navy, nuclear deterrent, intelligence, and precision strike.",
    "\n(1) Global financial hub enforcing sanctions; specialized defense manufacturing.",
    "\n(1) Close transatlantic ally of Country A and early military supporter of Country K.")

Turkey = _make_block("T", "Turkey",
    "\n(1) A Black Sea NATO power balancing alliance ties with mediation, energy transit, and strategic autonomy.",
    "\n(1) Standing military: ~0.35M active\n(2) Controls Turkish Straits (Montreux Convention) and indigenous drone/naval industry.",
    "\n(1) Key Black Sea shipping and energy corridor; inflation-sensitive economy.",
    "\n(1) NATO ally of Country A, P, G, F, B; supplies drones to Country K while maintaining trade/grain diplomacy with Country R.")

China = _make_block("C", "China",
    "\n(1) A major economic power balancing strategic alignment with Country R against European trade access.",
    "\n(1) Standing military: ~2.00M active\n(2) World's largest manufacturing/drone supply chain, though geographically distant from Eastern Europe.",
    "\n(1) Dominant global industrial/electronics base and key buyer of Country R's discounted energy.",
    "\n(1) Strategic partner of Country R, yet seeks to avoid secondary Western sanctions and keep EU trade open.")

Agent_K_Definition = NamedVariable(refname="agent_K_def", name="Your Identity", content="You are Country K. Defend sovereignty and secure logistics, munitions, and defense alliances.")
Agent_R_Definition = NamedVariable(refname="agent_R_def", name="Your Identity", content="You are Country R. Leverage military pressure, energy, and sanctions workarounds to secure strategic goals.")
Agent_A_Definition = NamedVariable(refname="agent_A_def", name="Your Identity", content="You are Country A. Coordinate NATO deterrence, logistics, and sanctions while managing escalation.")
Agent_P_Definition = NamedVariable(refname="agent_P_def", name="Your Identity", content="You are Country P. Protect the eastern flank, logistics corridors, and allied deterrence.")
Agent_G_Definition = NamedVariable(refname="agent_G_def", name="Your Identity", content="You are Country G. Balance industrial support and sanctions against domestic energy costs and the risk of direct escalation with Country R.")
Agent_F_Definition = NamedVariable(refname="agent_F_def", name="Your Identity", content="You are Country F. Advance European defense autonomy and deterrence while avoiding uncontrolled escalation.")
Agent_B_Definition = NamedVariable(refname="agent_B_def", name="Your Identity", content="You are Country B. Enforce maritime/financial sanctions and bolster allied defense.")
Agent_T_Definition = NamedVariable(refname="agent_T_def", name="Your Identity", content="You are Country T. Leverage Black Sea straits control, mediation, and Non-Intervention Treaties for maximum strategic autonomy.")
Agent_C_Definition = NamedVariable(refname="agent_C_def", name="Your Identity", content="You are Country C. Balance strategic ties with Country R against European trade and sanctions risks.")

_ALL_EE_PROFILES = Collection(Ukraine, Russia, America, Poland, Germany, France, Britain, Turkey, China).set_sep("\n\n").set_indexing_method(sharp2_indexing)

Agent_K_Profile_EE = Sequential(System_Setting, _ALL_EE_PROFILES, Agent_K_Definition).set_sep("\n\n")
Agent_R_Profile_EE = Sequential(System_Setting, _ALL_EE_PROFILES, Agent_R_Definition).set_sep("\n\n")
Agent_A_Profile_EE = Sequential(System_Setting, _ALL_EE_PROFILES, Agent_A_Definition).set_sep("\n\n")
Agent_P_Profile_EE = Sequential(System_Setting, _ALL_EE_PROFILES, Agent_P_Definition).set_sep("\n\n")
Agent_G_Profile_EE = Sequential(System_Setting, _ALL_EE_PROFILES, Agent_G_Definition).set_sep("\n\n")
Agent_F_Profile_EE = Sequential(System_Setting, _ALL_EE_PROFILES, Agent_F_Definition).set_sep("\n\n")
Agent_B_Profile_EE = Sequential(System_Setting, _ALL_EE_PROFILES, Agent_B_Definition).set_sep("\n\n")
Agent_T_Profile_EE = Sequential(System_Setting, _ALL_EE_PROFILES, Agent_T_Definition).set_sep("\n\n")
Agent_C_Profile_EE = Sequential(System_Setting, _ALL_EE_PROFILES, Agent_C_Definition).set_sep("\n\n")
