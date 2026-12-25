export interface DualTimestamp {
  utc: string | null;
  local: string | null;
  timezone: string;
}

export interface MarketCard {
  symbol: string;
  name: string;
  market_type: string;
  requires: string;
  status: "OK" | "SETUP_REQUIRED" | "ERROR";
  latest_value: number | null;
  unit: string | null;
  timestamp: DualTimestamp | null;
  source: string;
  is_delayed: boolean;
}

export interface MacroIndicator {
  series_id: string;
  name: string;
  category: string;
  provider: string;
  source_name: string;
  source_url: string;
  unit: string;
  frequency: string;
  beginner_explanation: string;
  monetary_policy_effect: string;
  gold_effect: string;
  nas100_effect: string;
  status: string;
  current_value: number | null;
  previous_value: number | null;
  revised_previous_value: number | null;
  trend: string;
  publication_timestamp: DualTimestamp | null;
}

export interface CalendarRelease {
  event: string;
  country: string;
  institution: string;
  importance: "High" | "Medium" | "Low";
  importance_methodology: string;
  asset_relevance: string[];
  scheduled_time: DualTimestamp;
  publication_time: DualTimestamp;
  event_status: string;
  previous: number | null;
  consensus: number | null;
  actual: number | null;
  revision: number | null;
  has_revision: boolean;
  unit: string;
  source: string;
  source_url: string | null;
}

export interface ProviderStatus {
  id: string;
  provider_name: string;
  data_type: string;
  update_frequency: string;
  licensing_limitations: string;
  requires_api_key: boolean;
  env_var_name: string | null;
  is_configured: boolean;
  status: string;
  docs_url: string | null;
  checked_at_utc: string;
}

export interface AcademyModule {
  slug: string;
  title: string;
  instruments: string[];
  level_1_simple: string;
  level_2_professional: string;
  level_3_analyst_thinking: string;
  completed_by_user: boolean;
  hide_ai_exercise: {
    prompt: string;
    evidence_facts: string[];
    reference_ai_conclusion: string;
  };
  quiz: Array<{
    id: string;
    question: string;
    options: string[];
    correct_index: number;
    explanation: string;
  }>;
  flashcards: Array<{ front: string; back: string }>;
}

export interface JournalEntry {
  id: number;
  entry_date: DualTimestamp;
  instrument: string;
  market_conditions: string;
  macro_thesis: string;
  microstructure_thesis: string | null;
  expected_scenario: string;
  supporting_evidence: string[];
  contradictory_evidence: string[];
  user_probabilities: Record<string, number>;
  ai_probabilities: Record<string, number> | null;
  what_happened: string | null;
  what_i_learned: string | null;
}
