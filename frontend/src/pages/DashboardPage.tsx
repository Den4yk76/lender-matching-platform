import { Link } from "react-router-dom";
import { useApplications } from "../api/applications";
import {
  Plus,
  FileText,
  Loader2,
  AlertCircle,
  ArrowRight,
} from "lucide-react";
import type { Application } from "../types";

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    draft: "bg-slate-100 text-slate-700",
    processing: "bg-amber-100 text-amber-800",
    completed: "bg-emerald-100 text-emerald-800",
    error: "bg-red-100 text-red-800",
  };

  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${styles[status] ?? "bg-slate-100 text-slate-600"}`}
    >
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  );
}

function formatCurrency(value: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: 0,
    maximumFractionDigits: 0,
  }).format(value);
}

function formatDate(dateStr: string | null): string {
  if (!dateStr) return "--";
  return new Date(dateStr).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

function ApplicationRow({ app }: { app: Application }) {
  return (
    <Link
      to={`/applications/${app.id}`}
      className="flex items-center px-6 py-4 hover:bg-slate-50 transition-colors border-b border-slate-100 last:border-b-0"
    >
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-slate-900 truncate">
          {app.business_name}
        </p>
        <p className="text-sm text-slate-500 mt-0.5">
          {app.business_state}
          {app.business_industry_category
            ? ` -- ${app.business_industry_category.replace(/_/g, " ")}`
            : ""}
        </p>
      </div>
      <div className="w-32 text-right">
        <p className="text-sm font-medium text-slate-900">
          {formatCurrency(app.loan_amount)}
        </p>
      </div>
      <div className="w-28 text-center">
        <StatusBadge status={app.status} />
      </div>
      <div className="w-32 text-right">
        <p className="text-sm text-slate-500">{formatDate(app.created_at)}</p>
      </div>
      <div className="w-8 ml-4 text-slate-400">
        <ArrowRight className="h-4 w-4" />
      </div>
    </Link>
  );
}

export default function DashboardPage() {
  const { data: applications, isLoading, error } = useApplications();

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Applications</h1>
          <p className="text-sm text-slate-500 mt-1">
            Manage equipment financing applications and lender matching
          </p>
        </div>
        <Link
          to="/applications/new"
          className="inline-flex items-center gap-2 bg-blue-600 text-white px-4 py-2.5 rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors shadow-sm"
        >
          <Plus className="h-4 w-4" />
          New Application
        </Link>
      </div>

      {isLoading && (
        <div className="flex items-center justify-center py-20">
          <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
          <span className="ml-2 text-sm text-slate-500">
            Loading applications...
          </span>
        </div>
      )}

      {error && (
        <div className="flex items-center gap-3 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
          <AlertCircle className="h-5 w-5 flex-shrink-0" />
          <p className="text-sm">
            Failed to load applications. Make sure the backend is running.
          </p>
        </div>
      )}

      {!isLoading && !error && applications && applications.length === 0 && (
        <div className="text-center py-20 bg-white rounded-xl border border-slate-200">
          <FileText className="h-12 w-12 text-slate-300 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-slate-900 mb-1">
            No applications yet
          </h3>
          <p className="text-sm text-slate-500 mb-6">
            Create your first application to get started with lender matching.
          </p>
          <Link
            to="/applications/new"
            className="inline-flex items-center gap-2 bg-blue-600 text-white px-4 py-2.5 rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors"
          >
            <Plus className="h-4 w-4" />
            New Application
          </Link>
        </div>
      )}

      {!isLoading && !error && applications && applications.length > 0 && (
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm">
          <div className="flex items-center px-6 py-3 bg-slate-50 border-b border-slate-200 text-xs font-medium text-slate-500 uppercase tracking-wider">
            <div className="flex-1">Business</div>
            <div className="w-32 text-right">Loan Amount</div>
            <div className="w-28 text-center">Status</div>
            <div className="w-32 text-right">Created</div>
            <div className="w-8 ml-4" />
          </div>
          {applications.map((app) => (
            <ApplicationRow key={app.id} app={app} />
          ))}
        </div>
      )}
    </div>
  );
}
