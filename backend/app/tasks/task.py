from crewai import Task

from app.services.agents import financial_analyst, verifier
from app.services.tools import search_tool, financial_document_tool

analyze_financial_document = Task(
    description="Analyze the financial document at {file_path} thoroughly and provide comprehensive investment insights based on the user's query: {query}. Extract key financial metrics, assess company performance, and provide data-driven recommendations.",
    expected_output="""Deliver a comprehensive financial analysis report with the following structured sections:

## Executive Summary
- Brief overview of the company's financial health and key findings

## Key Financial Metrics and Ratios
- Total revenue and growth rates
- Net income and profitability margins
- Key ratios (P/E, P/B, ROE, ROA, etc.)
- Cash flow analysis
- Debt and liquidity metrics

## Company Performance Assessment
- Revenue breakdown by segments
- Cost analysis and margins
- Operational efficiency metrics
- Year-over-year performance comparison

## Market Position and Competitive Analysis
- Market share and industry position
- Competitive advantages and disadvantages
- Industry trends and market dynamics
- SWOT analysis

## Investment Recommendations with Risk Considerations
- Buy/Hold/Sell recommendation with rationale
- Target price and valuation analysis
- Risk factors and mitigation strategies
- Portfolio fit considerations

## Future Outlook and Potential Catalysts
- Growth projections and drivers
- Upcoming catalysts (product launches, expansions, etc.)
- Long-term strategic initiatives
- Potential challenges and opportunities

## Supporting Data and Calculations
- All calculations with formulas
- Source data from the document
- Assumptions and methodology
- Comparative benchmarks

Ensure all analysis is based on actual data from the document and provide specific numbers and calculations.""",
    agent=financial_analyst,
    tools=[financial_document_tool],
    async_execution=False,
)

extract_financial_data = Task(
    description="Extract structured financial data from the document at {file_path} for quantitative analysis. Focus on numerical values from financial statements.",
    expected_output="""Extract and return structured financial data as a JSON object with the following fields:
- total_revenue: Total revenue/revenue
- automotive_revenue: Automotive segment revenue
- energy_revenue: Energy segment revenue
- services_revenue: Services/other revenue
- automotive_cost: Automotive cost of goods sold
- energy_cost: Energy cost of goods sold
- services_cost: Services cost of goods sold
- cost_of_goods_sold: Total COGS
- gross_profit: Gross profit
- operating_income: Operating income/EBIT
- net_income: Net income
- ebit: EBIT (if different from operating income)
- ebitda: EBITDA
- total_assets: Total assets
- current_assets: Current assets
- cash_and_equivalents: Cash and cash equivalents
- accounts_receivable: Accounts receivable
- inventory: Inventory
- current_liabilities: Current liabilities
- total_debt: Total debt
- shareholders_equity: Shareholders' equity
- retained_earnings: Retained earnings
- operating_cash_flow: Operating cash flow
- free_cash_flow: Free cash flow
- capital_expenditures: Capital expenditures
- vehicle_deliveries: Number of vehicles delivered
- rd_expenses: R&D expenses
- market_cap: Market capitalization (if available)

Return only valid JSON with numerical values or null for missing data.""",
    agent=financial_analyst,
    tools=[financial_document_tool],
    async_execution=False,
)

investment_analysis = Task(
    description="Conduct detailed investment analysis based on the financial document and user query: {query}. Focus on valuation, growth prospects, and risk-adjusted returns.",
    expected_output="""Deliver comprehensive investment analysis:
- Valuation assessment (P/E, P/B, EV/EBITDA, etc.)
- Growth analysis and projections
- Competitive positioning
- Risk factors and mitigation strategies
- Investment thesis with entry/exit points
- Portfolio fit considerations""",
    agent=financial_analyst,
    tools=[financial_document_tool],
    async_execution=False,
)

risk_assessment = Task(
    description="Perform comprehensive risk assessment of the financial document and investment opportunity based on query: {query}. Identify and quantify all relevant risks.",
    expected_output="""Provide detailed risk assessment:
- Market risk analysis
- Company-specific risks
- Financial risk metrics
- Industry and sector risks
- Regulatory and compliance risks
- Risk mitigation recommendations
- Overall risk rating and investment implications""",
    agent=financial_analyst,
    tools=[financial_document_tool],
    async_execution=False,
)

    
verification = Task(
    description="Verify the authenticity and completeness of the financial document. Ensure it contains valid financial data and meets regulatory standards.",
    expected_output="""Document verification report:
- Document authenticity confirmation
- Completeness check (required financial statements)
- Data integrity assessment
- Regulatory compliance status
- Any identified issues or concerns
- Recommendation for use in analysis""",
    agent=verifier,
    tools=[financial_document_tool],
    async_execution=False
)