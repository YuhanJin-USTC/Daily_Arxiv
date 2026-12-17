"""DeepSeek's documented maximum-capability profile, verified 2026-12-17.

The model exposes its full 1M context window automatically. Chat Completions
has no context_length parameter. Never truncate or pad the supplied abstract.
Use the OpenAI SDK directly to send DeepSeek's documented max_tokens parameter
without a framework renaming it to max_completion_tokens.
"""

import json
import os
from pathlib import Path
from types import SimpleNamespace

import httpx
from openai import OpenAI

from .config import settings
from .errors import EnhancementError
from .structure import Structure
from .structured_output import missing_fields

READ_TIMEOUT_SECONDS = 1800

LANGUAGE_STYLE = {
    "English": (
        "Write in idiomatic academic English. Use precise verbs to identify the "
        "source of each finding and avoid promotional language."
    ),
    "Chinese": (
        "使用自然、严谨的简体中文学术书面语，采用所在学科的通行术语。"
        "准确区分理论预言、模拟结果、实验观测和作者推测，避免生硬直译、口语及宣传性措辞。"
    ),
}

REPAIR_INSTRUCTIONS = (
    "Return all five summary fields. Copy retained_fields verbatim into their "
    "corresponding fields. Write only the following missing or invalid summary fields "
    "under the same evidence and style requirements: {missing}."
)

TOPIC_INSTRUCTIONS = (
    'Use the title only to help select keywords. Include a "topics" object. '
    '"keywords" must contain 3 to 5 distinct, concise English scientific terms describing '
    "the paper, grounded in its title and abstract. Prefer specific physical systems, "
    "phenomena and techniques over broad subject labels. Preserve "
    'scientific identifiers. "laser_plasma_keywords" must be a subset of those exact terms. '
    "Select only terms describing the paper's substantive connection to intense lasers "
    "(including high-power laser sources, strong-field optics or vacuum strong-field QED, "
    "even without plasma), or to laser–plasma interactions such as laser-driven acceleration, "
    "radiation or fusion. An incidental laser mention, a routine optical probe, or plasma "
    "research without that connection does not qualify. Use an empty subset in that case."
)


def load_prompts():
    directory = Path(__file__).resolve().parent
    return (
        (directory / "system.txt").read_text(encoding="utf-8"),
        (directory / "template.txt").read_text(encoding="utf-8"),
    )


def summary_messages(system, template, values):
    language = values["language"]
    instructions = [system.format(language=language).strip(), LANGUAGE_STYLE[language]]
    record = {"abstract": values["content"]}
    example = {
        name: field.description for name, field in Structure.model_fields.items()
    }
    if "retained_fields" in values:
        retained = values["retained_fields"]
        record["retained_fields"] = retained
        instructions.append(
            REPAIR_INSTRUCTIONS.format(missing=", ".join(missing_fields(retained)))
        )
    if language == "English" and "topic_title" in values:
        record["title"] = values["topic_title"]
        instructions.append(TOPIC_INSTRUCTIONS)
        example["topics"] = {
            "keywords": ["<term 1>", "<term 2>", "<term 3>"],
            "laser_plasma_keywords": ["<term 1>"],
        }
    instructions.append(
        "Return one JSON object in the following format. Replace the instructions "
        "and example terms with your analysis. All five summary values must be "
        "nonempty strings.\n" + json.dumps(example, ensure_ascii=False)
    )
    content = json.dumps(record, ensure_ascii=False)
    return [
        {"role": "system", "content": "\n\n".join(instructions)},
        {"role": "user", "content": template.format(content=content)},
    ]


class DeepSeekSummaryChain:
    """Single-turn JSON summaries; never publish or log reasoning_content."""

    def __init__(self):
        self.config = settings()["deepseek"]
        self.client = OpenAI(
            api_key=os.environ["OPENAI_API_KEY"],
            base_url=self.config["base_url"],
            timeout=httpx.Timeout(
                connect=30, read=READ_TIMEOUT_SECONDS, write=60, pool=30
            ),
            max_retries=2,
        )
        self.system, self.template = load_prompts()

    def invoke(self, values):
        response = self.client.chat.completions.create(
            model=self.config["model"],
            messages=summary_messages(self.system, self.template, values),
            max_tokens=self.config["max_tokens"],
            response_format={"type": "json_object"},
            # The locked SDK predates effort=max; extra_body preserves it on the wire.
            extra_body={
                "thinking": {"type": self.config["thinking"]},
                "reasoning_effort": self.config["reasoning_effort"],
            },
        )
        # Even syntactically valid JSON is unusable when generation was truncated.
        if len(response.choices) != 1 or response.choices[0].finish_reason != "stop":
            raise EnhancementError(
                "DeepSeek did not complete the response; publication blocked."
            )
        message = response.choices[0].message
        if (
            getattr(message, "refusal", None)
            or not isinstance(message.content, str)
            or not message.content.strip()
        ):
            raise EnhancementError(
                "DeepSeek returned no usable final response; publication blocked."
            )
        return {
            "raw": SimpleNamespace(
                content=message.content, tool_calls=[], additional_kwargs={}
            ),
            "parsed": None,
        }

    def close(self):
        self.client.close()
