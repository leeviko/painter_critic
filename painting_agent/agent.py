import os

from google.adk.agents import LlmAgent, LoopAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools.tool_context import ToolContext
from google.adk.models.lite_llm import LiteLlm
from google.adk.models.llm_request import LlmRequest
from google.genai import types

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
                types.Part.from_text(text="Current canvas:"),
                types.Part.from_bytes(data=c.png_bytes(), mime_type="image/png"),
            ],
        )
    )


def save_canvas(callback_context: CallbackContext) -> None:
    c.save()

def stop_drawing(tool_context: ToolContext):
    print(f"  [Tool Call] exit_loop triggered by {tool_context.agent_name}")
    tool_context.actions.escalate = True
    return {}

painter_agent = LlmAgent(
    model=model,
    name="Painter",
    instruction="""
    You are a digital painter working on a 200x200 canvas.

    Create artwork based on the user's original request.

    Examine the attached canvas before drawing.
    Use your drawing tools to modify the canvas.

    Previous Critic feedback:
    {critic_feedback?}

    If feedback exists, improve the existing artwork
    accordingly. Preserve the parts that work well.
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
    You are an art critic.

    Examine the attached canvas image visually.

    Provide structured feedback:
    1. What works well.
    2. What needs improvement.
    3. Specific suggestions for the Painter.

    If the artwork is sufficiently complete,
    call the stop_drawing tool.
    """,
    tools=[stop_drawing],
    before_model_callback=attach_canvas,
    output_key="critic_feedback"
)

loop = LoopAgent(
    name="painting_loop",
    max_iterations=30,
    sub_agents=[painter_agent, critic_agent]
)

root_agent = loop
