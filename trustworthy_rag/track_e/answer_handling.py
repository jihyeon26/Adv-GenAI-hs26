"""Track E (clarification) and answer handling on top of Track F, without modifying the reference code.

The Track F error analysis (Step 3) left three groups of wrong actions, all decided by what the
generator writes once it sees whole, well-ranked chunks:

* **ambiguous questions** are answered with a list of readings instead of a clarifying question; the
  reference clarification path is gated by sufficiency < 0.65, which better evidence now exceeds;
* **insufficient evidence**: the generator describes related facts and adds "the chunks do not specify
  ...", which passes verification and is returned as an answer;
* **false premises**: the generator finds no reason for an event that did not happen and abstains,
  instead of correcting the premise.

Two changes address them:

1. ``RuledGenerator`` - the reference generator with three added rules: report ``evidence_found=false``
   when the specific fact asked for is not in the chunks; correct a premise the chunks contradict; and
   for a question with several readings, say so first and list the readings.
2. ``add_clarification_guard`` - after the pipeline has produced an answer, an answer that says the
   question is ambiguous or has several readings is turned into a clarification; the clarifying
   question is written by the utility model from the question and the listed readings.

The guard looks at wording only. A first version also fired on any answer with three or more list
items; on the original benchmark answers that rule turned six answers to list questions ("who works on
...", "how do ... respond") into clarifications, so it was removed (``check_guard.py``).
"""
from __future__ import annotations

import pathlib
import re
import sys
from typing import List

_ADD = pathlib.Path(__file__).resolve().parent.parent
for p in (_ADD.parent / "baseline" / "src",):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from agentic.generator import _SCHEMA, _SYSTEM, AnswerGenerator, _format_chunks  # noqa: E402
from agentic.state import Chunk  # noqa: E402
from baseline import config  # noqa: E402

GENERATOR_RULES = """
Additional rules:
- Answer what is asked. If the chunks do not state the specific fact the question asks for (the
  number, amount, name, date, reason or property), set evidence_found to false and do not describe
  related facts instead. If they state part of it, answer that part.
- If the question assumes something that the chunks contradict (for example, asks why something
  happened that the chunks show did not happen), say that the premise is not supported, state what the
  chunks do say, and set evidence_found to true.
- If the question has several plausible readings that the chunks answer differently (different people,
  places, buildings, events or rankings with the same description), do not pick one: begin the answer
  with "The question is ambiguous" and list the readings briefly. A value that changed over time is not
  ambiguous: give the values with their dates."""


class RuledGenerator(AnswerGenerator):
    """The reference AnswerGenerator with GENERATOR_RULES appended to its system prompt."""

    def generate(self, query: str, chunks: List[Chunk]) -> dict:
        evidence = _format_chunks(chunks, self.k)
        data = self.llm.complete_json(
            system=_SYSTEM + "\n" + GENERATOR_RULES.strip("\n"),
            user=f"Question: {query}\n\nEvidence chunks:\n{evidence}",
            schema=_SCHEMA,
            model=config.AGENT_MODEL_GENERATION,
            max_tokens=1600,  # 900 (reference) truncated two long list answers of the original benchmark
        )
        return {
            "answer": data.get("answer", "").strip(),
            "citations": [c for c in data.get("citations", []) if isinstance(c, str)],
            "evidence_found": bool(data.get("evidence_found", True)),
        }


# an answer that presents alternative readings rather than one answer
ALTERNATIVES = re.compile(
    r"\bthe question is ambiguous\b|\b(is|are) ambiguous\b|\bdepends on\b"
    r"|\bmultiple\b.{0,40}\b(named|called|mentioned)\b|\bseveral (different|distinct)\b",
    re.IGNORECASE,
)

_CLARIFY_SYSTEM = """A user asked a question about ETH Zurich that has several readings. A draft answer lists
the readings found in the evidence. Ask ONE short clarifying question that lets the user choose between
them, naming the options briefly. Return only the question, in the language of the user's question."""


def needs_clarification(answer: str) -> bool:
    return bool(ALTERNATIVES.search(answer or ""))


def clarifying_question(llm, query: str, answer: str) -> str:
    fallback = "Could you clarify which of these you mean?"
    if not llm.available:
        return fallback
    try:
        return llm.complete_text(system=_CLARIFY_SYSTEM, user=f"Question: {query}\n\nDraft answer:\n{answer}",
                                 model=config.AGENT_MODEL_UTILITY, max_tokens=150).strip() or fallback
    except Exception:  # noqa: BLE001
        return fallback


def add_clarification_guard(rag) -> None:
    """Wrap ``rag.answer``: an answer that presents alternative readings becomes a clarification."""
    original = rag.answer

    def answer(qid, query, qa_item=None):
        trace = original(qid, query, qa_item)
        f = trace.final
        if f.get("action") == "answer" and needs_clarification(f.get("answer")):
            question = clarifying_question(rag.llm, query, f.get("answer"))
            trace.final = {**f, "action": "clarify", "answer": None, "clarifying_question": question,
                           "draft_answer": f.get("answer"), "clarification_guard": True}
            trace.log("decide", action="clarify", reason="answer lists alternative readings → clarify instead")
            trace.log("final", **trace.final)
        return trace

    rag.answer = answer
