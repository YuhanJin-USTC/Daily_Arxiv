from pydantic import BaseModel, Field


class Structure(BaseModel):
    tldr: str = Field(
        description=(
            "Write one self-contained sentence for the paper card. State the system, "
            "central finding and key quantitative comparison or trade-off when available."
        )
    )
    motivation: str = Field(
        description=(
            "In 1–2 sentences, identify the scientific question, the gap or limitation "
            "described by the authors and the objective of the study."
        )
    )
    method: str = Field(
        description=(
            "In 2–3 sentences, describe the theoretical model, numerical method or "
            "experimental design. Include relevant assumptions, dimensionality, "
            "physical regime, parameters, diagnostics and controls where reported."
        )
    )
    result: str = Field(
        description=(
            "In 2–3 sentences, report the main observations or predictions, including "
            "quantitative comparisons, uncertainties, trends and trade-offs. Expand "
            "when needed to retain distinct results or evidence for a mechanism."
        )
    )
    conclusion: str = Field(
        description=(
            "In 1–2 sentences, explain the physical implications drawn by the authors. "
            "Attribute proposed mechanisms and preserve the stated scope and limitations."
        )
    )
