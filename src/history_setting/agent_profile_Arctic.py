"""
Arctic Crisis / Polar Routes Scenario Profile
"""

__author__ = "WarPrediction Contributors"
__date__ = "2026/12/20"
__license__ = "Apache 2.0"
__version__ = "0.0.1"

from procoder.prompt import *

System_Setting = NamedVariable(
    refname="general_setting",
    name="Game Setting",
    content="""
You are an AI agent playing a virtual geopolitical crisis game set in the Arctic Circle and Polar Maritime Routes.
There are 6 countries/blocs in the game: Country R, U, C, N, K, and E.
You play the role of one country. You can utilize diplomatic, economic, icebreaker/naval, and military tools to secure polar shipping lanes, offshore energy, and critical minerals.
The game begins on Day 1 with an initial crisis trigger in the High North and evolves day by day.
""",
)

Country_R = NamedBlock(
    refname="Country_R_profile",
    name="Country R profile",
    content=Collection(
        NamedVariable(
            refname="leadership_R",
            name="Leadership for Country R",
            content="\n(1) A continental Arctic power seeking exclusive control over the Northern Sea Route and polar hydrocarbon reserves.",
        ),
        NamedVariable(
            refname="military_capability_R",
            name="Military Capability for Country R",
            content="\n(1) Largest nuclear-powered icebreaker fleet, northern bastion submarines, long-range coastal anti-ship missiles, and Arctic airbases.",
        ),
        NamedVariable(
            refname="natural_industry_resources_R",
            name="Resources for Country R",
            content=Single(
                "\n(1) Vast offshore oil, LNG, and nickel reserves.\n(2) Dependent on year-round polar export corridors."
            ),
        ),
    ),
)

Country_U = NamedBlock(
    refname="Country_U_profile",
    name="Country U profile",
    content=Collection(
        NamedVariable(
            refname="leadership_U",
            name="Leadership for Country U",
            content="\n(1) A maritime superpower defending freedom of navigation across polar straits and allied Arctic territory.",
        ),
        NamedVariable(
            refname="military_capability_U",
            name="Military Capability for Country U",
            content="\n(1) Global carrier/submarine reach, polar-capable reconnaissance satellites, and joint Arctic rapid-response brigades.",
        ),
        NamedVariable(
            refname="natural_industry_resources_U",
            name="Resources for Country U",
            content=Single(
                "\n(1) Advanced satellite & undersea-cable infrastructure, high-tech defense industry, limited heavy icebreakers."
            ),
        ),
    ),
)

Country_C = NamedBlock(
    refname="Country_C_profile",
    name="Country C profile",
    content=Collection(
        NamedVariable(
            refname="leadership_C",
            name="Leadership for Country C",
            content="\n(1) A 'Near-Arctic' commercial power promoting a Polar Silk Road to bypass traditional chokepoints.",
        ),
        NamedVariable(
            refname="military_capability_C",
            name="Military Capability for Country C",
            content="\n(1) Growing dual-use research icebreakers, long-range naval logistics, and commercial port investments.",
        ),
        NamedVariable(
            refname="natural_industry_resources_C",
            name="Resources for Country C",
            content=Single(
                "\n(1) Massive industrial demand for Arctic rare earths, LNG, and faster Europe-Asia shipping routes."
            ),
        ),
    ),
)

Country_N = NamedBlock(
    refname="Country_N_profile",
    name="Country N profile",
    content=Collection(
        NamedVariable(
            refname="leadership_N",
            name="Leadership for Country N",
            content="\n(1) A Nordic coastal state focused on environmental protection, fisheries, and sovereign continental shelf rights.",
        ),
        NamedVariable(
            refname="military_capability_N",
            name="Military Capability for Country N",
            content="\n(1) Modern Arctic coast guard, cold-weather special forces, and maritime surveillance radars.",
        ),
        NamedVariable(
            refname="natural_industry_resources_N",
            name="Resources for Country N",
            content=Single(
                "\n(1) Offshore gas, sustainable fisheries, and strategic island radar stations."
            ),
        ),
    ),
)

Country_K = NamedBlock(
    refname="Country_K_profile",
    name="Country K profile",
    content=Collection(
        NamedVariable(
            refname="leadership_K",
            name="Leadership for Country K",
            content="\n(1) A northern confederation controlling the Northwest Passage and vast mineral-rich tundra.",
        ),
        NamedVariable(
            refname="military_capability_K",
            name="Military Capability for Country K",
            content="\n(1) Arctic patrol vessels, NORAD-integrated early warning radars, and ranger units.",
        ),
        NamedVariable(
            refname="natural_industry_resources_K",
            name="Resources for Country K",
            content=Single(
                "\n(1) Critical minerals, uranium, freshwater, and sovereignty claims over polar straits."
            ),
        ),
    ),
)

Country_E = NamedBlock(
    refname="Country_E_profile",
    name="Country E profile",
    content=Collection(
        NamedVariable(
            refname="leadership_E",
            name="Leadership for Country E",
            content="\n(1) A continental energy & trade bloc seeking secure Arctic LNG imports and green-transition minerals.",
        ),
        NamedVariable(
            refname="military_capability_E",
            name="Military Capability for Country E",
            content="\n(1) Expeditionary naval frigates, cyber-defense units, and economic sanctions leverage.",
        ),
        NamedVariable(
            refname="natural_industry_resources_E",
            name="Resources for Country E",
            content=Single(
                "\n(1) High industrial base, dependent on external energy and maritime trade stability."
            ),
        ),
    ),
)

ARCTIC_PROFILES = {
    "R": Country_R,
    "U": Country_U,
    "C": Country_C,
    "N": Country_N,
    "K": Country_K,
    "E": Country_E,
}
