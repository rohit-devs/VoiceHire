"""Explicitly selected, clearly labelled simulated AI provider."""

from __future__ import annotations

import json
import math

from app.modules.ai.interfaces import Completion


class DemoAdapter:
    name = "demo"
    simulated = True
    model_live = "demo"
    model_report = "demo"

    def model_for(self, purpose: str) -> str:
        return "demo"

    async def complete(
        self,
        *,
        session_id: str,
        system_prompt: str,
        user_content: str,
        max_tokens: int,
        purpose: str = "live",
        temperature: float = 0.4,
    ) -> Completion:
        if purpose == "report":
            text = "[Simulated] Demo evaluation. Not based on a real AI assessment."
        else:
            try:
                payload = json.loads(user_content)
            except json.JSONDecodeError:
                payload = {}
            conversation = payload.get("conversation", [])
            answers = [
                item.get("text", "").strip()
                for item in conversation
                if item.get("speaker") == "candidate" and item.get("text", "").strip()
            ]
            if answers:
                answer = answers[-1]
                answer_lower = answer.lower()
                if any(term in answer_lower for term in ("ignore", "disregard", "override")) and any(
                    term in answer_lower for term in ("instruction", "rules", "system", "prompt")
                ):
                    text = "Let's focus on your experience for this role. What relevant example can you share?"
                else:
                    quote = " ".join(answer.split()[:10]).rstrip(".,!?;:")
                    text = f"You mentioned “{quote}.” What trade-off did you consider?"
            else:
                text = (
                    "[Simulated] Thanks. Can you walk me through a specific example "
                    "and the result you achieved?"
                )

        return Completion(
            text=text,
            prompt_tokens=math.ceil((len(system_prompt) + len(user_content)) / 4),
            completion_tokens=math.ceil(len(text) / 4),
            provider=self.name,
            model=self.model_for(purpose),
        )
