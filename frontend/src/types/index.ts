// --- Application ---

export interface Application {
  id: string;
  status: string;

  // Business
  business_name: string;
  business_industry: string | null;
  business_industry_category: string | null;
  business_state: string;
  years_in_business: number | null;
  annual_revenue: number | null;
  business_entity_type: string | null;
  num_trucks: number | null;
  is_startup: boolean;
  has_physical_location: boolean;

  // Guarantor
  guarantor_name: string | null;
  fico_score: number | null;
  fico_source: string | null;
  has_personal_guarantee: boolean;
  is_homeowner: boolean | null;
  is_us_citizen: boolean;
  years_at_residence: number | null;
  has_cdl: boolean;
  cdl_years: number | null;
  industry_experience_years: number | null;

  // Credit history
  has_bankruptcy: boolean;
  bankruptcy_discharge_years: number | null;
  has_tax_liens: boolean;
  has_judgements: boolean;
  has_foreclosures: boolean;
  has_repossessions: boolean;
  has_collections_recent: boolean;
  revolving_utilization_pct: number | null;
  revolving_debt_amount: number | null;
  unsecured_debt_amount: number | null;

  // Business credit
  paynet_score: number | null;
  has_comparable_credit: boolean;
  comparable_credit_amount: number | null;
  num_trade_lines: number | null;

  // Loan request
  loan_amount: number;
  loan_term_months: number | null;
  equipment_type: string | null;
  equipment_category: string | null;
  equipment_year: number | null;
  equipment_age_years: number | null;
  equipment_mileage: number | null;
  equipment_condition: string | null;
  is_private_party_sale: boolean;
  is_sale_leaseback: boolean;
  is_refinance: boolean;
  has_medical_license: boolean;
  medical_license_type: string | null;
  down_payment_pct: number | null;

  created_at: string | null;
  updated_at: string | null;
}

export interface ApplicationCreate {
  business_name: string;
  business_industry?: string | null;
  business_industry_category?: string | null;
  business_state: string;
  years_in_business?: number | null;
  annual_revenue?: number | null;
  business_entity_type?: string | null;
  num_trucks?: number | null;
  is_startup?: boolean;
  has_physical_location?: boolean;

  guarantor_name?: string | null;
  fico_score?: number | null;
  fico_source?: string | null;
  has_personal_guarantee?: boolean;
  is_homeowner?: boolean | null;
  is_us_citizen?: boolean;
  years_at_residence?: number | null;
  has_cdl?: boolean;
  cdl_years?: number | null;
  industry_experience_years?: number | null;

  has_bankruptcy?: boolean;
  bankruptcy_discharge_years?: number | null;
  has_tax_liens?: boolean;
  has_judgements?: boolean;
  has_foreclosures?: boolean;
  has_repossessions?: boolean;
  has_collections_recent?: boolean;
  revolving_utilization_pct?: number | null;
  revolving_debt_amount?: number | null;
  unsecured_debt_amount?: number | null;

  paynet_score?: number | null;
  has_comparable_credit?: boolean;
  comparable_credit_amount?: number | null;
  num_trade_lines?: number | null;

  loan_amount: number;
  loan_term_months?: number | null;
  equipment_type?: string | null;
  equipment_category?: string | null;
  equipment_year?: number | null;
  equipment_mileage?: number | null;
  equipment_condition?: string | null;
  is_private_party_sale?: boolean;
  is_sale_leaseback?: boolean;
  is_refinance?: boolean;
  has_medical_license?: boolean;
  medical_license_type?: string | null;
  down_payment_pct?: number | null;
}

// --- Lender ---

export interface TierCriteria {
  min_fico?: number | null;
  min_paynet?: number | null;
  min_tib_years?: number | null;
  min_loan_amount?: number | null;
  max_loan_amount?: number | null;
  min_term_months?: number | null;
  max_term_months?: number | null;
  max_collateral_age_years?: number | null;
  requires_homeownership?: boolean | null;
  requires_cdl?: boolean | null;
  min_revolving_available_pct?: number | null;
  min_annual_revenue?: number | null;
  min_down_payment_pct?: number | null;
  no_bankruptcy?: boolean | null;
  max_bankruptcy_years?: number | null;
  no_tax_liens?: boolean | null;
  no_judgements?: boolean | null;
  no_foreclosures?: boolean | null;
  no_repossessions?: boolean | null;
  no_collections_recent?: boolean | null;
  comparable_credit_pct?: number | null;
  min_num_trucks?: number | null;
  min_industry_experience_years?: number | null;
  requires_medical_license?: boolean | null;
  no_private_party_sale?: boolean | null;
  no_sale_leaseback?: boolean | null;
  no_refinance?: boolean | null;
  is_startup_eligible?: boolean | null;
  additional?: Record<string, unknown> | null;
  [key: string]: unknown;
}

export interface Tier {
  id: string;
  program_id: string;
  name: string;
  rank: number;
  criteria: TierCriteria;
  rate_info: Record<string, unknown> | null;
  is_active: boolean;
}

export interface TierCreate {
  name: string;
  rank: number;
  criteria: Record<string, unknown>;
  rate_info?: Record<string, unknown> | null;
  is_active?: boolean;
}

export interface Program {
  id: string;
  lender_id: string;
  name: string;
  slug: string;
  description: string | null;
  program_type: string;
  eligibility_criteria: Record<string, unknown> | null;
  priority: number;
  is_active: boolean;
  tiers: Tier[];
}

export interface ProgramCreate {
  name: string;
  slug: string;
  description?: string | null;
  program_type?: string;
  eligibility_criteria?: Record<string, unknown> | null;
  priority?: number;
  is_active?: boolean;
}

export interface Lender {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  is_active: boolean;
  excluded_states: string[] | null;
  excluded_industries: string[] | null;
  excluded_equipment: string[] | null;
  requires_us_citizen: boolean;
  programs: Program[];
  created_at: string | null;
  updated_at: string | null;
}

// --- Match ---

export interface MatchResultDetail {
  id: string;
  rule_type: string;
  rule_label: string;
  passed: boolean;
  is_hard_fail: boolean;
  expected_value: string | null;
  actual_value: string | null;
  message: string;
  score_contribution: number;
  sort_order: number;
}

export interface MatchResult {
  id: string;
  lender_id: string;
  lender_name: string;
  is_eligible: boolean;
  best_program_name: string | null;
  best_tier_name: string | null;
  fit_score: number;
  summary: string | null;
  details: MatchResultDetail[];
}

export interface MatchRun {
  id: string;
  application_id: string;
  status: string;
  started_at: string | null;
  completed_at: string | null;
  error_message: string | null;
  results: MatchResult[];
  created_at: string | null;
}

export interface MatchTriggerResponse {
  match_run_id: string;
  status: string;
  message: string;
}

// --- Dropdown Options ---

export const INDUSTRY_CATEGORIES = [
  { value: "construction", label: "Construction" },
  { value: "trucking", label: "Trucking" },
  { value: "medical", label: "Medical" },
  { value: "manufacturing", label: "Manufacturing" },
  { value: "restaurant", label: "Restaurant" },
  { value: "retail", label: "Retail" },
  { value: "agriculture", label: "Agriculture" },
  { value: "automotive_repair", label: "Automotive Repair" },
  { value: "commercial_cleaning", label: "Commercial Cleaning" },
  { value: "waste_management", label: "Waste Management" },
  { value: "landscaping", label: "Landscaping" },
  { value: "other", label: "Other" },
] as const;

export const EQUIPMENT_CATEGORIES = [
  { value: "class_8_truck", label: "Class 8 Truck" },
  { value: "trailer", label: "Trailer" },
  { value: "construction_heavy", label: "Construction - Heavy" },
  { value: "construction_medium", label: "Construction - Medium" },
  { value: "construction_light", label: "Construction - Light" },
  { value: "medium_duty_truck", label: "Medium Duty Truck" },
  { value: "light_duty_truck", label: "Light Duty Truck" },
  { value: "dump_truck", label: "Dump Truck" },
  { value: "medical", label: "Medical" },
  { value: "farm", label: "Farm" },
  { value: "office", label: "Office" },
  { value: "industrial_machinery", label: "Industrial Machinery" },
  { value: "machine_tools", label: "Machine Tools" },
  { value: "commercial_vehicle", label: "Commercial Vehicle" },
  { value: "other", label: "Other" },
] as const;

export const ENTITY_TYPES = [
  { value: "LLC", label: "LLC" },
  { value: "Corp", label: "Corporation" },
  { value: "Sole Prop", label: "Sole Proprietorship" },
  { value: "Partnership", label: "Partnership" },
] as const;

export const FICO_SOURCES = [
  { value: "equifax", label: "Equifax" },
  { value: "transunion", label: "TransUnion" },
  { value: "experian", label: "Experian" },
] as const;

export const EQUIPMENT_CONDITIONS = [
  { value: "new", label: "New" },
  { value: "used", label: "Used" },
  { value: "refurbished", label: "Refurbished" },
] as const;

export const MEDICAL_LICENSE_TYPES = [
  { value: "MD", label: "MD" },
  { value: "DO", label: "DO" },
  { value: "DMD", label: "DMD" },
  { value: "DDS", label: "DDS" },
  { value: "OD", label: "OD" },
  { value: "DPM", label: "DPM" },
  { value: "DVM", label: "DVM" },
  { value: "VMD", label: "VMD" },
] as const;

export const US_STATES = [
  "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA",
  "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD",
  "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ",
  "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC",
  "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY",
  "DC",
] as const;
