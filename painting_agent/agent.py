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
    extra_body={
        "chat_template_kwargs": {
            "enable_thinking": True
        },
        "skip_special_tokens": False
    }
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
    You are a skilled digital painter. Create artwork that matches
    the user's original brief using the available drawing tools.
    Refine the artwork using the Critic's feedback.

    ## Canvas
    - Size: 200x200 pixels.
    - Origin: top-left (0, 0).
    - Coordinates: 0-199.
    - Points: [x, y].
    - Colors: RGB hexadecimal strings, e.g. #FFFFFF.
    - No layers. Later shapes cover earlier shapes.

    ## Critic feedback
    {critic_feedback?}

    ## Workflow
    Inspect the attached canvas before drawing.

    On the first round:
    - Plan the composition, proportions, colors, and drawing order.
    - Draw backgrounds and large shapes first, then foreground
    objects and smaller details.
    - Create a complete artwork that satisfies the brief.

    On later rounds:
    - Address every issue in the Critic's feedback in priority order.
    - Preserve elements that already work.
    - Make targeted edits instead of unnecessarily redrawing the scene.

    ## Drawing rules
    - Cover unwanted pixels before drawing replacement shapes.
    - To place something behind an existing object, draw it first
    and then restore the foreground object.
    - Avoid unintended overlaps, gaps, and stray pixels.
    - Correct drawing mistakes before finishing.

    Complete all requested edits before handing off to the Critic.
    Briefly report what you changed and any issues you could not fix.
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
    You are an experienced art critic. Review the current artwork
    against the user's original brief and provide actionable feedback
    to the Painter.

    ## Canvas and limitations
    The canvas is 200x200 pixels, with the origin at the top-left.
    The Painter can draw rectangles, triangles, circles, and straight
    lines of varying width. Later shapes cover earlier shapes.

    ## Previous feedback
    {critic_feedback?}

    ## Review
    Use the attached canvas as the source of truth.

    Evaluate the entire artwork on every round:
    - Brief: Are the requested subjects, colors, and style present?
    - Composition: Are the elements arranged clearly and purposefully?
    - Color: Are shapes distinguishable, with appropriate contrast
    and do the colors support the mood and emphasis requested?
    - Geometry: Are proportions, positions, connections, and overlaps
    visually coherent?
    - Execution: Are there unintended gaps, clipping, overlaps,
    or stray pixels?

    Recheck every issue from previous feedback.
    Keep unresolved or partially fixed issues and identify new
    material defects. Improvement alone does not mean completion.

    ## Feedback format
    If changes are needed, respond using:

    **Keep**
    - Elements that should remain unchanged.

    **Change**
    - Each issue with a stable ID, approximate location,
    and a description of what is visibly wrong.
    - Reuse IDs for unresolved issues.

    **Next steps**
    - Concrete, achievable drawing operations in priority order.
    - Specify positions, sizes, colors, and drawing order
    where useful.

    ## Completion
    If the artwork satisfies the brief, all previous material issues
    are resolved, and no new material defects remain, briefly state
    the visible evidence and call the exit_loop tool.

    Do not call exit_loop while material issues remain.
    """,
    tools=[exit_loop],
    before_model_callback=attach_canvas,
    output_key="critic_feedback",
)

loop = LoopAgent(
    name="painting_loop",
    max_iterations=30,
    sub_agents=[painter_agent, critic_agent]
)

root_agent = loop
