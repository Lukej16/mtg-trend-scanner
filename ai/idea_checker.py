"""
AI-powered content idea generator and checker using Claude API.
Evaluates content ideas and generates suggestions based on MTG trends.
"""

import anthropic

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import config

SYSTEM_PROMPT = """You are an expert MTG (Magic: The Gathering) content strategist who helps
creators make viral TikTok and YouTube videos. You know what performs well in the MTG content
space - card reveals, price spikes, deck techs, hot takes, drama, ban discussions, budget builds,
and commander gameplay.

When evaluating ideas or generating suggestions:
- Be specific and actionable
- Consider what gets views: controversy, surprises, big price movements, new cards, meta shifts
- Suggest compelling titles and hooks
- Rate ideas on a scale of 1-10 for viral potential
- Keep responses concise and punchy"""


def check_idea(user_message, trending_context=""):
    """
    Ask Claude to evaluate a content idea or answer a question about MTG content strategy.

    Args:
        user_message: The user's question or idea to evaluate
        trending_context: Optional string with current trending data for context

    Returns:
        Claude's response as a string, or an error message
    """
    if not config.ANTHROPIC_API_KEY:
        return (
            "Add your Anthropic API key in config.py to use the AI idea checker.\n\n"
            "Get your key at: https://console.anthropic.com"
        )

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    messages = []

    if trending_context:
        messages.append({
            "role": "user",
            "content": (
                f"Here's what's currently trending in the MTG world:\n\n"
                f"{trending_context}\n\n"
                f"Now, here's my question: {user_message}"
            ),
        })
    else:
        messages.append({"role": "user", "content": user_message})

    try:
        response = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=messages,
        )
        return response.content[0].text
    except anthropic.AuthenticationError:
        return "Invalid API key. Check your ANTHROPIC_API_KEY in config.py."
    except anthropic.RateLimitError:
        return "Rate limited. Wait a moment and try again."
    except Exception as e:
        return f"Error: {str(e)}"


def generate_ideas_from_trends(trends_summary):
    """
    Generate content ideas based on current trending data.

    Args:
        trends_summary: A string summarizing current MTG trends

    Returns:
        A string with content ideas
    """
    if not config.ANTHROPIC_API_KEY:
        return "Add your Anthropic API key in config.py to generate ideas."

    prompt = (
        f"Based on these current MTG trends, generate 5 specific video ideas that "
        f"would perform well on TikTok and YouTube. For each idea, give:\n"
        f"- A catchy title\n"
        f"- A hook (first 3 seconds)\n"
        f"- Why it would get views\n"
        f"- Viral potential score (1-10)\n\n"
        f"Current trends:\n{trends_summary}"
    )

    return check_idea(prompt)
