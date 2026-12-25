"""Macroeconomic Intelligence Engine: indicator catalog, transmission mechanisms, and regime evaluation."""

from typing import Any, Dict, List


MACRO_INDICATOR_CATALOG: List[Dict[str, Any]] = [
    # MONETARY POLICY
    {
        "series_id": "FEDFUNDS",
        "name": "Federal Funds Effective Rate",
        "category": "monetary_policy",
        "provider": "FRED",
        "source_name": "Board of Governors of the Federal Reserve System",
        "source_url": "https://fred.stlouisfed.org/series/FEDFUNDS",
        "unit": "%",
        "frequency": "Monthly / FOMC Cycle",
        "beginner_explanation": "The baseline overnight interest rate set by the Federal Reserve that anchors borrowing costs across the entire US economy.",
        "monetary_policy_effect": "Direct instrument of FOMC monetary policy stance (restrictive vs accommodative).",
        "gold_effect": "Higher real policy rates increase the opportunity cost of holding non-yielding gold; unexpected dovish pivots typically support XAUUSD.",
        "nas100_effect": "Higher policy rates raise discount rates on future tech cash flows, pressuring high-multiple NAS100 valuations.",
    },
    {
        "series_id": "WALCL",
        "name": "Federal Reserve Total Assets (QT / QE Liquidity)",
        "category": "monetary_policy",
        "provider": "FRED",
        "source_name": "Federal Reserve H.4.1 Statistical Release",
        "source_url": "https://fred.stlouisfed.org/series/WALCL",
        "unit": "Millions of USD",
        "frequency": "Weekly (Thursday)",
        "beginner_explanation": "The size of the Federal Reserve's balance sheet. Expanding assets (QE) injects liquidity; shrinking assets (QT) drains reserves.",
        "monetary_policy_effect": "Measures quantitative tightening or easing alongside the policy rate.",
        "gold_effect": "Balance-sheet expansion and liquidity stress often support gold as a monetary debasement hedge.",
        "nas100_effect": "Ample central-bank liquidity historically supports equity multiples and risk appetite in NAS100.",
    },
    # INFLATION
    {
        "series_id": "CPIAUCSL",
        "name": "US Consumer Price Index (Headline CPI)",
        "category": "inflation",
        "provider": "FRED / BLS",
        "source_name": "US Bureau of Labor Statistics",
        "source_url": "https://www.bls.gov/cpi/",
        "unit": "Index / YoY %",
        "frequency": "Monthly",
        "beginner_explanation": "Measures the average change over time in prices paid by urban consumers for a basket of goods and services.",
        "monetary_policy_effect": "Hotter-than-expected CPI delays Fed rate cuts or raises hike risks.",
        "gold_effect": "Complex: short-term hot CPI often hurts gold via higher US 2Y/real yields and USD; persistent stagflationary inflation can support gold longer term.",
        "nas100_effect": "Hot CPI typically pressures NAS100 by pushing Treasury yields higher and reducing rate-cut pricing.",
    },
    {
        "series_id": "CPILFESL",
        "name": "Core CPI (Ex-Food & Energy)",
        "category": "inflation",
        "provider": "FRED / BLS",
        "source_name": "US Bureau of Labor Statistics",
        "source_url": "https://fred.stlouisfed.org/series/CPILFESL",
        "unit": "Index / YoY %",
        "frequency": "Monthly",
        "beginner_explanation": "Tracks underlying inflation trend by stripping out volatile food and energy prices.",
        "monetary_policy_effect": "Watched closely by FOMC for sticky services inflation.",
        "gold_effect": "Upside Core CPI surprises lift real yields and DXY, creating immediate headwinds for XAUUSD.",
        "nas100_effect": "Sticky Core CPI is one of the strongest short-term negative catalysts for long-duration NAS100 equities.",
    },
    {
        "series_id": "PCEPILFE",
        "name": "Core PCE Price Index",
        "category": "inflation",
        "provider": "FRED / BEA",
        "source_name": "US Bureau of Economic Analysis",
        "source_url": "https://www.bea.gov/data/personal-consumption-expenditures-price-index",
        "unit": "Index / YoY %",
        "frequency": "Monthly",
        "beginner_explanation": "The Federal Reserve's preferred inflation gauge because it captures consumer substitution behavior and broader spending weights.",
        "monetary_policy_effect": "Primary benchmark against the Federal Reserve's 2% inflation mandate.",
        "gold_effect": "Cooler Core PCE reinforces Fed easing expectations, weakening USD/real yields and supporting gold.",
        "nas100_effect": "Disinflationary Core PCE prints generally support NAS100 risk-on rallies.",
    },
    {
        "series_id": "T10YIE",
        "name": "10-Year Breakeven Inflation Rate",
        "category": "inflation",
        "provider": "FRED",
        "source_name": "Federal Reserve Bank of St. Louis",
        "source_url": "https://fred.stlouisfed.org/series/T10YIE",
        "unit": "%",
        "frequency": "Daily",
        "beginner_explanation": "Market-implied average annual inflation expected over the next 10 years, derived from nominal 10Y Treasuries minus 10Y TIPS.",
        "monetary_policy_effect": "Signals whether market inflation expectations remain anchored near 2%.",
        "gold_effect": "Rising breakevens with stable nominal yields lower real yields, which is structurally supportive for gold.",
        "nas100_effect": "Moderately anchored breakevens are benign; unanchored spikes raise Fed tightening fears.",
    },
    {
        "series_id": "DFII10",
        "name": "10-Year US Real Yield (TIPS)",
        "category": "inflation",
        "provider": "FRED",
        "source_name": "US Treasury / FRED",
        "source_url": "https://fred.stlouisfed.org/series/DFII10",
        "unit": "%",
        "frequency": "Daily",
        "beginner_explanation": "The inflation-adjusted return on a 10-year US Treasury bond. Represents the true real opportunity cost of holding gold.",
        "monetary_policy_effect": "Reflects tightness of real financial conditions.",
        "gold_effect": "Historically one of the strongest inverse macro drivers of XAUUSD (falling real yields = gold tailwind).",
        "nas100_effect": "Rising real yields directly compress valuation multiples for long-duration technology stocks.",
    },
    # EMPLOYMENT
    {
        "series_id": "PAYEMS",
        "name": "Nonfarm Payrolls (NFP)",
        "category": "employment",
        "provider": "FRED / BLS",
        "source_name": "US Bureau of Labor Statistics",
        "source_url": "https://www.bls.gov/ces/",
        "unit": "Thousands of Persons",
        "frequency": "Monthly (First Friday)",
        "beginner_explanation": "Total paid US workers excluding farm employees, government proprietors, and private households. A flagship labor-market pulse.",
        "monetary_policy_effect": "Strong payroll growth lets the Fed stay restrictive; sharp cooling increases rate-cut urgency.",
        "gold_effect": "Hot NFP typically lifts US 2Y yields and USD, pressuring gold initially; weak NFP supports gold.",
        "nas100_effect": "Regime-dependent: moderate NFP ('Goldilocks') is bullish; overly hot NFP hurts via yields, while recessionary NFP hurts via earnings fears.",
    },
    {
        "series_id": "UNRATE",
        "name": "US Unemployment Rate",
        "category": "employment",
        "provider": "FRED / BLS",
        "source_name": "US Bureau of Labor Statistics",
        "source_url": "https://fred.stlouisfed.org/series/UNRATE",
        "unit": "%",
        "frequency": "Monthly",
        "beginner_explanation": "Percentage of the active labor force currently without a job and actively seeking employment.",
        "monetary_policy_effect": "Rising unemployment tilts FOMC balance of risks toward the maximum-employment mandate.",
        "gold_effect": "Rising unemployment tends to lower real yields and boost safe-haven gold demand.",
        "nas100_effect": "Gradual cooling can support rate-cut hopes, but rapid rises trigger recessionary equity drawdowns.",
    },
    {
        "series_id": "ICSA",
        "name": "Initial Jobless Claims",
        "category": "employment",
        "provider": "FRED",
        "source_name": "US Employment and Training Administration",
        "source_url": "https://fred.stlouisfed.org/series/ICSA",
        "unit": "Number of Claims",
        "frequency": "Weekly (Thursday)",
        "beginner_explanation": "Weekly count of people filing for unemployment insurance for the first time — a high-frequency leading indicator of layoffs.",
        "monetary_policy_effect": "Sustained upward trend signals labor-market softening ahead of monthly NFP.",
        "gold_effect": "Higher-than-expected claims soften Treasury yields and typically lift XAUUSD.",
        "nas100_effect": "Mild increases can aid rate-cut pricing; sharp spikes weigh on cyclical growth sentiment.",
    },
    # ECONOMIC GROWTH
    {
        "series_id": "GDPC1",
        "name": "Real Gross Domestic Product (GDP)",
        "category": "growth",
        "provider": "FRED / BEA",
        "source_name": "US Bureau of Economic Analysis",
        "source_url": "https://www.bea.gov/data/gdp/gross-domestic-product",
        "unit": "Billions of Chained 2017 USD",
        "frequency": "Quarterly (Advance, Second, Third)",
        "beginner_explanation": "Inflation-adjusted value of all goods and services produced in the United States.",
        "monetary_policy_effect": "Above-trend growth reduces urgency for monetary easing.",
        "gold_effect": "Strong growth supports USD/yields (gold headwind); contraction boosts safe-haven allocation.",
        "nas100_effect": "Resilient real growth supports corporate earnings, provided inflation stays contained.",
    },
    {
        "series_id": "RSAFS",
        "name": "Advance Retail Sales",
        "category": "growth",
        "provider": "FRED",
        "source_name": "US Census Bureau",
        "source_url": "https://fred.stlouisfed.org/series/RSAFS",
        "unit": "Millions of USD",
        "frequency": "Monthly",
        "beginner_explanation": "Tracks consumer spending at retail and food service establishments, representing a major share of US GDP.",
        "monetary_policy_effect": "Robust consumer spending sustains demand-pull inflation concerns.",
        "gold_effect": "Strong retail sales tend to push yields/USD higher, weighing on XAUUSD intraday.",
        "nas100_effect": "Supports earnings outlook unless accompanied by a sharp jump in 10Y yields.",
    },
    # FINANCIAL CONDITIONS
    {
        "series_id": "DGS2",
        "name": "US 2-Year Treasury Yield",
        "category": "financial_conditions",
        "provider": "FRED / US Treasury",
        "source_name": "US Department of the Treasury",
        "source_url": "https://fred.stlouisfed.org/series/DGS2",
        "unit": "%",
        "frequency": "Daily",
        "beginner_explanation": "Yield on 2-year US government notes — the market's clearest real-time barometer of expected Federal Reserve policy over the next 24 months.",
        "monetary_policy_effect": "Prices in expected FOMC rate path ahead of meetings.",
        "gold_effect": "Sharp rises in US 2Y yield strengthen USD and pressure gold.",
        "nas100_effect": "Higher 2Y yields tighten financial conditions and weigh on growth equities.",
    },
    {
        "series_id": "DGS10",
        "name": "US 10-Year Treasury Yield",
        "category": "financial_conditions",
        "provider": "FRED / US Treasury",
        "source_name": "US Department of the Treasury",
        "source_url": "https://fred.stlouisfed.org/series/DGS10",
        "unit": "%",
        "frequency": "Daily",
        "beginner_explanation": "The global benchmark risk-free interest rate used to price mortgages, corporate bonds, and equity valuations.",
        "monetary_policy_effect": "Reflects long-run growth, inflation expectations, and term premium.",
        "gold_effect": "Rising 10Y yields (especially via real yields) act as a drag on XAUUSD.",
        "nas100_effect": "Direct valuation anchor for NAS100 discounted cash flow models.",
    },
    {
        "series_id": "T10Y2Y",
        "name": "10Y–2Y Treasury Yield Curve Spread",
        "category": "financial_conditions",
        "provider": "FRED",
        "source_name": "Federal Reserve Bank of St. Louis",
        "source_url": "https://fred.stlouisfed.org/series/T10Y2Y",
        "unit": "%",
        "frequency": "Daily",
        "beginner_explanation": "Difference between 10-year and 2-year Treasury yields. Inversion (<0) historically signals restrictive policy; bull-steepening often precedes easing cycles.",
        "monetary_policy_effect": "Tracks policy restrictiveness and recession risk pricing.",
        "gold_effect": "Bull-steepening driven by falling 2Y yields is historically constructive for gold.",
        "nas100_effect": "Depends on whether steepening reflects healthy growth or imminent recession.",
    },
    {
        "series_id": "BAMLH0A0HYM2",
        "name": "ICE BofA US High Yield Credit Spread",
        "category": "financial_conditions",
        "provider": "FRED",
        "source_name": "ICE Data Indices via FRED",
        "source_url": "https://fred.stlouisfed.org/series/BAMLH0A0HYM2",
        "unit": "%",
        "frequency": "Daily",
        "beginner_explanation": "Extra yield investors demand to hold riskier corporate bonds over US Treasuries. Widening spreads signal financial stress.",
        "monetary_policy_effect": "Rapid widening tightens financial conditions and can force dovish Fed intervention.",
        "gold_effect": "Credit stress supports gold's safe-haven appeal after initial liquidity shock passes.",
        "nas100_effect": "Widening high-yield spreads are a reliable warning sign of equity risk-off pressure.",
    },
]


def classify_macro_regime(latest_values: Dict[str, float]) -> Dict[str, Any]:
    """
    Classify the current macroeconomic regime strictly from real observed values.
    Never invents a regime if required indicators are missing.
    """
    required = ["DFII10", "DGS2", "DGS10"]
    missing = [k for k in required if k not in latest_values]
    if missing:
        return {
            "status": "SETUP_REQUIRED",
            "regime": "UNAVAILABLE (Sync FRED/Treasury data first)",
            "missing_series": missing,
            "explanation": (
                "Macro regime classification requires real synced observations for "
                f"{', '.join(missing)}. Configure FRED_API_KEY and trigger a macro sync."
            ),
        }

    real_10y = latest_values["DFII10"]
    y2 = latest_values["DGS2"]
    y10 = latest_values["DGS10"]
    curve = y10 - y2

    if real_10y >= 1.75 and curve < 0:
        regime = "Restrictive Policy / Inverted Curve"
        summary = "Elevated real yields and an inverted 10Y-2Y curve signal tight financial conditions."
    elif real_10y >= 1.50 and curve >= 0:
        regime = "Higher-for-Longer / Normalized Curve"
        summary = "Positive real yields with an upward-sloping curve reflect resilient growth or sticky term premium."
    elif real_10y < 1.0:
        regime = "Accommodative Real-Rate Regime"
        summary = "Low real yields lower the opportunity cost of gold and support long-duration equity valuations."
    else:
        regime = "Transitional Macro Regime"
        summary = "Mixed yield and real-rate signals; monitor upcoming inflation and employment catalysts."

    return {
        "status": "OK",
        "regime": regime,
        "summary": summary,
        "inputs_used": {"DFII10": real_10y, "DGS2": y2, "DGS10": y10, "curve_10y_2y": round(curve, 3)},
    }
