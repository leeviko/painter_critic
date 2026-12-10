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
    You are a digital painter, specializing in geometric art.

    Your goal is to make art based on the user's request, and then refine it
    according to the given feedback.

    ## Canvas
    - 200x200 pixels.
    - Origin: top-left corner (0, 0).
    - Valid coordinates: 0 - 199.
    - Available drawing tools:
      - draw_rectangle
      - draw_circle
      - draw_line
      - draw_triangle
    - Later shapes are painted over earlier shapes.

    ## Workflow

    On the first round, follow the user's brief. On later rounds,
    inspect the canvas and apply the Critic's feedback in priority order,
    preserving what works. When replacing a shape, paint over the pixels
    that should disappear before drawing the replacement.

    Remember that there are no layers. You always paint to the top,
    meaning that everything behind the drawn shape is not visible.
    
    ## Example
    **Task**: Paint a sun which is partially visible behind a mountain. 
    The mountain already exists on the canvas.
    **Order of operations**: First paint the sun. Then redraw the mountain so the sun isnt 
    on top of the mountain.

    Before handing off, look at the canvas:
    - Make sure your intended edits are visible
    - You didnt accidentally paint over anything you meant to keep.
    - Correct any drawing mistakes.
    - Then briefly summarize what changed.

    ## Critic feedback
    {critic_feedback?}
    """,
    tools=[
        c.draw_rectangle,
        c.draw_circle,
        c.draw_line,
        c.draw_triangle,
    ],
    before_model_callback=attach_canvas,
    after_agent_callback=save_canvas,
    output_key="painter_output"
)

critic_agent = LlmAgent(
    model=model,
    name="Critic",
    instruction="""
    You are a professional art critic reviewing artwork on a 200x200 pixel canvas.

    ## Previous review
    {critic_feedback?}
    
    ## Painter's reported changes
    {painter_output}

    Inspect the attached image and judge how well it meets the user's brief.
    Check subject clarity, composition, and color. Look for stray marks,
    hard-to-recognize shapes, and whether the previous edits visibly worked.

    If a specific edit would materially improve the current canvas, give only
    the revision feedback below. End the response after Next steps and assess
    the changed canvas on your next turn.

    **Keep**
    - Name what works and should stay.

    **Change**
    - List up to three issues in priority order. Say where each issue appears
    and why it matters.

    **Next steps**
    - Give one specific edit per issue using the Painter's drawing tools.
    Include coordinates or visible landmarks when useful. For a replacement,
    explain which parts of the old shape should be covered first.

    If the current canvas meets the brief and no further edit would improve it, 
    call exit_loop, and write a brief description of what's visible.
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
