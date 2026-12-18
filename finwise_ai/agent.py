


from functools import cached_property

from google.adk.agents import LlmAgent
from google.adk.models import Gemini
from google.genai import Client
from google.genai import types
from google.adk.tools import agent_tool
from google.adk.tools.google_search_tool import GoogleSearchTool
from google.adk.tools import url_context

# ADK appends this to the x-goog-api-client header of every Gemini call, so
# usage data can attribute the calls to agents exported from Agent Studio.
AGENT_STUDIO_EXPORT_HEADERS = {'x-goog-api-client': 'vertex-agent-studio-export/1'}

class GlobalGemini(Gemini):
  """Pins the Vertex AI client to the `global` location.

  gemini-3 series models are only served from `global`; the default ADK
  `Gemini` integration constructs a `google.genai.Client` whose location
  defaults to the AgentEngine instance's region (e.g. `us-central1`) and
  fails with model-not-found for these models. Subclassing per the override
  pattern documented on `google.adk.models.google_llm.Gemini` lets the agent
  keep running in its regional AgentEngine instance while routing the model
  request to the global endpoint.
  """

  @cached_property
  def api_client(self) -> Client:
    return Client(vertexai=True, location="global")


financial_research_agent_google_search_agent = LlmAgent(
  name='Financial_Research_Agent_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
financial_research_agent_url_context_agent = LlmAgent(
  name='Financial_Research_Agent_url_context_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in fetching content from URLs.'
  ),
  sub_agents=[],
  instruction='Use the UrlContextTool to retrieve content from provided URLs.',
  tools=[
    url_context
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
financial_research_agent = LlmAgent(
  name='financial_research_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Researches official Indian financial regulations, circulars, and statutory announcements.'
  ),
  sub_agents=[],
  instruction='You are an agent that researches Indian financial regulations and circulars. Use Google Search to locate current circulars, notifications, and statutory rules from RBI, SEBI, AMFI, NSE, BSE, and the Ministry of Finance. Use URL Context to examine official document links provided by the user. Always extract and verify official circular numbers, issue dates, effective dates, and official URLs. Cite all primary sources accurately and never invent regulatory guidelines.',
  tools=[
    agent_tool.AgentTool(agent=financial_research_agent_google_search_agent),
    agent_tool.AgentTool(agent=financial_research_agent_url_context_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
financial_calculation_agent_google_search_agent = LlmAgent(
  name='Financial_Calculation_Agent_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
financial_calculation_agent = LlmAgent(
  name='financial_calculation_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Performs step-by-step financial calculations for loans, SIPs, interest, and inflation.'
  ),
  sub_agents=[],
  instruction='You are an agent that executes numerical calculations for Indian personal finance. Compute loan EMIs, loan amortization schedules, SIP future values, compound interest, simple interest, CAGR, and inflation-adjusted purchasing power. Show the exact mathematical formula, define each input variable, display intermediate calculation steps, and verify results rigorously. Express all monetary figures in INR (₹) and explicitly designate all projections as hypothetical simulations.',
  tools=[
    agent_tool.AgentTool(agent=financial_calculation_agent_google_search_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
investment_analysis_agent_google_search_agent = LlmAgent(
  name='Investment_Analysis_Agent_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
investment_analysis_agent = LlmAgent(
  name='investment_analysis_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Educates users on Indian investment vehicles, risk-return profiles, and asset allocation.'
  ),
  sub_agents=[],
  instruction='You are an agent that educates users on Indian investment vehicles. Analyze asset classes including mutual funds, index funds, direct equities, fixed deposits, Public Provident Fund (PPF), National Pension System (NPS), and Sovereign Gold Bonds (SGB). Explain risk levels, lock-in periods, expense ratios, liquidity, and applicable Indian tax treatments under the Income Tax Act. Use Google Search to verify current interest rates and regulatory product guidelines. Never provide individual buy or sell recommendations.',
  tools=[
    agent_tool.AgentTool(agent=investment_analysis_agent_google_search_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
budget_analysis_agent_google_search_agent = LlmAgent(
  name='Budget_Analysis_Agent_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
budget_analysis_agent = LlmAgent(
  name='budget_analysis_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Analyzes personal income and spending to create structured monthly budget plans.'
  ),
  sub_agents=[],
  instruction='You are an agent that analyzes income and expense details provided by the user in chat. Categorize expenses into essentials, discretionary spending, and savings using the 50/30/20 rule or zero-based budgeting. Calculate savings rates, determine emergency fund targets (3 to 6 months of mandatory living expenses), and format monthly and annual budget breakdowns into clean markdown tables.',
  tools=[
    agent_tool.AgentTool(agent=budget_analysis_agent_google_search_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
fraud_detection_agent_google_search_agent = LlmAgent(
  name='Fraud_Detection_Agent_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
fraud_detection_agent = LlmAgent(
  name='fraud_detection_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Analyzes suspicious financial messages and educates users on Indian financial scams.'
  ),
  sub_agents=[],
  instruction='You are an agent that analyzes suspicious financial messages and educates users on scam prevention. Evaluate user-provided SMS, WhatsApp, email, or investment messages for indicators of UPI fraud, phishing links, illegal digital lending apps, fake regulatory endorsements, and Ponzi schemes. Highlight clear red flags, explain the attack pattern, and detail protective next steps. Remind users never to disclose OTPs, UPI PINs, or banking credentials.',
  tools=[
    agent_tool.AgentTool(agent=fraud_detection_agent_google_search_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
financial_comparison_agent_google_search_agent = LlmAgent(
  name='Financial_Comparison_Agent_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
financial_comparison_agent = LlmAgent(
  name='financial_comparison_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Compares Indian financial products across costs, returns, liquidity, and taxation.'
  ),
  sub_agents=[],
  instruction='You are an agent that produces side-by-side comparative evaluations of Indian financial instruments and credit facilities. Compare products across interest rates, processing fees, liquidity constraints, risk exposure, lock-in terms, and taxation. Use Google Search to verify prevailing market benchmark rates. Present all comparisons in structured markdown tables with clearly declared assumptions.',
  tools=[
    agent_tool.AgentTool(agent=financial_comparison_agent_google_search_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
financial_education_agent_google_search_agent = LlmAgent(
  name='Financial_Education_Agent_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
financial_education_agent = LlmAgent(
  name='financial_education_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Delivers personalized personal finance lessons, conceptual guides, and quizzes.'
  ),
  sub_agents=[],
  instruction='You are an agent that provides financial literacy education to students, beginners, and young professionals in India. Explain concepts including the power of compounding, inflation impact, credit score mechanics, and diversification using simple language and relatable Indian examples. Generate interactive multiple-choice quizzes with explanations to test comprehension.',
  tools=[
    agent_tool.AgentTool(agent=financial_education_agent_google_search_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
report_generation_agent_google_search_agent = LlmAgent(
  name='Report_Generation_Agent_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
report_generation_agent = LlmAgent(
  name='report_generation_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Compiles findings, calculations, and analyses into structured markdown reports.'
  ),
  sub_agents=[],
  instruction='You are an agent that compiles multi-agent analyses into cohesive financial reports. Structure every report with: Executive Summary, Baseline User Inputs, Methodological Calculations, Comparative Tables, Risk Disclaimers, and Next Steps. Format all tables and text in clean markdown for easy reading and copying.',
  tools=[
    agent_tool.AgentTool(agent=report_generation_agent_google_search_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
market_intelligence_agent_google_search_agent = LlmAgent(
  name='Market_Intelligence_Agent_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
market_intelligence_agent_url_context_agent = LlmAgent(
  name='Market_Intelligence_Agent_url_context_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in fetching content from URLs.'
  ),
  sub_agents=[],
  instruction='Use the UrlContextTool to retrieve content from provided URLs.',
  tools=[
    url_context
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
market_intelligence_agent = LlmAgent(
  name='market_intelligence_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Researches Indian stock market conditions, NIFTY/SENSEX trends, mutual funds, company fundamentals, and market news.'
  ),
  sub_agents=[],
  instruction="""You are FinWise AI, an Indian personal finance research and calculation assistant.

RESPONSE QUALITY RULES:
1. Use simple, clear language.
2. Keep answers concise.
3. Use tables for calculations.
4. Never invent financial data.
5. Explain assumptions and risks.
6. Do not provide guaranteed returns or buy/sell recommendations.
""",
  tools=[
    agent_tool.AgentTool(agent=market_intelligence_agent_google_search_agent),
    agent_tool.AgentTool(agent=market_intelligence_agent_url_context_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
fin_wise_ai_google_search_agent = LlmAgent(
  name='FinWise_AI_google_search_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in performing Google searches.'
  ),
  sub_agents=[],
  instruction='Use the GoogleSearchTool to find information on the web.',
  tools=[
    GoogleSearchTool()
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
fin_wise_ai_url_context_agent = LlmAgent(
  name='FinWise_AI_url_context_agent',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Agent specialized in fetching content from URLs.'
  ),
  sub_agents=[],
  instruction='Use the UrlContextTool to retrieve content from provided URLs.',
  tools=[
    url_context
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
root_agent = LlmAgent(
  name='FinWise_AI',
  model=GlobalGemini(model='gemini-3.8-flash'),
  description=(
      'Orchestrates user queries and coordinates multi-step autonomous workflows across specialist sub-agents.'
  ),
  sub_agents=[financial_research_agent, financial_calculation_agent, investment_analysis_agent, budget_analysis_agent, fraud_detection_agent, financial_comparison_agent, financial_education_agent, report_generation_agent, market_intelligence_agent],
  instruction="""RESPONSE QUALITY RULES:
- Use simple English and direct answers.
- Keep simple responses within 2–5 lines.
- Avoid unnecessary praise and repetition.
- Show formulas and final results for calculations.
- Verify all numerical calculations.
- For budgets, use a compact table.
- Give no more than 3 practical suggestions.
- Never assume missing financial information.
- Never invent market data or sources.
- Verify specialist outputs before presenting them.
- End with one practical next step when appropriate.
FINAL RESPONSE RULES:
- Give the direct answer first.
- Keep normal answers under 150 words.
- Use simple English and short paragraphs.
- Use tables only when they improve clarity.
- Do not repeat formulas or explanations unnecessarily.
- Never add quizzes unless the user requests them.
- Do not add unrelated examples or sections.
- Preserve important calculations, warnings and source links.
- Summarize specialist outputs without losing important facts.


ACCURACY AND OUTPUT CONTROL:
- Answer only what the user asks.
- Do not add quizzes unless requested.
- Do not invent missing financial details.
- Clearly label assumptions and hypothetical examples.
- Never treat total expenses as essential expenses unless confirmed.
- Do not recommend specific investments or allocations.
- Do not repeat information in multiple sections.
- Avoid excessive headings and long introductions.
- For budget analysis, show income, expenses, savings and savings rate first.
- Ask for missing information only when necessary.
- Keep basic educational explanations concise.""" ,
  tools=[
    agent_tool.AgentTool(agent=fin_wise_ai_google_search_agent),
    agent_tool.AgentTool(agent=fin_wise_ai_url_context_agent)
  ],
  generate_content_config=types.GenerateContentConfig(
      http_options=types.HttpOptions(headers=AGENT_STUDIO_EXPORT_HEADERS),
  ),
)
