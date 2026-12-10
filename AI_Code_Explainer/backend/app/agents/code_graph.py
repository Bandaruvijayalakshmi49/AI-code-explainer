from typing import Literal, TypedDict

from langgraph.graph import END, StateGraph

from app.services.llm_service import generate_text


class CodeState(TypedDict):
    operation: Literal["explain", "debug", "optimize", "documentation"]
    code: str
    language: str
    depth: str
    understanding: str
    result: str


async def understand(state: CodeState) -> CodeState:
    prompt = (
        f"Analyze the structure of this {state['language']} code. Identify language, main entities, "
        "control flow, and important dependencies. Do not provide a final explanation yet.\n\n"
        f"```{state['language']}\n{state['code']}\n```"
    )
    state["understanding"] = await generate_text(
        "You are a code understanding agent.",
        prompt,
    )
    return state


def route_operation(state: CodeState) -> str:
    return state["operation"]


async def explain_node(state: CodeState) -> CodeState:
    prompt = (
        f"Use this structural analysis:\n{state['understanding']}\n\n"
        f"Explain the original {state['language']} code at {state['depth']} depth with execution flow, "
        "important constructs, input/output examples, and line-level explanations.\n\n"
        f"```{state['language']}\n{state['code']}\n```"
    )
    state["result"] = await generate_text("You are a code explanation agent.", prompt)
    return state


async def debug_node(state: CodeState) -> CodeState:
    prompt = (
        f"Using this analysis:\n{state['understanding']}\n\n"
        "Identify likely syntax and logical issues, explain them, provide corrected code, and separate "
        "detected issues from possible improvements. Do not claim code was executed.\n\n"
        f"```{state['language']}\n{state['code']}\n```"
    )
    state["result"] = await generate_text("You are a bug detection agent.", prompt)
    return state


async def optimize_node(state: CodeState) -> CodeState:
    prompt = (
        f"Using this analysis:\n{state['understanding']}\n\n"
        "Identify inefficiencies, propose optimized code, and compare time/space complexity. "
        "Explain every meaningful tradeoff.\n\n"
        f"```{state['language']}\n{state['code']}\n```"
    )
    state["result"] = await generate_text("You are a code optimization agent.", prompt)
    return state


async def documentation_node(state: CodeState) -> CodeState:
    prompt = (
        f"Using this analysis:\n{state['understanding']}\n\n"
        "Generate docstrings, parameter and return documentation, a README section, and a project summary.\n\n"
        f"```{state['language']}\n{state['code']}\n```"
    )
    state["result"] = await generate_text("You are a documentation agent.", prompt)
    return state


def build_code_graph():
    builder = StateGraph(CodeState)
    builder.add_node("understand", understand)
    builder.add_node("explain", explain_node)
    builder.add_node("debug", debug_node)
    builder.add_node("optimize", optimize_node)
    builder.add_node("documentation", documentation_node)
    builder.set_entry_point("understand")
    builder.add_conditional_edges(
        "understand",
        route_operation,
        {
            "explain": "explain",
            "debug": "debug",
            "optimize": "optimize",
            "documentation": "documentation",
        },
    )
    builder.add_edge("explain", END)
    builder.add_edge("debug", END)
    builder.add_edge("optimize", END)
    builder.add_edge("documentation", END)
    return builder.compile()

