#!/usr/bin/env python3
"""
Psychometric Test Scorers

Scoring logic for Big Five, MBTI, Enneagram, and Clifton Strengths tests.
"""

from typing import Any


class BigFiveScorer:
    """
    Big Five (OCEAN) personality test scorer.

    Scoring key from big-five-ocean-answers.md:
    - O (Openness): Q4, Q7, Q10, Q15, Q20
    - C (Conscientiousness): Q2, Q6, Q13, Q17, Q21
    - E (Extraversion): Q1, Q8, Q12, Q18, Q25
    - A (Agreeableness): Q5, Q11, Q16, Q19, Q23
    - N (Neuroticism): Q3, Q9, Q14, Q22, Q24
    """

    SCORING_KEY = {
        # Openness
        "O": {
            4: {"A": 3, "B": 2, "C": 1},
            7: {"A": 3, "B": 2, "C": 1},
            10: {"A": 3, "B": 2, "C": 1},
            15: {"A": 3, "B": 2, "C": 1},
            20: {"A": 3, "B": 2, "C": 1},
        },
        # Conscientiousness
        "C": {
            2: {"A": 3, "B": 2, "C": 1},
            6: {"A": 1, "B": 2, "C": 3},  # Reversed
            13: {"A": 3, "B": 2, "C": 1},
            17: {"A": 3, "B": 2, "C": 1},
            21: {"A": 1, "B": 2, "C": 3},  # Reversed
        },
        # Extraversion
        "E": {
            1: {"A": 1, "B": 2, "C": 3},
            8: {"A": 1, "B": 2, "C": 3},
            12: {"A": 3, "B": 2, "C": 1},
            18: {"A": 1, "B": 2, "C": 3},
            25: {"A": 3, "B": 2, "C": 1},
        },
        # Agreeableness
        "A": {
            5: {"A": 3, "B": 2, "C": 1},
            11: {"A": 3, "B": 2, "C": 1},
            16: {"A": 1, "B": 2, "C": 3},  # Reversed
            19: {"A": 3, "B": 2, "C": 1},
            23: {"A": 3, "B": 2, "C": 1},
        },
        # Neuroticism
        "N": {
            3: {"A": 3, "B": 2, "C": 1},
            9: {"A": 3, "B": 2, "C": 1},
            14: {"A": 1, "B": 2, "C": 3},  # Reversed
            22: {"A": 3, "B": 2, "C": 1},
            24: {"A": 1, "B": 2, "C": 3},  # Map to openness, use default 2
        },
    }

    TRAIT_NAMES = {
        "O": "openness",
        "C": "conscientiousness",
        "E": "extraversion",
        "A": "agreeableness",
        "N": "neuroticism",
    }

    INTERPRETATIONS = {
        "openness": {
            "high": "Explorer - loves new ideas, art, and abstract thinking",
            "low": "Preserver - practical, grounded, prefers proven methods",
        },
        "conscientiousness": {
            "high": "Organized, disciplined, reliable - may struggle to relax",
            "low": "Flexible, spontaneous - handles chaos well but may be messy",
        },
        "extraversion": {
            "high": "Seeks stimulation, assertive, talkative - needs people to recharge",
            "low": "Seeks solitude, reserved, reflective - noise drains energy",
        },
        "agreeableness": {
            "high": "Peacemaker - trusting, helpful, values harmony",
            "low": "Challenger - skeptical, competitive, great at critical thinking",
        },
        "neuroticism": {
            "high": "Sensitive - feels emotions intensely, prone to worry",
            "low": "Rock - emotionally stable and resilient",
        },
    }

    def score(self, answers: dict[int, str]) -> dict[str, Any]:
        """Score Big Five test from answers."""
        scores = {self.TRAIT_NAMES[trait]: 0 for trait in self.SCORING_KEY}

        for trait, questions in self.SCORING_KEY.items():
            trait_name = self.TRAIT_NAMES[trait]
            for q_num, scoring in questions.items():
                answer = answers.get(q_num, "B")  # Default to B if missing
                scores[trait_name] += scoring.get(answer, 2)  # Default to 2

        # Calculate levels and percentiles
        levels = {}
        percentiles = {}
        interpretations = {}

        for trait, score in scores.items():
            if score >= 13:
                levels[trait] = "Very High"
                percentiles[trait] = 90
                interpretations[trait] = self.INTERPRETATIONS[trait]["high"]
            elif score >= 10:
                levels[trait] = "High"
                percentiles[trait] = 75
                interpretations[trait] = self.INTERPRETATIONS[trait]["high"]
            elif score >= 6:
                levels[trait] = "Moderate"
                percentiles[trait] = 50
                interpretations[trait] = "Balanced between extremes"
            else:
                levels[trait] = "Low"
                percentiles[trait] = 25
                interpretations[trait] = self.INTERPRETATIONS[trait]["low"]

        return {
            "scores": scores,
            "levels": levels,
            "percentiles": percentiles,
            "interpretations": interpretations,
        }


class MBTIScorer:
    """
    Myers-Briggs Type Indicator scorer.

    Uses the scoring key from myers-brigs-answers.md.
    """

    # Question mappings to dimensions
    DIMENSIONS = {
        "E_I": {  # Extraversion vs Introversion
            1: {"A": "I", "B": "E", "C": "I"},
            10: {"C": "E"},  # Only C indicates E
            18: {"A": "J", "B": "P", "C": "F"},  # Mixed
        },
        "S_N": {  # Sensing vs Intuition
            2: {"A": "S", "B": "N", "C": "T"},
            5: {"A": "S", "B": "N", "C": "F"},
            8: {"A": "S", "B": "N", "C": "S"},
            12: {"A": "N", "B": "S", "C": "T"},
            13: {"A": "S", "B": "N", "C": "T"},
        },
        "T_F": {  # Thinking vs Feeling
            3: {"A": "F", "B": "T", "C": "F"},
            6: {"A": "F", "B": "T", "C": "N"},
            9: {"A": "F", "B": "T", "C": "F"},
            11: {"A": "T", "B": "S", "C": "S"},
            14: {"A": "T", "B": "F", "C": "T"},
            17: {"A": "T", "B": "F", "C": "N"},
        },
        "J_P": {  # Judging vs Perceiving
            4: {"A": "J", "B": "P", "C": "J"},
            7: {"A": "J", "B": "P", "C": "P"},
            15: {"A": "J", "B": "P", "C": "J"},
        },
    }

    TYPE_NAMES = {
        "INTJ": "The Architect",
        "INTP": "The Logician",
        "ENTJ": "The Commander",
        "ENTP": "The Debater",
        "INFJ": "The Advocate",
        "INFP": "The Mediator",
        "ENFJ": "The Protagonist",
        "ENFP": "The Campaigner",
        "ISTJ": "The Logistician",
        "ISFJ": "The Defender",
        "ESTJ": "The Executive",
        "ESFJ": "The Consul",
        "ISTP": "The Virtuoso",
        "ISFP": "The Adventurer",
        "ESTP": "The Entrepreneur",
        "ESFP": "The Entertainer",
    }

    def score(self, answers: dict[int, str]) -> dict[str, Any]:
        """Score MBTI test from answers."""
        # Count votes for each dimension
        counts = {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}

        # Process each answer
        for _dim_name, questions in self.DIMENSIONS.items():
            for q_num, mapping in questions.items():
                answer = answers.get(q_num, "B")
                result = mapping.get(answer)
                if result and result in counts:
                    counts[result] += 1

        # Additional scoring from specific questions
        # Q1 is strongest E/I indicator
        q1 = answers.get(1, "B")
        if q1 == "A":
            counts["I"] += 2
        elif q1 == "B":
            counts["E"] += 2
        elif q1 == "C":
            counts["I"] += 1

        # Q4 is strong J/P indicator
        q4 = answers.get(4, "B")
        if q4 == "A":
            counts["J"] += 2
        elif q4 == "B":
            counts["P"] += 2
        elif q4 == "C":
            counts["J"] += 1

        # Determine type
        e_i = "E" if counts["E"] > counts["I"] else "I"
        s_n = "S" if counts["S"] > counts["N"] else "N"
        t_f = "T" if counts["T"] > counts["F"] else "F"
        j_p = "J" if counts["J"] > counts["P"] else "P"

        type_code = f"{e_i}{s_n}{t_f}{j_p}"
        type_name = self.TYPE_NAMES.get(type_code, "Unknown")

        return {
            "type": type_code,
            "type_name": type_name,
            "dimension_scores": {
                "E_I": {"E": counts["E"], "I": counts["I"]},
                "S_N": {"S": counts["S"], "N": counts["N"]},
                "T_F": {"T": counts["T"], "F": counts["F"]},
                "J_P": {"J": counts["J"], "P": counts["P"]},
            },
        }


class EnneagramScorer:
    """
    Enneagram personality type scorer.

    Simplified scoring - counts strongest indicators for each type.
    """

    TYPE_NAMES = {
        1: "The Reformer",
        2: "The Helper",
        3: "The Achiever",
        4: "The Individualist",
        5: "The Investigator",
        6: "The Loyalist",
        7: "The Enthusiast",
        8: "The Challenger",
        9: "The Peacemaker",
    }

    # Question groups by type (simplified)
    # Each question has answers that indicate different types
    SCORING = {
        # Questions 1-4 per type (36 questions / 9 types = 4 each)
        1: [1, 10, 19, 28],
        2: [2, 11, 20, 29],
        3: [3, 12, 21, 30],
        4: [4, 13, 22, 31],
        5: [5, 14, 23, 32],
        6: [6, 15, 24, 33],
        7: [7, 16, 25, 34],
        8: [8, 17, 26, 35],
        9: [9, 18, 27, 36],
    }

    def score(self, answers: dict[int, str]) -> dict[str, Any]:
        """Score Enneagram test from answers."""
        # Count A answers for each type's questions
        type_scores = dict.fromkeys(range(1, 10), 0)

        for type_num, questions in self.SCORING.items():
            for q in questions:
                answer = answers.get(q, "B")
                if answer == "A":
                    type_scores[type_num] += 3
                elif answer == "B":
                    type_scores[type_num] += 2
                elif answer == "C":
                    type_scores[type_num] += 1

        # Find dominant type
        sorted_types = sorted(type_scores.items(), key=lambda x: x[1], reverse=True)
        dominant = sorted_types[0][0]

        # Determine wing (adjacent type with higher score)
        wing_options = [(dominant - 1) if dominant > 1 else 9, (dominant + 1) if dominant < 9 else 1]
        wing = max(wing_options, key=lambda t: type_scores[t])

        return {
            "type": dominant,
            "type_name": self.TYPE_NAMES[dominant],
            "wing": wing,
            "wing_name": self.TYPE_NAMES[wing],
            "type_scores": type_scores,
            "full_type": f"{dominant}w{wing}",
        }


class CliftonScorer:
    """
    Clifton Strengths (StrengthsFinder) scorer.

    34 strength themes grouped into 4 domains.
    """

    THEMES = [
        # Executing
        "Achiever", "Arranger", "Belief", "Consistency", "Deliberative",
        "Discipline", "Focus", "Responsibility", "Restorative",
        # Influencing
        "Activator", "Command", "Communication", "Competition", "Maximizer",
        "Self-Assurance", "Significance", "Woo",
        # Relationship Building
        "Adaptability", "Connectedness", "Developer", "Empathy", "Harmony",
        "Includer", "Individualization", "Positivity", "Relator",
        # Strategic Thinking
        "Analytical", "Context", "Futuristic", "Ideation", "Input",
        "Intellection", "Learner", "Strategic",
    ]

    def score(self, answers: dict[int, str]) -> dict[str, Any]:
        """Score Clifton Strengths test from answers."""
        # Map each question to a strength theme (1:1 mapping for 34 questions)
        theme_scores = dict.fromkeys(self.THEMES, 0)

        for q_num, answer in answers.items():
            if q_num <= len(self.THEMES):
                theme = self.THEMES[q_num - 1]
                if answer == "A":
                    theme_scores[theme] += 3
                elif answer == "B":
                    theme_scores[theme] += 2
                elif answer == "C":
                    theme_scores[theme] += 1

        # Sort by score
        sorted_themes = sorted(theme_scores.items(), key=lambda x: x[1], reverse=True)
        top_5 = [t[0] for t in sorted_themes[:5]]

        # Determine dominant domain
        domains = {
            "Executing": ["Achiever", "Arranger", "Belief", "Consistency", "Deliberative",
                         "Discipline", "Focus", "Responsibility", "Restorative"],
            "Influencing": ["Activator", "Command", "Communication", "Competition", "Maximizer",
                           "Self-Assurance", "Significance", "Woo"],
            "Relationship Building": ["Adaptability", "Connectedness", "Developer", "Empathy",
                                      "Harmony", "Includer", "Individualization", "Positivity", "Relator"],
            "Strategic Thinking": ["Analytical", "Context", "Futuristic", "Ideation", "Input",
                                   "Intellection", "Learner", "Strategic"],
        }

        domain_counts = dict.fromkeys(domains, 0)
        for theme in top_5:
            for domain, themes in domains.items():
                if theme in themes:
                    domain_counts[domain] += 1

        dominant_domain = max(domain_counts.items(), key=lambda x: x[1])[0]

        return {
            "top_5": top_5,
            "all_scores": dict(sorted_themes),
            "dominant_domain": dominant_domain,
            "domain_distribution": domain_counts,
        }
