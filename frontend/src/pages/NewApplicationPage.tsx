import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  useCreateApplication,
  useTriggerMatching,
} from "../api/applications";
import {
  ChevronLeft,
  ChevronRight,
  Check,
  Loader2,
  Building2,
  User,
  CreditCard,
  ClipboardList,
} from "lucide-react";
import type { ApplicationCreate } from "../types";
import {
  INDUSTRY_CATEGORIES,
  EQUIPMENT_CATEGORIES,
  ENTITY_TYPES,
  FICO_SOURCES,
  EQUIPMENT_CONDITIONS,
  MEDICAL_LICENSE_TYPES,
  US_STATES,
} from "../types";

// ─── Form field helpers ───

function TextField({
  label,
  name,
  value,
  onChange,
  type = "text",
  placeholder,
  required,
  min,
  max,
  step,
}: {
  label: string;
  name: string;
  value: string | number | null | undefined;
  onChange: (name: string, value: string | number | null) => void;
  type?: string;
  placeholder?: string;
  required?: boolean;
  min?: number;
  max?: number;
  step?: string;
}) {
  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 mb-1">
        {label}
        {required && <span className="text-red-500 ml-0.5">*</span>}
      </label>
      <input
        type={type}
        name={name}
        value={value ?? ""}
        onChange={(e) => {
          const raw = e.target.value;
          if (raw === "") {
            onChange(name, null);
          } else if (type === "number") {
            onChange(name, Number(raw));
          } else {
            onChange(name, raw);
          }
        }}
        placeholder={placeholder}
        required={required}
        min={min}
        max={max}
        step={step}
        className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
      />
    </div>
  );
}

function SelectField({
  label,
  name,
  value,
  onChange,
  options,
  required,
  placeholder = "Select...",
}: {
  label: string;
  name: string;
  value: string | null | undefined;
  onChange: (name: string, value: string | null) => void;
  options: readonly { value: string; label: string }[] | readonly string[];
  required?: boolean;
  placeholder?: string;
}) {
  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 mb-1">
        {label}
        {required && <span className="text-red-500 ml-0.5">*</span>}
      </label>
      <select
        name={name}
        value={value ?? ""}
        onChange={(e) => onChange(name, e.target.value || null)}
        required={required}
        className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
      >
        <option value="">{placeholder}</option>
        {options.map((opt) => {
          const val = typeof opt === "string" ? opt : opt.value;
          const lbl = typeof opt === "string" ? opt : opt.label;
          return (
            <option key={val} value={val}>
              {lbl}
            </option>
          );
        })}
      </select>
    </div>
  );
}

function ToggleField({
  label,
  name,
  value,
  onChange,
  description,
}: {
  label: string;
  name: string;
  value: boolean | null | undefined;
  onChange: (name: string, value: boolean) => void;
  description?: string;
}) {
  const checked = value === true;
  return (
    <div className="flex items-start gap-3">
      <button
        type="button"
        role="switch"
        aria-checked={checked}
        onClick={() => onChange(name, !checked)}
        className={`relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 ${
          checked ? "bg-blue-600" : "bg-slate-200"
        }`}
      >
        <span
          className={`pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0 transition-transform ${
            checked ? "translate-x-5" : "translate-x-0"
          }`}
        />
      </button>
      <div>
        <span className="text-sm font-medium text-slate-700">{label}</span>
        {description && (
          <p className="text-xs text-slate-500 mt-0.5">{description}</p>
        )}
      </div>
    </div>
  );
}

// ─── Step components ───

function StepBusinessInfo({
  form,
  onChange,
}: {
  form: FormState;
  onChange: (name: string, value: unknown) => void;
}) {
  const showTrucks = form.business_industry_category === "trucking";
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <TextField
          label="Business Name"
          name="business_name"
          value={form.business_name}
          onChange={onChange}
          required
          placeholder="Acme Trucking LLC"
        />
        <TextField
          label="Business Industry"
          name="business_industry"
          value={form.business_industry}
          onChange={onChange}
          placeholder="e.g. Long-haul freight"
        />
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <SelectField
          label="Industry Category"
          name="business_industry_category"
          value={form.business_industry_category}
          onChange={onChange}
          options={INDUSTRY_CATEGORIES}
        />
        <SelectField
          label="State"
          name="business_state"
          value={form.business_state}
          onChange={onChange}
          options={US_STATES.map((s) => ({ value: s, label: s }))}
          required
        />
      </div>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <TextField
          label="Years in Business"
          name="years_in_business"
          value={form.years_in_business}
          onChange={onChange}
          type="number"
          min={0}
          step="0.5"
        />
        <TextField
          label="Annual Revenue"
          name="annual_revenue"
          value={form.annual_revenue}
          onChange={onChange}
          type="number"
          min={0}
          placeholder="500000"
        />
        <SelectField
          label="Entity Type"
          name="business_entity_type"
          value={form.business_entity_type}
          onChange={onChange}
          options={ENTITY_TYPES}
        />
      </div>
      {showTrucks && (
        <TextField
          label="Number of Trucks"
          name="num_trucks"
          value={form.num_trucks}
          onChange={onChange}
          type="number"
          min={0}
        />
      )}
      <div className="flex gap-6">
        <ToggleField
          label="Startup"
          name="is_startup"
          value={form.is_startup}
          onChange={onChange}
          description="Business less than 2 years old"
        />
        <ToggleField
          label="Physical Location"
          name="has_physical_location"
          value={form.has_physical_location}
          onChange={onChange}
          description="Has a dedicated business location"
        />
      </div>
    </div>
  );
}

function StepGuarantorCredit({
  form,
  onChange,
}: {
  form: FormState;
  onChange: (name: string, value: unknown) => void;
}) {
  return (
    <div className="space-y-8">
      <div>
        <h3 className="text-base font-semibold text-slate-900 mb-4">
          Guarantor Information
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <TextField
            label="Guarantor Name"
            name="guarantor_name"
            value={form.guarantor_name}
            onChange={onChange}
            placeholder="John Smith"
          />
          <TextField
            label="FICO Score"
            name="fico_score"
            value={form.fico_score}
            onChange={onChange}
            type="number"
            min={300}
            max={850}
            placeholder="720"
          />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
          <SelectField
            label="FICO Source"
            name="fico_source"
            value={form.fico_source}
            onChange={onChange}
            options={FICO_SOURCES}
          />
          <TextField
            label="Years at Residence"
            name="years_at_residence"
            value={form.years_at_residence}
            onChange={onChange}
            type="number"
            min={0}
            step="0.5"
          />
          <TextField
            label="Industry Experience (years)"
            name="industry_experience_years"
            value={form.industry_experience_years}
            onChange={onChange}
            type="number"
            min={0}
            step="0.5"
          />
        </div>
        <div className="flex flex-wrap gap-6 mt-4">
          <ToggleField
            label="Personal Guarantee"
            name="has_personal_guarantee"
            value={form.has_personal_guarantee}
            onChange={onChange}
          />
          <ToggleField
            label="Homeowner"
            name="is_homeowner"
            value={form.is_homeowner}
            onChange={onChange}
          />
          <ToggleField
            label="US Citizen"
            name="is_us_citizen"
            value={form.is_us_citizen}
            onChange={onChange}
          />
          <ToggleField
            label="Has CDL"
            name="has_cdl"
            value={form.has_cdl}
            onChange={onChange}
          />
        </div>
        {form.has_cdl && (
          <div className="mt-4 max-w-xs">
            <TextField
              label="CDL Years"
              name="cdl_years"
              value={form.cdl_years}
              onChange={onChange}
              type="number"
              min={0}
            />
          </div>
        )}
      </div>

      <div>
        <h3 className="text-base font-semibold text-slate-900 mb-4">
          Credit History
        </h3>
        <div className="flex flex-wrap gap-x-6 gap-y-4">
          <ToggleField
            label="Bankruptcy"
            name="has_bankruptcy"
            value={form.has_bankruptcy}
            onChange={onChange}
          />
          <ToggleField
            label="Tax Liens"
            name="has_tax_liens"
            value={form.has_tax_liens}
            onChange={onChange}
          />
          <ToggleField
            label="Judgements"
            name="has_judgements"
            value={form.has_judgements}
            onChange={onChange}
          />
          <ToggleField
            label="Foreclosures"
            name="has_foreclosures"
            value={form.has_foreclosures}
            onChange={onChange}
          />
          <ToggleField
            label="Repossessions"
            name="has_repossessions"
            value={form.has_repossessions}
            onChange={onChange}
          />
          <ToggleField
            label="Recent Collections"
            name="has_collections_recent"
            value={form.has_collections_recent}
            onChange={onChange}
          />
        </div>
        {form.has_bankruptcy && (
          <div className="mt-4 max-w-xs">
            <TextField
              label="Bankruptcy Discharge Years"
              name="bankruptcy_discharge_years"
              value={form.bankruptcy_discharge_years}
              onChange={onChange}
              type="number"
              min={0}
            />
          </div>
        )}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
          <TextField
            label="Revolving Utilization %"
            name="revolving_utilization_pct"
            value={form.revolving_utilization_pct}
            onChange={onChange}
            type="number"
            min={0}
            max={100}
            placeholder="45"
          />
          <TextField
            label="PayNet Score"
            name="paynet_score"
            value={form.paynet_score}
            onChange={onChange}
            type="number"
            min={0}
            max={999}
          />
          <div className="flex flex-col gap-3 pt-6">
            <ToggleField
              label="Comparable Credit"
              name="has_comparable_credit"
              value={form.has_comparable_credit}
              onChange={onChange}
            />
          </div>
        </div>
        {form.has_comparable_credit && (
          <div className="mt-4 max-w-xs">
            <TextField
              label="Comparable Credit Amount"
              name="comparable_credit_amount"
              value={form.comparable_credit_amount}
              onChange={onChange}
              type="number"
              min={0}
            />
          </div>
        )}
      </div>
    </div>
  );
}

function StepLoanEquipment({
  form,
  onChange,
}: {
  form: FormState;
  onChange: (name: string, value: unknown) => void;
}) {
  const showMileage =
    form.equipment_condition === "used" ||
    form.equipment_condition === "refurbished";
  const showMedical =
    form.business_industry_category === "medical" || form.has_medical_license;

  return (
    <div className="space-y-8">
      <div>
        <h3 className="text-base font-semibold text-slate-900 mb-4">
          Loan Details
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <TextField
            label="Loan Amount"
            name="loan_amount"
            value={form.loan_amount}
            onChange={onChange}
            type="number"
            min={1}
            required
            placeholder="150000"
          />
          <TextField
            label="Loan Term (months)"
            name="loan_term_months"
            value={form.loan_term_months}
            onChange={onChange}
            type="number"
            min={1}
            max={120}
            placeholder="60"
          />
          <TextField
            label="Down Payment %"
            name="down_payment_pct"
            value={form.down_payment_pct}
            onChange={onChange}
            type="number"
            min={0}
            max={100}
            step="0.5"
          />
        </div>
      </div>

      <div>
        <h3 className="text-base font-semibold text-slate-900 mb-4">
          Equipment Details
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <TextField
            label="Equipment Type"
            name="equipment_type"
            value={form.equipment_type}
            onChange={onChange}
            placeholder="e.g. Peterbilt 579"
          />
          <SelectField
            label="Equipment Category"
            name="equipment_category"
            value={form.equipment_category}
            onChange={onChange}
            options={EQUIPMENT_CATEGORIES}
          />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
          <TextField
            label="Equipment Year"
            name="equipment_year"
            value={form.equipment_year}
            onChange={onChange}
            type="number"
            min={1980}
            max={2027}
            placeholder="2024"
          />
          <SelectField
            label="Condition"
            name="equipment_condition"
            value={form.equipment_condition}
            onChange={onChange}
            options={EQUIPMENT_CONDITIONS}
          />
          {showMileage && (
            <TextField
              label="Mileage"
              name="equipment_mileage"
              value={form.equipment_mileage}
              onChange={onChange}
              type="number"
              min={0}
              placeholder="50000"
            />
          )}
        </div>
      </div>

      <div>
        <h3 className="text-base font-semibold text-slate-900 mb-4">
          Transaction Type
        </h3>
        <div className="flex flex-wrap gap-6">
          <ToggleField
            label="Private Party Sale"
            name="is_private_party_sale"
            value={form.is_private_party_sale}
            onChange={onChange}
          />
          <ToggleField
            label="Sale-Leaseback"
            name="is_sale_leaseback"
            value={form.is_sale_leaseback}
            onChange={onChange}
          />
          <ToggleField
            label="Refinance"
            name="is_refinance"
            value={form.is_refinance}
            onChange={onChange}
          />
        </div>
      </div>

      <div>
        <h3 className="text-base font-semibold text-slate-900 mb-4">
          Medical License
        </h3>
        <ToggleField
          label="Has Medical License"
          name="has_medical_license"
          value={form.has_medical_license}
          onChange={onChange}
        />
        {showMedical && form.has_medical_license && (
          <div className="mt-4 max-w-xs">
            <SelectField
              label="License Type"
              name="medical_license_type"
              value={form.medical_license_type}
              onChange={onChange}
              options={MEDICAL_LICENSE_TYPES}
            />
          </div>
        )}
      </div>
    </div>
  );
}

function SummaryRow({
  label,
  value,
}: {
  label: string;
  value: React.ReactNode;
}) {
  if (value === null || value === undefined || value === "") return null;
  return (
    <div className="flex justify-between py-2 border-b border-slate-100">
      <span className="text-sm text-slate-500">{label}</span>
      <span className="text-sm font-medium text-slate-900">{String(value)}</span>
    </div>
  );
}

function formatCurrency(value: number | null | undefined): string {
  if (value == null) return "--";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(value);
}

function StepReview({ form }: { form: FormState }) {
  return (
    <div className="space-y-6">
      <div className="bg-slate-50 rounded-lg p-5">
        <h3 className="text-sm font-semibold text-slate-900 uppercase tracking-wider mb-3">
          Business Information
        </h3>
        <SummaryRow label="Business Name" value={form.business_name} />
        <SummaryRow label="Industry" value={form.business_industry} />
        <SummaryRow
          label="Industry Category"
          value={form.business_industry_category?.replace(/_/g, " ")}
        />
        <SummaryRow label="State" value={form.business_state} />
        <SummaryRow label="Years in Business" value={form.years_in_business} />
        <SummaryRow
          label="Annual Revenue"
          value={formatCurrency(form.annual_revenue)}
        />
        <SummaryRow label="Entity Type" value={form.business_entity_type} />
        {form.num_trucks != null && (
          <SummaryRow label="Number of Trucks" value={form.num_trucks} />
        )}
        <SummaryRow
          label="Startup"
          value={form.is_startup ? "Yes" : "No"}
        />
        <SummaryRow
          label="Physical Location"
          value={form.has_physical_location ? "Yes" : "No"}
        />
      </div>

      <div className="bg-slate-50 rounded-lg p-5">
        <h3 className="text-sm font-semibold text-slate-900 uppercase tracking-wider mb-3">
          Guarantor & Credit
        </h3>
        <SummaryRow label="Guarantor Name" value={form.guarantor_name} />
        <SummaryRow label="FICO Score" value={form.fico_score} />
        <SummaryRow label="FICO Source" value={form.fico_source} />
        <SummaryRow
          label="Personal Guarantee"
          value={form.has_personal_guarantee ? "Yes" : "No"}
        />
        <SummaryRow
          label="Homeowner"
          value={
            form.is_homeowner == null
              ? null
              : form.is_homeowner
                ? "Yes"
                : "No"
          }
        />
        <SummaryRow
          label="US Citizen"
          value={form.is_us_citizen ? "Yes" : "No"}
        />
        <SummaryRow
          label="Has CDL"
          value={form.has_cdl ? "Yes" : "No"}
        />
        {form.has_cdl && (
          <SummaryRow label="CDL Years" value={form.cdl_years} />
        )}
        <SummaryRow
          label="Industry Experience"
          value={
            form.industry_experience_years != null
              ? `${form.industry_experience_years} years`
              : null
          }
        />
        <SummaryRow
          label="Bankruptcy"
          value={form.has_bankruptcy ? "Yes" : "No"}
        />
        {form.has_bankruptcy && (
          <SummaryRow
            label="Bankruptcy Discharge Years"
            value={form.bankruptcy_discharge_years}
          />
        )}
        <SummaryRow
          label="Tax Liens"
          value={form.has_tax_liens ? "Yes" : "No"}
        />
        <SummaryRow
          label="Judgements"
          value={form.has_judgements ? "Yes" : "No"}
        />
        <SummaryRow
          label="Revolving Utilization"
          value={
            form.revolving_utilization_pct != null
              ? `${form.revolving_utilization_pct}%`
              : null
          }
        />
        <SummaryRow label="PayNet Score" value={form.paynet_score} />
        <SummaryRow
          label="Comparable Credit"
          value={form.has_comparable_credit ? "Yes" : "No"}
        />
        {form.has_comparable_credit && (
          <SummaryRow
            label="Comparable Credit Amount"
            value={formatCurrency(form.comparable_credit_amount)}
          />
        )}
      </div>

      <div className="bg-slate-50 rounded-lg p-5">
        <h3 className="text-sm font-semibold text-slate-900 uppercase tracking-wider mb-3">
          Loan & Equipment
        </h3>
        <SummaryRow
          label="Loan Amount"
          value={formatCurrency(form.loan_amount)}
        />
        <SummaryRow
          label="Loan Term"
          value={
            form.loan_term_months != null
              ? `${form.loan_term_months} months`
              : null
          }
        />
        <SummaryRow
          label="Down Payment"
          value={
            form.down_payment_pct != null ? `${form.down_payment_pct}%` : null
          }
        />
        <SummaryRow label="Equipment Type" value={form.equipment_type} />
        <SummaryRow
          label="Equipment Category"
          value={form.equipment_category?.replace(/_/g, " ")}
        />
        <SummaryRow label="Equipment Year" value={form.equipment_year} />
        <SummaryRow label="Condition" value={form.equipment_condition} />
        {form.equipment_mileage != null && (
          <SummaryRow
            label="Mileage"
            value={form.equipment_mileage.toLocaleString()}
          />
        )}
        <SummaryRow
          label="Private Party Sale"
          value={form.is_private_party_sale ? "Yes" : "No"}
        />
        <SummaryRow
          label="Sale-Leaseback"
          value={form.is_sale_leaseback ? "Yes" : "No"}
        />
        <SummaryRow
          label="Refinance"
          value={form.is_refinance ? "Yes" : "No"}
        />
        {form.has_medical_license && (
          <>
            <SummaryRow label="Medical License" value="Yes" />
            <SummaryRow
              label="License Type"
              value={form.medical_license_type}
            />
          </>
        )}
      </div>
    </div>
  );
}

// ─── Step indicator ───

const STEPS = [
  { label: "Business Info", icon: Building2 },
  { label: "Guarantor & Credit", icon: User },
  { label: "Loan & Equipment", icon: CreditCard },
  { label: "Review & Submit", icon: ClipboardList },
] as const;

function StepIndicator({ current }: { current: number }) {
  return (
    <div className="flex items-center justify-center mb-8">
      {STEPS.map((step, idx) => {
        const Icon = step.icon;
        const isActive = idx === current;
        const isComplete = idx < current;
        return (
          <div key={step.label} className="flex items-center">
            <div className="flex flex-col items-center">
              <div
                className={`flex items-center justify-center h-10 w-10 rounded-full border-2 transition-colors ${
                  isComplete
                    ? "bg-blue-600 border-blue-600 text-white"
                    : isActive
                      ? "border-blue-600 text-blue-600 bg-blue-50"
                      : "border-slate-300 text-slate-400 bg-white"
                }`}
              >
                {isComplete ? (
                  <Check className="h-5 w-5" />
                ) : (
                  <Icon className="h-5 w-5" />
                )}
              </div>
              <span
                className={`text-xs mt-1.5 font-medium ${
                  isActive
                    ? "text-blue-600"
                    : isComplete
                      ? "text-slate-700"
                      : "text-slate-400"
                }`}
              >
                {step.label}
              </span>
            </div>
            {idx < STEPS.length - 1 && (
              <div
                className={`w-16 sm:w-24 h-0.5 mx-2 mt-[-18px] ${
                  idx < current ? "bg-blue-600" : "bg-slate-200"
                }`}
              />
            )}
          </div>
        );
      })}
    </div>
  );
}

// ─── Default form state ───

type FormState = {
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
  has_bankruptcy: boolean;
  bankruptcy_discharge_years: number | null;
  has_tax_liens: boolean;
  has_judgements: boolean;
  has_foreclosures: boolean;
  has_repossessions: boolean;
  has_collections_recent: boolean;
  revolving_utilization_pct: number | null;
  paynet_score: number | null;
  has_comparable_credit: boolean;
  comparable_credit_amount: number | null;
  loan_amount: number | null;
  loan_term_months: number | null;
  equipment_type: string | null;
  equipment_category: string | null;
  equipment_year: number | null;
  equipment_mileage: number | null;
  equipment_condition: string | null;
  is_private_party_sale: boolean;
  is_sale_leaseback: boolean;
  is_refinance: boolean;
  has_medical_license: boolean;
  medical_license_type: string | null;
  down_payment_pct: number | null;
};

const DEFAULT_FORM: FormState = {
  business_name: "",
  business_industry: null,
  business_industry_category: null,
  business_state: "",
  years_in_business: null,
  annual_revenue: null,
  business_entity_type: null,
  num_trucks: null,
  is_startup: false,
  has_physical_location: true,
  guarantor_name: null,
  fico_score: null,
  fico_source: "equifax",
  has_personal_guarantee: true,
  is_homeowner: null,
  is_us_citizen: true,
  years_at_residence: null,
  has_cdl: false,
  cdl_years: null,
  industry_experience_years: null,
  has_bankruptcy: false,
  bankruptcy_discharge_years: null,
  has_tax_liens: false,
  has_judgements: false,
  has_foreclosures: false,
  has_repossessions: false,
  has_collections_recent: false,
  revolving_utilization_pct: null,
  paynet_score: null,
  has_comparable_credit: false,
  comparable_credit_amount: null,
  loan_amount: null,
  loan_term_months: null,
  equipment_type: null,
  equipment_category: null,
  equipment_year: null,
  equipment_mileage: null,
  equipment_condition: null,
  is_private_party_sale: false,
  is_sale_leaseback: false,
  is_refinance: false,
  has_medical_license: false,
  medical_license_type: null,
  down_payment_pct: null,
};

// ─── Main component ───

export default function NewApplicationPage() {
  const navigate = useNavigate();
  const [step, setStep] = useState(0);
  const [form, setForm] = useState<FormState>(DEFAULT_FORM);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const createApp = useCreateApplication();
  const triggerMatch = useTriggerMatching();

  const onChange = (name: string, value: unknown) => {
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const canProceed = (): boolean => {
    if (step === 0) {
      return form.business_name.trim() !== "" && form.business_state !== "";
    }
    if (step === 2) {
      return form.loan_amount != null && form.loan_amount > 0;
    }
    return true;
  };

  const handleSubmit = async () => {
    setSubmitError(null);
    try {
      const payload: ApplicationCreate = {
        ...form,
        business_name: form.business_name.trim(),
        loan_amount: form.loan_amount!,
      };
      const app = await createApp.mutateAsync(payload);
      await triggerMatch.mutateAsync(app.id);
      navigate(`/applications/${app.id}`);
    } catch (err: unknown) {
      const message =
        err instanceof Error ? err.message : "Submission failed. Please try again.";
      setSubmitError(message);
    }
  };

  const isSubmitting = createApp.isPending || triggerMatch.isPending;

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold text-slate-900 mb-2">
        New Application
      </h1>
      <p className="text-sm text-slate-500 mb-8">
        Fill in the details below to find the best lender match.
      </p>

      <StepIndicator current={step} />

      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
        {step === 0 && <StepBusinessInfo form={form} onChange={onChange} />}
        {step === 1 && <StepGuarantorCredit form={form} onChange={onChange} />}
        {step === 2 && <StepLoanEquipment form={form} onChange={onChange} />}
        {step === 3 && <StepReview form={form} />}

        {submitError && (
          <div className="mt-4 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
            {submitError}
          </div>
        )}

        <div className="flex items-center justify-between mt-8 pt-6 border-t border-slate-200">
          <button
            type="button"
            onClick={() => setStep((s) => s - 1)}
            disabled={step === 0}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-lg text-sm font-medium text-slate-600 hover:bg-slate-100 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
          >
            <ChevronLeft className="h-4 w-4" />
            Back
          </button>

          {step < 3 ? (
            <button
              type="button"
              onClick={() => setStep((s) => s + 1)}
              disabled={!canProceed()}
              className="inline-flex items-center gap-1.5 bg-blue-600 text-white px-5 py-2.5 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              Next
              <ChevronRight className="h-4 w-4" />
            </button>
          ) : (
            <button
              type="button"
              onClick={handleSubmit}
              disabled={isSubmitting}
              className="inline-flex items-center gap-2 bg-blue-600 text-white px-6 py-2.5 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {isSubmitting ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Submitting...
                </>
              ) : (
                <>
                  Submit & Match
                  <Check className="h-4 w-4" />
                </>
              )}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
