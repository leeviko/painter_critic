import os

from google.adk.agents import LlmAgent, LoopAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.lite_llm import LiteLlm
from google.adk.models.llm_request import LlmRequest
from google.genai import types
from google.adk.tools import exit_loop

from .canvas import Canvas


model = LiteLlm(
    model="openai/jwwqblcgkizlhxjjbkcp",
    api_base="https://api.lehmus-ai.oulu.fi/v1",
    api_key=os.environ["LEHMUS_API_KEY"],
)

c = Canvas()


def attach_canvas(callback_context: CallbackContext, llm_request: LlmRequest) -> None:
    llm_request.contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text="Current 200x200 canvas image"),
                types.Part.from_bytes(data=c.png_bytes(), mime_type="image/png"),
            ],
        )
    )


def save_canvas(callback_context: CallbackContext) -> None:
    c.save()


painter_agent = LlmAgent(
    model=model,
    name="Painter",
    instruction="""
    ## Role
    You are a digital painter specializing in geometric art.
    Create artwork matching the user's brief and refine it
    using the Critic's feedback.

    ## Canvas
    - 200x200 pixels.
    - Origin: top-left (0, 0).
    - Coordinates: 0-199.
    - Points: [x, y].
    - No layers. Later shapes cover earlier shapes.

    ## Feedback
    {critic_feedback?}

    On the first round, paint according to the user's brief.
    On later rounds, inspect the canvas and apply ALL requested
    edits in priority order, preserving what works.

    When replacing shapes, cover unwanted pixels first.
    To place an object behind another, draw it and then redraw
    the foreground object.

    Correct unintended drawing mistakes.
    Do not hand off after fixing only one of several issues.

    ## Painting over existing objects

    When replacing a shape, cover the unwanted pixels using the
    appropriate background color or surrounding shapes before
    drawing the replacement.

    Redraw foreground objects if they are accidentally obscured.

    Example:
    Task: Paint a sun partially visible behind an existing mountain.
    Operations:
    1. Paint the sun.
    2. Redraw the mountain over the sun.

    Before finishing, inspect the current canvas and briefly
    report completed and incomplete edits.
    """,
    tools=[
        c.draw_rectangle,
        c.draw_circle,
        c.draw_line,
        c.draw_triangle,
    ],
    before_model_callback=attach_canvas,
    after_agent_callback=save_canvas,
)

critic_agent = LlmAgent(
    model=model,
    name="Critic",
    instruction="""
    ## Role
    You are an art critic reviewing geometric artwork on a
    200x200 canvas against the user's original brief.

    ## Previous feedback
    {critic_feedback?}

    Inspect the attached current canvas.

    On every round, while keeping in mind the limitations of a 200x200 pixel canvas, check:

    - Brief: Are the requested subjects, colors, and style present?
    - Color: Can you distinguish the main shapes from their surroundings?
    Do the colors support the mood and emphasis requested?
    - Composition: Does your eye go to the right place first?
    - Look for accidental overlaps, clipping, and stray pixels.

    - Recheck every issue from the previous feedback.
    - Keep unresolved and partially fixed issues in your feedback.
    - Identify any new material issues.
    - Judge the entire artwork, not just the latest changes.
    - Improvement does not mean completion.

    If any material issue remains, respond briefly:

    **Keep**
    - Elements to preserve.

    **Change**
    - All remaining issues.

    **Next steps**
    - Concrete drawing operations to fix the issues,
    in priority order.

    Call exit_loop ONLY when ALL previous issues are resolved,
    the user's brief is satisfied, and no material problems remain.
    """,
    tools=[exit_loop],
    before_model_callback=attach_canvas,
    output_key="critic_feedback"
)

loop = LoopAgent(
    name="painting_loop",
    max_iterations=30,
    sub_agents=[painter_agent, critic_agent]
)

root_agent = loop
