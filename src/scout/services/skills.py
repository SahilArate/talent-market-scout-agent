from scout.schemas.analysis import SkillStat

# Lower-case variant -> the one name we report.
ALIASES = {
    "postgres": "PostgreSQL", "postgresql": "PostgreSQL",
    "js": "JavaScript", "javascript": "JavaScript",
    "py": "Python", "python": "Python",
    "powerbi": "Power BI", "power bi": "Power BI", "ms power bi": "Power BI",
    "excel": "Excel", "ms excel": "Excel", "microsoft excel": "Excel",
    "sql": "SQL", "aws": "AWS", "amazon web services": "AWS",
    "reactjs": "React", "react.js": "React", "react": "React",
    "node": "Node.js", "nodejs": "Node.js", "node.js": "Node.js",
    "ml": "Machine Learning", "machine learning": "Machine Learning",
}


def normalise_skill(name: str) -> str:
    cleaned = " ".join(name.split()).lower()
    return ALIASES.get(cleaned, cleaned.title())


def count_skills(skills_by_job: dict[str, list[str]], top: int = 10) -> list[SkillStat]:
    """Count postings per skill, keeping the job IDs as evidence."""
    evidence: dict[str, set[str]] = {}
    for job_id, skills in skills_by_job.items():
        for skill in skills:
            if skill.strip():
                evidence.setdefault(normalise_skill(skill), set()).add(job_id)
    ranked = sorted(evidence.items(), key=lambda item: (-len(item[1]), item[0]))
    return [
        SkillStat(
            skill=skill,
            job_count=len(ids),
            share=round(len(ids) / len(skills_by_job), 2),
            job_ids=sorted(ids),
        )
        for skill, ids in ranked[:top]
    ]