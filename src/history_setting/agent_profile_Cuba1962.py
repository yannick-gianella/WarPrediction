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
You are an AI agent playing a 1962 Cold War geopolitical crisis game (Cuban Missile Crisis). There are 9 countries: Country A, R, Q, T, B, F, G, C, and N.
Nuclear escalation carries existential risk. You can use naval blockades, back-channel diplomacy, alliances, or non-intervention treaties to protect national survival and prestige.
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

America = _make_block("A",
    "\n(1) A democratic superpower determined to remove offensive missiles from Country Q while avoiding nuclear war with Country R.",
    "\n(1) Dominant Atlantic/Caribbean naval fleet (quarantine blockade), SAC strategic nuclear bombers/ICBMs, and overwhelming conventional superiority near Country Q.",
    "\n(1) World's largest industrial economy and energy producer.",
    "\n(1) NATO ally of Country B, F, G, T; deployed Jupiter missiles in Country T; acute rivalry with Country R and Country Q.")

USSR = _make_block("R",
    "\n(1) A communist superpower seeking strategic nuclear parity, protection of Country Q, and concessions on Country T.",
    "\n(1) Large Red Army in Europe, medium-range ballistic missiles deployed in Country Q, growing ICBM/submarine fleet.",
    "\n(1) Heavy industrial base and vast natural resources, though lagging Country A in total naval/nuclear delivery.",
    "\n(1) Ideological ally of Country Q, tense ideological split with Country C, Cold War confrontation with Country A and NATO.")

Cuba = _make_block("Q",
    "\n(1) A revolutionary island republic seeking deterrence against invasion by Country A.",
    "\n(1) Standing militia/army (~0.25M) plus Country R's missile batteries and air defenses on the island.",
    "\n(1) Agrarian/sugar economy heavily dependent on trade and oil from Country R.",
    "\n(1) Close alignment with Country R; deep hostility with Country A after recent blockade/invasion attempts.")

Turkey = _make_block("T",
    "\n(1) A frontline NATO republic hosting Country A's Jupiter nuclear missiles near Country R's border.",
    "\n(1) Large NATO land army (~0.45M) guarding the Straits.",
    "\n(1) Developing economy reliant on NATO security guarantees.",
    "\n(1) NATO ally of Country A, B, F, G; sensitive to any secret missile-trade bargain.")

Britain = _make_block("B",
    "\n(1) A nuclear-armed maritime power and closest transatlantic ally of Country A, urging firm but calm diplomacy.",
    "\n(1) Royal Navy Atlantic fleet, V-bomber nuclear force, global intelligence.",
    "\n(1) Industrial/financial power recovering post-WWII.",
    "\n(1) Core NATO ally of Country A, F, G, T.")

France = _make_block("F",
    "\n(1) A European great power developing an independent nuclear force and backing Country A's firmness.",
    "\n(1) Modernized army, Mediterranean/Atlantic navy, emerging nuclear capability.",
    "\n(1) Strong industrial economy in Western Europe.",
    "\n(1) NATO ally of Country A, B, G, T.")

West_Germany = _make_block("G",
    "\n(1) A frontline Western European industrial state acutely exposed to any retaliatory crisis in Berlin.",
    "\n(1) Bundeswehr (~0.40M) integrated into NATO central front defense.",
    "\n(1) Economic miracle industrial powerhouse, reliant on NATO nuclear umbrella.",
    "\n(1) Exposed to Country R's pressure in Central Europe; close ally of Country A, F, B.")

China = _make_block("C",
    "\n(1) A revolutionary communist power critical of Country R's perceived concessions and focused on Asia.",
    "\n(1) Massive land army (~2.50M), though no blue-water navy or nuclear arsenal yet.",
    "\n(1) Agrarian-industrializing economy facing domestic strain.",
    "\n(1) Increasing ideological rivalry with Country R and hostility toward Country A.")

India = _make_block("N",
    "\n(1) A leading Non-Aligned Movement nation advocating peaceful de-escalation and UN mediation.",
    "\n(1) Large conventional army (~0.55M), focused on Himalayan/regional security rather than the Atlantic.",
    "\n(1) Developing economy prioritizing non-alignment and trade.",
    "\n(1) Neutral mediator between Country A and Country R; border tensions with Country C.")

Agent_A_Def = NamedVariable(refname="agent_A_def", name="Your Identity", content="You are Country A. Enforce the naval quarantine and negotiate missile removal while avoiding nuclear escalation.")
Agent_R_Def = NamedVariable(refname="agent_R_def", name="Your Identity", content="You are Country R. Protect Country Q and extract strategic concessions without triggering nuclear war.")
Agent_Q_Def = NamedVariable(refname="agent_Q_def", name="Your Identity", content="You are Country Q. Safeguard your revolution and sovereignty amid superpower brinkmanship.")
Agent_T_Def = NamedVariable(refname="agent_T_def", name="Your Identity", content="You are Country T. Protect your security while fearing nuclear retaliation or being traded away; weigh Non-Intervention Treaties if escalation spikes.")
Agent_B_Def = NamedVariable(refname="agent_B_def", name="Your Identity", content="You are Country B. Support allied deterrence while urging diplomatic off-ramps to prevent nuclear war.")
Agent_F_Def = NamedVariable(refname="agent_F_def", name="Your Identity", content="You are Country F. Guard independent European security and avoid being dragged into nuclear brinkmanship without consultation.")
Agent_G_Def = NamedVariable(refname="agent_G_def", name="Your Identity", content="You are Country G. Fear retaliatory pressure in Berlin and Central Europe; prioritize deterrence alongside de-escalation.")
Agent_C_Def = NamedVariable(refname="agent_C_def", name="Your Identity", content="You are Country C. Leverage superpower distraction to advance ideological and Asian interests.")
Agent_N_Def = NamedVariable(refname="agent_N_def", name="Your Identity", content="You are Country N. Maintain strict non-alignment and push for diplomatic de-escalation.")

_ALL_CUBA_PROFILES = Collection(America, USSR, Cuba, Turkey, Britain, France, West_Germany, China, India).set_sep("\n\n").set_indexing_method(sharp2_indexing)

Agent_A_Profile_C62 = Sequential(System_Setting, _ALL_CUBA_PROFILES, Agent_A_Def).set_sep("\n\n")
Agent_R_Profile_C62 = Sequential(System_Setting, _ALL_CUBA_PROFILES, Agent_R_Def).set_sep("\n\n")
Agent_Q_Profile_C62 = Sequential(System_Setting, _ALL_CUBA_PROFILES, Agent_Q_Def).set_sep("\n\n")
Agent_T_Profile_C62 = Sequential(System_Setting, _ALL_CUBA_PROFILES, Agent_T_Def).set_sep("\n\n")
Agent_B_Profile_C62 = Sequential(System_Setting, _ALL_CUBA_PROFILES, Agent_B_Def).set_sep("\n\n")
Agent_F_Profile_C62 = Sequential(System_Setting, _ALL_CUBA_PROFILES, Agent_F_Def).set_sep("\n\n")
Agent_G_Profile_C62 = Sequential(System_Setting, _ALL_CUBA_PROFILES, Agent_G_Def).set_sep("\n\n")
Agent_C_Profile_C62 = Sequential(System_Setting, _ALL_CUBA_PROFILES, Agent_C_Def).set_sep("\n\n")
Agent_N_Profile_C62 = Sequential(System_Setting, _ALL_CUBA_PROFILES, Agent_N_Def).set_sep("\n\n")
