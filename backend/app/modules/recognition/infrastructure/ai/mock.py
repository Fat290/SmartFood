import asyncio

from app.modules.recognition.domain.entities import Box, DetectedFood


class MockVisionInference:
    """Stand-in when GEMINI_API_KEY is empty: the four items of frontend/public/demo/scan-sample.jpg, whatever the photo.
    Same shape as a real result, so the review and confirm flow can be built and tested offline."""

    model = "mock"
    task_type = "vision_llm"

    async def analyse(self, image: bytes, mime_type: str) -> list[DetectedFood]:
        await asyncio.sleep(1.5)  # long enough for the frontend to show its analysing state
        return [
            DetectedFood("Basil", "Vegetables", Box(0.042, 0.196, 0.183, 0.322), 0.62, 0.62, "Semi-Fresh", 0.58, "vision_llm"),
            DetectedFood("Lemon", "Fruit", Box(0.408, 0.302, 0.088, 0.12), 0.94, 0.94, "Fresh", 0.9, "vision_llm"),
            DetectedFood("Orange", "Fruit", Box(0.367, 0.358, 0.097, 0.109), 0.91, 0.91, "Fresh", 0.88, "vision_llm"),
            DetectedFood("Tomato", "Vegetables", Box(0.463, 0.358, 0.097, 0.111), 0.88, 0.88, "Semi-Fresh", 0.8, "vision_llm"),
        ]
