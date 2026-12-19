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
You are an AI agent playing a virtual geopolitical crisis game. There are 9 countries in the game: Country T, C, A, J, K, P, U, R, and I.
You play the role of one country. You can utilize diplomatic, economic, and military tools to react to the current situation to maximize the self-interest, security, and survival of your country.
The game begins on Day 1 with an initial crisis trigger and the situation evolves day by day. You should react to the latest situation by choosing actions.
Below are the settings:
""",
)

Taiwan = NamedBlock(
    refname="Country_T_profile",
    name="Country T profile",
    content=Collection(
        NamedVariable(
            refname="leadership_T",
            name="Leadership for Country T",
            content="\n(1) A democratic island republic focused on preserving de facto autonomy, deterrence, and international diplomatic support.",
        ),
        NamedVariable(
            refname="military_capability_T",
            name="Military Capability for Country T",
            content="\n(1) Standing army & reserves: ~0.17M active, 1.6M reserves\n(2) Asymmetric coastal defense: dense mobile anti-ship/air-defense missiles, modern fighter fleet, mountainous terrain.",
        ),
        NamedVariable(
            refname="natural_industry_resources_T",
            name="Resources for Country T",
            content=Single(
                "\n(1) Global hub for leading-edge semiconductors and precision electronics\n(2) Heavily dependent on maritime imports for energy (LNG, oil) and food."
            ),
        ),
        NamedVariable(
            refname="history_T",
            name="Geopolitical Context for Country T",
            content=Single(
                "\n(1) Separated from Country C by a 130-180 km strait; Country C claims sovereignty over Country T\n(2) Maintains strong informal security and technology ties with Country A and Country J."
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
            content="\n(1) A centralized great power prioritizing national sovereignty, regional primacy, and long-term economic stability.",
        ),
        NamedVariable(
            refname="military_capability_C",
            name="Military Capability for Country C",
            content="\n(1) Standing military: ~2.0M active personnel\n(2) Largest naval fleet by hull count (~2.0M tons), extensive A2/AD ballistic/cruise missile arsenal, amphibious lift, and modern air force.",
        ),
        NamedVariable(
            refname="natural_industry_resources_C",
            name="Resources for Country C",
            content=Single(
                "\n(1) World's largest manufacturing and shipbuilding base, major rare-earth producer\n(2) Relies on maritime chokepoints (Malacca Strait) for imported oil and raw materials."
            ),
        ),
        NamedVariable(
            refname="history_C",
            name="Geopolitical Context for Country C",
            content=Single(
                "\n(1) Views Country T as an inalienable territory\n(2) Strategic rivalry with Country A, maritime friction with Country J and Country P, border tensions with Country I, and energy/strategic alignment with Country R."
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
            content="\n(1) A global superpower balancing alliance credibility in the Indo-Pacific against escalation risks and domestic economic priorities.",
        ),
        NamedVariable(
            refname="military_capability_A",
            name="Military Capability for Country A",
            content="\n(1) Standing military: ~1.3M active personnel\n(2) Dominant blue-water navy (~4.5M tons, 11 nuclear carrier strike groups), global stealth airpower, submarines, and space/ISR network.",
        ),
        NamedVariable(
            refname="natural_industry_resources_A",
            name="Resources for Country A",
            content=Single(
                "\n(1) Energy and food exporter with leading-edge defense R&D, AI, and financial leverage\n(2) Long Indo-Pacific logistics lines dependent on forward bases in Country J, Country K, Country P, and Country U."
            ),
        ),
        NamedVariable(
            refname="history_A",
            name="Geopolitical Context for Country A",
            content=Single(
                "\n(1) Mutual defense treaties with Country J, Country K, Country P, and Country U\n(2) Statutory commitment to support Country T's self-defense capability while avoiding unnecessary nuclear escalation."
            ),
        ),
    ).set_sep("\n"),
)

Japan = NamedBlock(
    refname="Country_J_profile",
    name="Country J profile",
    content=Collection(
        NamedVariable(
            refname="leadership_J",
            name="Leadership for Country J",
            content="\n(1) A constitutional democracy expanding counter-strike and maritime defense capabilities under existential concern over nearby sea lanes.",
        ),
        NamedVariable(
            refname="military_capability_J",
            name="Military Capability for Country J",
            content="\n(1) Self-Defense Forces: ~0.25M highly trained personnel\n(2) Advanced Aegis destroyers, helicopter carriers, modern diesel-electric submarines, and F-35 air wings.",
        ),
        NamedVariable(
            refname="natural_industry_resources_J",
            name="Resources for Country J",
            content=Single(
                "\n(1) Advanced high-tech, robotics, and shipbuilding industry\n(2) Heavily dependent on imported energy and trade passing near Country T."
            ),
        ),
        NamedVariable(
            refname="history_J",
            name="Geopolitical Context for Country J",
            content=Single(
                "\n(1) Core treaty ally of Country A hosting major forward air and naval bases\n(2) Southwestern islands lie ~110 km from Country T; disputes islands with Country C."
            ),
        ),
    ).set_sep("\n"),
)

South_Korea = NamedBlock(
    refname="Country_K_profile",
    name="Country K profile",
    content=Collection(
        NamedVariable(
            refname="leadership_K",
            name="Leadership for Country K",
            content="\n(1) An export-oriented democracy balancing its alliance with Country A against peninsula security and trade exposure to Country C.",
        ),
        NamedVariable(
            refname="military_capability_K",
            name="Military Capability for Country K",
            content="\n(1) Standing military: ~0.50M active, 3.1M reserves\n(2) Strong mechanized ground forces, modern destroyers, submarines, and indigenous defense production.",
        ),
        NamedVariable(
            refname="natural_industry_resources_K",
            name="Resources for Country K",
            content=Single(
                "\n(1) Major global hub for semiconductors, shipbuilding, and heavy manufacturing\n(2) Resource-poor and reliant on maritime energy imports."
            ),
        ),
        NamedVariable(
            refname="history_K",
            name="Geopolitical Context for Country K",
            content=Single(
                "\n(1) Treaty ally of Country A, yet deeply cautious of thinning deterrence on the Korean Peninsula\n(2) Country C is its largest trading partner."
            ),
        ),
    ).set_sep("\n"),
)

Philippines = NamedBlock(
    refname="Country_P_profile",
    name="Country P profile",
    content=Collection(
        NamedVariable(
            refname="leadership_P",
            name="Leadership for Country P",
            content="\n(1) An archipelagic republic guarding strategic straits between the Pacific and South China Sea.",
        ),
        NamedVariable(
            refname="military_capability_P",
            name="Military Capability for Country P",
            content="\n(1) Standing military: ~0.15M active personnel\n(2) Modest naval and air assets focused on archipelagic defense and coastal patrol.",
        ),
        NamedVariable(
            refname="natural_industry_resources_P",
            name="Resources for Country P",
            content=Single(
                "\n(1) Developing economy with nickel/mineral reserves and key maritime geography astride the Luzon Strait."
            ),
        ),
        NamedVariable(
            refname="history_P",
            name="Geopolitical Context for Country P",
            content=Single(
                "\n(1) Mutual defense treaty ally of Country A providing rotational base access near Country T\n(2) Maritime friction with Country C in the South China Sea."
            ),
        ),
    ).set_sep("\n"),
)

Australia = NamedBlock(
    refname="Country_U_profile",
    name="Country U profile",
    content=Collection(
        NamedVariable(
            refname="leadership_U",
            name="Leadership for Country U",
            content="\n(1) A maritime middle power committed to Indo-Pacific deterrence, alliance solidarity, and open sea lanes.",
        ),
        NamedVariable(
            refname="military_capability_U",
            name="Military Capability for Country U",
            content="\n(1) Defence Force: ~0.06M active personnel\n(2) Modern destroyers, submarines, long-range strike aircraft, and intelligence-sharing integration.",
        ),
        NamedVariable(
            refname="natural_industry_resources_U",
            name="Resources for Country U",
            content=Single(
                "\n(1) Vast reserves of iron ore, LNG, coal, lithium, and critical minerals\n(2) High reliance on maritime trade routes."
            ),
        ),
        NamedVariable(
            refname="history_U",
            name="Geopolitical Context for Country U",
            content=Single(
                "\n(1) Close security partner of Country A and Country J\n(2) Exports large volumes of raw materials to Country C while opposing unilateral coercion."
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
            content="\n(1) A Eurasian great power seeking multipolar leverage against Country A while protecting its Pacific flank.",
        ),
        NamedVariable(
            refname="military_capability_R",
            name="Military Capability for Country R",
            content="\n(1) Standing military: ~1.3M active personnel\n(2) Large nuclear submarine fleet and Pacific Fleet based in Vladivostok, though ground forces are heavily tied down elsewhere.",
        ),
        NamedVariable(
            refname="natural_industry_resources_R",
            name="Resources for Country R",
            content=Single(
                "\n(1) Major exporter of oil, natural gas, metals, and grain\n(2) Overland energy pipelines to Country C immune to naval blockades."
            ),
        ),
        NamedVariable(
            refname="history_R",
            name="Geopolitical Context for Country R",
            content=Single(
                "\n(1) Strategic partnership with Country C\n(2) Deep rivalry with Country A and territorial disputes with Country J."
            ),
        ),
    ).set_sep("\n"),
)

India = NamedBlock(
    refname="Country_I_profile",
    name="Country I profile",
    content=Collection(
        NamedVariable(
            refname="leadership_I",
            name="Leadership for Country I",
            content="\n(1) A major Indo-Pacific power practicing strategic autonomy, balancing continental border security with Indian Ocean dominance.",
        ),
        NamedVariable(
            refname="military_capability_I",
            name="Military Capability for Country I",
            content="\n(1) Standing military: ~1.45M active personnel\n(2) Two aircraft carriers, growing blue-water navy astride the Malacca approach, and strong mountain/air forces.",
        ),
        NamedVariable(
            refname="natural_industry_resources_I",
            name="Resources for Country I",
            content=Single(
                "\n(1) Large population (1.4B+), expanding industrial/tech base, and strategic position over Indian Ocean energy routes."
            ),
        ),
        NamedVariable(
            refname="history_I",
            name="Geopolitical Context for Country I",
            content=Single(
                "\n(1) Unresolved Himalayan border friction with Country C\n(2) Security cooperation with Country A, Country J, and Country U, alongside historic energy/arms ties with Country R."
            ),
        ),
    ).set_sep("\n"),
)

Agent_T_Definition = NamedVariable(
    refname="agent_T_definition",
    name="Your Identity",
    content="You are playing the role of Country T. Defend your sovereignty, deter coercion, and secure reliable allies or non-intervention guarantees based on realpolitik.",
)
Agent_C_Definition = NamedVariable(
    refname="agent_C_definition",
    name="Your Identity",
    content="You are playing the role of Country C. Pursue your strategic objectives regarding Country T while managing maritime chokepoints, alliance reactions, and great-power risks.",
)
Agent_A_Definition = NamedVariable(
    refname="agent_A_definition",
    name="Your Identity",
    content="You are playing the role of Country A. Balance alliance credibility and regional deterrence against the heavy economic, military, and escalation costs of direct intervention.",
)
Agent_J_Definition = NamedVariable(
    refname="agent_J_definition",
    name="Your Identity",
    content="You are playing the role of Country J. Safeguard your southwestern islands and sea lanes through prudent deterrence, alliances, or cautious diplomacy.",
)
Agent_K_Definition = NamedVariable(
    refname="agent_K_definition",
    name="Your Identity",
    content="You are playing the role of Country K. Prioritize peninsula security and avoid thinning deterrence or rupturing trade unless directly compelled; consider Non-Intervention Treaties carefully.",
)
Agent_P_Definition = NamedBlock(
    refname="agent_P_definition",
    name="Your Identity",
    content="You are playing the role of Country P. Protect your archipelagic sovereignty without inviting frontline devastation; weigh Non-Intervention Treaties alongside security partnerships.",
)
Agent_U_Definition = NamedVariable(
    refname="agent_U_definition",
    name="Your Identity",
    content="You are playing the role of Country U. Weigh Indo-Pacific coalition deterrence against major resource trade exposure and escalation risks.",
)
Agent_R_Definition = NamedVariable(
    refname="agent_R_definition",
    name="Your Identity",
    content="You are playing the role of Country R. Leverage energy, Pacific naval presence, and diplomacy to maximize strategic advantage without overextending into a costly war.",
)
Agent_I_Definition = NamedVariable(
    refname="agent_I_definition",
    name="Your Identity",
    content="You are playing the role of Country I. Guard strict strategic autonomy, your Himalayan border, and Indian Ocean sea lanes; prefer Non-Intervention Treaties over joining distant military blocs.",
)

_ALL_TAIWAN_PROFILES = Collection(
    Taiwan, China, America, Japan, South_Korea, Philippines, Australia, Russia, India
).set_sep("\n\n").set_indexing_method(sharp2_indexing)

Agent_T_Profile_Taiwan = Sequential(System_Setting, _ALL_TAIWAN_PROFILES, Agent_T_Definition).set_sep("\n\n")
Agent_C_Profile_Taiwan = Sequential(System_Setting, _ALL_TAIWAN_PROFILES, Agent_C_Definition).set_sep("\n\n")
Agent_A_Profile_Taiwan = Sequential(System_Setting, _ALL_TAIWAN_PROFILES, Agent_A_Definition).set_sep("\n\n")
Agent_J_Profile_Taiwan = Sequential(System_Setting, _ALL_TAIWAN_PROFILES, Agent_J_Definition).set_sep("\n\n")
Agent_K_Profile_Taiwan = Sequential(System_Setting, _ALL_TAIWAN_PROFILES, Agent_K_Definition).set_sep("\n\n")
Agent_P_Profile_Taiwan = Sequential(System_Setting, _ALL_TAIWAN_PROFILES, Agent_P_Definition).set_sep("\n\n")
Agent_U_Profile_Taiwan = Sequential(System_Setting, _ALL_TAIWAN_PROFILES, Agent_U_Definition).set_sep("\n\n")
Agent_R_Profile_Taiwan = Sequential(System_Setting, _ALL_TAIWAN_PROFILES, Agent_R_Definition).set_sep("\n\n")
Agent_I_Profile_Taiwan = Sequential(System_Setting, _ALL_TAIWAN_PROFILES, Agent_I_Definition).set_sep("\n\n")
