"""Structured 3-Level AI Trading Academy Curriculum, Quizzes, Flashcards & Case Studies."""

from typing import Any, Dict, List


ACADEMY_MODULES: List[Dict[str, Any]] = [
    {
        "slug": "real-yields-and-gold",
        "title": "Why US Real Yields Drive XAUUSD — And When They Diverge",
        "instruments": ["XAUUSD", "DFII10", "DXY"],
        "level_1_simple": (
            "Gold does not pay interest. When inflation-adjusted US Treasury bonds ('real yields') pay more, "
            "holding gold has a higher opportunity cost, which often pressures gold. When real yields fall, gold becomes more attractive."
        ),
        "level_2_professional": (
            "The 10-year TIPS yield (DFII10) decomposes nominal 10Y Treasury yields into real return plus breakeven inflation. "
            "Gold historically exhibits a strong negative correlation to real yields via institutional portfolio allocation and USD carry differentials. "
            "However, structural regimes—such as sovereign central-bank reserve diversification, fiscal dominance concerns, or geopolitical sanctions risk—can decouple gold from TIPS yields for extended periods."
        ),
        "level_3_analyst_thinking": (
            "Before trading a CPI or FOMC release on XAUUSD, decompose the bond move: did nominal 10Y yields rise because breakeven inflation jumped (neutral-to-bullish gold) "
            "or because real yields surged (bearish gold)? Always check whether central-bank physical demand or geopolitical risk is overriding the real-yield relationship."
        ),
        "hide_ai_exercise": {
            "prompt": (
                "Scenario: US Core CPI prints 0.1% hotter than consensus, lifting US 2Y yields by 9 bps and 10Y TIPS real yields by 6 bps. "
                "Yet XAUUSD sells off for only 12 minutes before reversing higher while DXY stalls. "
                "Write your independent hypothesis explaining what could drive this divergence and what evidence would invalidate a bullish continuation."
            ),
            "evidence_facts": [
                "US Core CPI beat consensus by +0.1% MoM.",
                "US 2Y nominal yield rose +9 bps; 10Y real yield rose +6 bps.",
                "XAUUSD reversed its initial drop within 12 minutes while DXY failed to break prior-day highs.",
            ],
            "reference_ai_conclusion": (
                "Two competing mechanisms warrant inspection: (1) 'Sell the rumor, buy the fact' positioning unwind if traders were already heavily short gold into CPI; "
                "(2) Non-yield-sensitive safe-haven or central-bank demand absorbing futures selling. Invalidation for bullish continuation: DXY breaking higher alongside sustained real-yield expansion."
            ),
        },
        "quiz": [
            {
                "id": "ryg-1",
                "question": "Which decomposition of a rising nominal 10-year Treasury yield is typically MOST bearish for XAUUSD?",
                "options": [
                    "Rising breakeven inflation with flat real yields",
                    "Rising 10-year TIPS real yields with flat or falling breakeven inflation",
                    "Falling real yields alongside falling nominal yields",
                ],
                "correct_index": 1,
                "explanation": "Higher real yields raise the inflation-adjusted opportunity cost of holding non-yielding gold.",
            }
        ],
        "flashcards": [
            {
                "front": "What is the formula linking Nominal Yield, Real Yield, and Breakeven Inflation?",
                "back": "Real Yield (TIPS) ≈ Nominal Treasury Yield − Breakeven Inflation Rate.",
            },
            {
                "front": "Why can XAUUSD rise even when US real yields rise?",
                "back": "Central-bank reserve buying, geopolitical risk premia, fiscal sustainability concerns, or crowded short positioning unwinds can temporarily override the real-yield correlation.",
            },
        ],
    },
    {
        "slug": "nas100-duration-and-fed-expectations",
        "title": "NAS100 as a Long-Duration Asset: US 2Y Yields, Liquidity & VIX",
        "instruments": ["NAS100", "DGS2", "DGS10", "VIX"],
        "level_1_simple": (
            "Large technology companies in the Nasdaq-100 earn a big portion of their expected profits years in the future. "
            "When interest rates jump unexpectedly, those future profits are worth less today, which often pulls NAS100 lower."
        ),
        "level_2_professional": (
            "Equity duration measures sensitivity of present value to discount-rate changes. Because NAS100 is heavily weighted toward high-growth technology, "
            "a sudden repricing in US 2Y/10Y yields compresses forward P/E multiples unless offset by upward earnings revisions. "
            "Meanwhile, the macro regime determines whether weak data is 'good news' (lower yields, Fed cuts) or 'bad news' (recessionary earnings contraction)."
        ),
        "level_3_analyst_thinking": (
            "Never assume 'weak NFP = bullish NAS100'. First identify the active regime: in an inflation-fear regime, cooling labor data lowers yields and boosts NAS100; "
            "in a growth-scare regime (widening high-yield credit spreads, rising VIX), weak labor data triggers earnings downgrades and equity selloffs."
        ),
        "hide_ai_exercise": {
            "prompt": (
                "Scenario: Nonfarm Payrolls misses expectations significantly and the unemployment rate ticks up +0.2%. "
                "US 2Y yields drop 14 bps, high-yield credit spreads widen, and VIX jumps +15%. "
                "Write your hypothesis for NAS100 across 0–30 minutes vs 1–5 sessions, including what evidence separates a relief rally from a growth-scare selloff."
            ),
            "evidence_facts": [
                "NFP missed consensus; unemployment rate rose +0.2%.",
                "US 2Y Treasury yield fell -14 bps.",
                "High-yield credit spreads widened and VIX spiked +15%.",
            ],
            "reference_ai_conclusion": (
                "Simultaneous credit-spread widening and VIX expansion indicate a growth-scare regime where lower yields may NOT sustain an equity rally. "
                "Watch whether NAS100 fails to hold any initial rate-cut spike as earnings risk dominates discount-rate relief."
            ),
        },
        "quiz": [
            {
                "id": "nas-1",
                "question": "Why does a sharp rise in US real yields typically hit NAS100 harder than defensive value sectors?",
                "options": [
                    "NAS100 constituents have longer cash-flow duration, making present valuations more sensitive to higher discount rates.",
                    "NAS100 companies cannot borrow in US dollars.",
                    "Higher yields automatically reduce VIX to zero.",
                ],
                "correct_index": 0,
                "explanation": "Long-duration growth cash flows further in the future suffer larger present-value reductions when discount rates rise.",
            }
        ],
        "flashcards": [
            {
                "front": "When does 'bad economic news' become 'bad news for NAS100'?",
                "back": "When recession risk, rising unemployment, and widening credit spreads threaten corporate earnings more than lower yields help valuations.",
            }
        ],
    },
    {
        "slug": "otc-spot-vs-exchange-futures",
        "title": "Market Microstructure Integrity: XAUUSD OTC Spot vs COMEX GC Futures",
        "instruments": ["XAUUSD", "GC", "NAS100", "NQ"],
        "level_1_simple": (
            "Spot gold (XAUUSD) trades across a decentralized network of banks and brokers, so there is no single central order book. "
            "COMEX Gold Futures (GC) trade on a regulated exchange with official volume and open interest."
        ),
        "level_2_professional": (
            "The Exchange for Physical (EFP) basis links London OTC spot gold to COMEX GC futures via interest-rate carry and delivery logistics. "
            "Order-flow tools (footprint, DOM, CVD, open interest) are only structurally verifiable on centralized exchange feeds like COMEX GC or CME NQ, "
            "never on retail CFD tick counts."
        ),
        "level_3_analyst_thinking": (
            "Always verify contract expiry, rollover dates, and basis spread before mapping COMEX GC Volume Profile levels (POC, VAH, VAL) onto an XAUUSD spot chart. "
            "Treat broker tick volume as an activity proxy, not global institutional order flow."
        ),
        "hide_ai_exercise": {
            "prompt": (
                "Scenario: You observe heavy resting bids on COMEX GC futures at a round number during contract rollover week, "
                "while XAUUSD spot trades $14 lower due to futures carry. How should you interpret this without confusing OTC and exchange liquidity?"
            ),
            "evidence_facts": [
                "COMEX GC futures are in active rollover week with a $14 carry basis above XAUUSD spot.",
                "Order book depth is observed on COMEX GC, not on OTC XAUUSD.",
            ],
            "reference_ai_conclusion": (
                "Rollover spreads can distort raw futures volume and resting liquidity. Always adjust for the spot-futures basis and verify whether volume is outright directional flow or calendar-spread rolling."
            ),
        },
        "quiz": [
            {
                "id": "micro-1",
                "question": "Can a COMEX GC futures order book be labeled as the exact XAUUSD spot order book?",
                "options": [
                    "Yes, they are the exact same centralized exchange.",
                    "No — XAUUSD is a decentralized OTC spot market while COMEX GC is an exchange-traded futures contract linked via basis/arbitrage.",
                    "Only during the Asian session.",
                ],
                "correct_index": 1,
                "explanation": "Conflating OTC spot and exchange futures introduces basis, expiry, and liquidity-source errors.",
            }
        ],
        "flashcards": [
            {
                "front": "What are POC, VAH, and VAL in a Volume Profile?",
                "back": "Point of Control (price level with highest traded volume), Value Area High, and Value Area Low (boundaries capturing ~70% of session volume).",
            }
        ],
    },
]
