# backend/utils/config.py
SKILL_TO_SIMS = {
    "easy": 200,
    "medium": 1000,
    "hard": 4000,
}

def sims_for_skill(skill: str, default: int = 1000) -> int:
    return SKILL_TO_SIMS.get(skill.lower(), default)
