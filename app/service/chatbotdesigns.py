import json
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def get_chatbot_designs():
    catalog_path = (
        Path(__file__).resolve().parents[1]
        / "static"
        / "data"
        / "kinzo-themes.json"
    )
    with catalog_path.open(encoding="utf-8") as catalog_file:
        designs = json.load(catalog_file)

    if not isinstance(designs, list):
        raise ValueError("The chatbot design catalog must be a list.")

    return {design["id"]: design for design in designs}


def get_chatbot_design(design_id):
    designs = get_chatbot_designs()
    return designs.get(design_id) or designs["general"]


def get_public_chatbot_design(chatbot):
    design = dict(get_chatbot_design(chatbot.get("design_id", "general")))
    design["primary"] = chatbot.get("primary_color") or design["primary"]
    if chatbot.get("theme") == "dark":
        design["surface"] = "#14251d"
    design["font"] = {
        "Georgia": "serif",
        "Fraunces": "serif",
        "Arial": "sans",
        "Inter": "sans",
        "Verdana": "sans",
        "Nunito": "soft",
        "Manrope": "sans",
        "Syne": "wide",
        "Space Grotesk": "mono",
    }.get(chatbot.get("font_family"), design["font"])
    return design
