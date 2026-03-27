import { useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  useApplication,
  useApplicationMatches,
  useTriggerMatching,
  useDeleteApplication,
} from "../api/applications";
import {
  ArrowLeft,
  Loader2,
  AlertCircle,
  PlayCircle,
  CheckCircle2,
  XCircle,
  ChevronDown,
  ChevronUp,
  Trash2,
} from "lucide-react";
import type { MatchResult, MatchResultDetail, Application } from "../types";
import { useNavigate } from "react-router-dom";

function formatCurrency(value: number | null | undefined): string {
  if (value == null) return "--";
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(value);
}

function formatDate(dateStr: string | null | undefined): string {
  if (!dateStr) return "--";
  return new Date(dateStr).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    draft: "bg-slate-100 text-slate-700",
    processing: "bg-amber-100 text-amber-800",
    completed: "bg-emerald-100 text-emerald-800",
    error: "bg-red-100 text-red-800",
    pending: "bg-amber-100 text-amber-800",
    running: "bg-blue-100 text-blue-800",
  };
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${styles[status] ?? "bg-slate-100 text-slate-600"}`}
    >
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  );
}

function FitScoreBar({ score, eligible }: { score: number; eligible: boolean }) {
  let color: string;
  if (!eligible) {
    color = "bg-red-400";
  } else if (score >= 80) {
    color = "bg-emerald-500";
  } else if (score >= 60) {
    color = "bg-blue-500";
  } else if (score >= 40) {
    color = "bg-amber-500";
  } else {
    color = "bg-orange-500";
  }

  return (
    <div className="flex items-center gap-3">
      <div className="flex-1 h-2.5 bg-slate-100 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all duration-500 ${color}`}
          style={{ width: `${Math.max(score, 2)}%` }}
        />
      </div>
      <span className="text-sm font-semibold text-slate-700 w-10 text-right">
        {score}
      </span>
    </div>
  );
}

function RuleDetailRow({ detail }: { detail: MatchResultDetail }) {
  return (
    <tr
      className={
        detail.passed
          ? "bg-emerald-50/40"
          : detail.is_hard_fail
            ? "bg-red-50/60"
            : "bg-amber-50/40"
      }
    >
      <td className="px-3 py-2 text-center">
        {detail.passed ? (
          <CheckCircle2 className="h-4 w-4 text-emerald-600 inline" />
        ) : (
          <XCircle
            className={`h-4 w-4 inline ${detail.is_hard_fail ? "text-red-600" : "text-amber-600"}`}
          />
        )}
      </td>
      <td className="px-3 py-2 text-sm font-medium text-slate-800">
        {detail.rule_label}
        {detail.is_hard_fail && !detail.passed && (
          <span className="ml-1.5 text-[10px] font-semibold text-red-600 bg-red-100 px-1.5 py-0.5 rounded">
            HARD FAIL
          </span>
        )}
      </td>
      <td className="px-3 py-2 text-sm text-slate-600">
        {detail.expected_value ?? "--"}
      </td>
      <td className="px-3 py-2 text-sm text-slate-600">
        {detail.actual_value ?? "--"}
      </td>
      <td className="px-3 py-2 text-sm text-slate-500">{detail.message}</td>
    </tr>
  );
}

function MatchResultCard({ result }: { result: MatchResult }) {
  const [expanded, setExpanded] = useState(false);
  const sortedDetails = [...result.details].sort(
    (a, b) => a.sort_order - b.sort_order,
  );

  return (
    <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
      <div className="p-5">
        <div className="flex items-start justify-between mb-3">
          <div>
            <h3 className="text-base font-semibold text-slate-900">
              {result.lender_name}
            </h3>
            {result.best_program_name && (
              <p className="text-sm text-slate-500 mt-0.5">
                {result.best_program_name}
                {result.best_tier_name && ` / ${result.best_tier_name}`}
              </p>
            )}
          </div>
          <div>
            {result.is_eligible ? (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">
                <CheckCircle2 className="h-3.5 w-3.5" />
                Eligible
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold bg-red-100 text-red-800">
                <XCircle className="h-3.5 w-3.5" />
                Ineligible
              </span>
            )}
          </div>
        </div>

        <FitScoreBar score={result.fit_score} eligible={result.is_eligible} />

        {result.summary && (
          <p className="text-sm text-slate-600 mt-3">{result.summary}</p>
        )}

        {sortedDetails.length > 0 && (
          <button
            type="button"
            onClick={() => setExpanded((prev) => !prev)}
            className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-blue-600 hover:text-blue-800 transition-colors"
          >
            {expanded ? (
              <>
                Hide Details
                <ChevronUp className="h-4 w-4" />
              </>
            ) : (
              <>
                View Details ({sortedDetails.length} rules)
                <ChevronDown className="h-4 w-4" />
              </>
            )}
          </button>
        )}
      </div>

      {expanded && sortedDetails.length > 0 && (
        <div className="border-t border-slate-200 overflow-x-auto">
          <table className="w-full text-left">
            <thead>
              <tr className="bg-slate-50 text-xs font-medium text-slate-500 uppercase tracking-wider">
                <th className="px-3 py-2 w-10" />
                <th className="px-3 py-2">Rule</th>
                <th className="px-3 py-2">Expected</th>
                <th className="px-3 py-2">Actual</th>
                <th className="px-3 py-2">Message</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {sortedDetails.map((d) => (
                <RuleDetailRow key={d.id} detail={d} />
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

function SummaryField({
  label,
  value,
}: {
  label: string;
  value: React.ReactNode;
}) {
  if (value === null || value === undefined || value === "--") return null;
  return (
    <div>
      <dt className="text-xs text-slate-500 uppercase tracking-wide">
        {label}
      </dt>
      <dd className="text-sm font-medium text-slate-900 mt-0.5">
        {String(value)}
      </dd>
    </div>
  );
}

function ApplicationSummary({ app }: { app: Application }) {
  return (
    <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold text-slate-900">
          {app.business_name}
        </h2>
        <StatusBadge status={app.status} />
      </div>
      <dl className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
        <SummaryField label="State" value={app.business_state} />
        <SummaryField
          label="Industry"
          value={app.business_industry_category?.replace(/_/g, " ")}
        />
        <SummaryField
          label="Loan Amount"
          value={formatCurrency(app.loan_amount)}
        />
        <SummaryField label="FICO Score" value={app.fico_score} />
        <SummaryField
          label="Years in Business"
          value={app.years_in_business}
        />
        <SummaryField
          label="Annual Revenue"
          value={formatCurrency(app.annual_revenue)}
        />
        <SummaryField label="Equipment" value={app.equipment_type} />
        <SummaryField
          label="Equipment Category"
          value={app.equipment_category?.replace(/_/g, " ")}
        />
        <SummaryField
          label="Condition"
          value={app.equipment_condition}
        />
        <SummaryField label="Equipment Year" value={app.equipment_year} />
        <SummaryField
          label="Loan Term"
          value={
            app.loan_term_months != null
              ? `${app.loan_term_months} months`
              : null
          }
        />
        <SummaryField
          label="Down Payment"
          value={
            app.down_payment_pct != null ? `${app.down_payment_pct}%` : null
          }
        />
        <SummaryField label="Created" value={formatDate(app.created_at)} />
      </dl>
    </div>
  );
}

export default function ApplicationDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const {
    data: app,
    isLoading: appLoading,
    error: appError,
  } = useApplication(id);
  const {
    data: matchRuns,
    isLoading: matchLoading,
  } = useApplicationMatches(id);
  const triggerMatch = useTriggerMatching();
  const deleteApp = useDeleteApplication();

  const latestRun = matchRuns?.[0];
  const isMatchInProgress =
    latestRun?.status === "pending" || latestRun?.status === "running";

  const results = latestRun?.results ?? [];
  const sortedResults = [...results].sort(
    (a, b) => b.fit_score - a.fit_score,
  );

  const handleRunMatching = async () => {
    if (!id) return;
    await triggerMatch.mutateAsync(id);
  };

  const handleDelete = async () => {
    if (!id) return;
    if (!window.confirm("Are you sure you want to delete this application?"))
      return;
    await deleteApp.mutateAsync(id);
    navigate("/");
  };

  if (appLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
        <span className="ml-2 text-sm text-slate-500">
          Loading application...
        </span>
      </div>
    );
  }

  if (appError || !app) {
    return (
      <div className="flex flex-col items-center justify-center py-20">
        <AlertCircle className="h-10 w-10 text-red-400 mb-3" />
        <p className="text-slate-600">Application not found.</p>
        <Link
          to="/"
          className="mt-4 text-sm text-blue-600 hover:text-blue-800"
        >
          Back to Dashboard
        </Link>
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <Link
            to="/"
            className="p-2 rounded-lg hover:bg-slate-100 text-slate-500 transition-colors"
          >
            <ArrowLeft className="h-5 w-5" />
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">
              Application Detail
            </h1>
            <p className="text-sm text-slate-500 mt-0.5">
              ID: {app.id.slice(0, 8)}...
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleRunMatching}
            disabled={triggerMatch.isPending || isMatchInProgress}
            className="inline-flex items-center gap-2 bg-blue-600 text-white px-4 py-2.5 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors shadow-sm"
          >
            {triggerMatch.isPending || isMatchInProgress ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Running...
              </>
            ) : (
              <>
                <PlayCircle className="h-4 w-4" />
                {results.length > 0 ? "Re-run Matching" : "Run Matching"}
              </>
            )}
          </button>
          <button
            type="button"
            onClick={handleDelete}
            disabled={deleteApp.isPending}
            className="inline-flex items-center gap-1.5 px-3 py-2.5 rounded-lg text-sm font-medium text-red-600 hover:bg-red-50 disabled:opacity-50 transition-colors"
          >
            <Trash2 className="h-4 w-4" />
          </button>
        </div>
      </div>

      <ApplicationSummary app={app} />

      <div className="mt-8">
        <h2 className="text-lg font-semibold text-slate-900 mb-4">
          Match Results
          {latestRun && (
            <span className="ml-3">
              <StatusBadge status={latestRun.status} />
            </span>
          )}
        </h2>

        {matchLoading && (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="h-5 w-5 animate-spin text-blue-600" />
            <span className="ml-2 text-sm text-slate-500">
              Loading match results...
            </span>
          </div>
        )}

        {isMatchInProgress && (
          <div className="flex items-center gap-3 bg-blue-50 border border-blue-200 text-blue-700 px-4 py-3 rounded-lg mb-4">
            <Loader2 className="h-5 w-5 animate-spin flex-shrink-0" />
            <p className="text-sm">
              Matching is in progress. Results will appear automatically when
              complete.
            </p>
          </div>
        )}

        {!matchLoading && !isMatchInProgress && sortedResults.length === 0 && (
          <div className="text-center py-12 bg-white rounded-xl border border-slate-200">
            <PlayCircle className="h-10 w-10 text-slate-300 mx-auto mb-3" />
            <p className="text-sm text-slate-500">
              No match results yet. Click "Run Matching" to evaluate this
              application against all lenders.
            </p>
          </div>
        )}

        {sortedResults.length > 0 && (
          <div className="space-y-4">
            {sortedResults.map((result) => (
              <MatchResultCard key={result.id} result={result} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
