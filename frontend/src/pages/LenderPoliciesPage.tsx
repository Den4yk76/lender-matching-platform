import { useState } from "react";
import {
  useLenders,
  useUpdateLender,
  useCreateProgram,
  useUpdateProgram,
  useCreateTier,
  useUpdateTier,
  useDeleteTier,
} from "../api/lenders";
import {
  Loader2,
  AlertCircle,
  ChevronDown,
  ChevronRight,
  Plus,
  Pencil,
  Trash2,
  Check,
  X,
  Building2,
  Shield,
} from "lucide-react";
import type { Lender, Program, Tier } from "../types";

// ─── Tags ───

function TagList({
  items,
  color = "blue",
}: {
  items: string[];
  color?: "blue" | "red" | "amber";
}) {
  if (items.length === 0) return <span className="text-sm text-slate-400">None</span>;
  const colorStyles = {
    blue: "bg-blue-50 text-blue-700 border-blue-200",
    red: "bg-red-50 text-red-700 border-red-200",
    amber: "bg-amber-50 text-amber-700 border-amber-200",
  };
  return (
    <div className="flex flex-wrap gap-1.5">
      {items.map((item) => (
        <span
          key={item}
          className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium border ${colorStyles[color]}`}
        >
          {item}
        </span>
      ))}
    </div>
  );
}

// ─── Criteria Editor ───

function CriteriaEditor({
  criteria,
  onSave,
  onCancel,
}: {
  criteria: Record<string, unknown>;
  onSave: (updated: Record<string, unknown>) => void;
  onCancel: () => void;
}) {
  const [text, setText] = useState(JSON.stringify(criteria, null, 2));
  const [parseError, setParseError] = useState<string | null>(null);

  const handleSave = () => {
    try {
      const parsed = JSON.parse(text);
      setParseError(null);
      onSave(parsed);
    } catch {
      setParseError("Invalid JSON");
    }
  };

  return (
    <div className="space-y-2">
      <textarea
        value={text}
        onChange={(e) => {
          setText(e.target.value);
          setParseError(null);
        }}
        rows={Math.min(text.split("\n").length + 2, 20)}
        className="w-full rounded-lg border border-slate-300 bg-slate-50 px-3 py-2 text-xs font-mono text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
      />
      {parseError && (
        <p className="text-xs text-red-600">{parseError}</p>
      )}
      <div className="flex gap-2">
        <button
          type="button"
          onClick={handleSave}
          className="inline-flex items-center gap-1 px-3 py-1.5 rounded-md text-xs font-medium bg-blue-600 text-white hover:bg-blue-700 transition-colors"
        >
          <Check className="h-3 w-3" />
          Save
        </button>
        <button
          type="button"
          onClick={onCancel}
          className="inline-flex items-center gap-1 px-3 py-1.5 rounded-md text-xs font-medium text-slate-600 bg-slate-100 hover:bg-slate-200 transition-colors"
        >
          <X className="h-3 w-3" />
          Cancel
        </button>
      </div>
    </div>
  );
}

// ─── Tier Row ───

function TierRow({
  tier,
  programId,
}: {
  tier: Tier;
  programId: string;
}) {
  const [editing, setEditing] = useState(false);
  const updateTier = useUpdateTier();
  const deleteTier = useDeleteTier();

  // Filter out null/undefined criteria for display
  const activeCriteria = Object.entries(tier.criteria).filter(
    ([, v]) => v !== null && v !== undefined,
  );

  const handleSaveCriteria = (updated: Record<string, unknown>) => {
    updateTier.mutate(
      { id: tier.id, data: { criteria: updated } },
      { onSuccess: () => setEditing(false) },
    );
  };

  const handleDelete = () => {
    if (!window.confirm(`Delete tier "${tier.name}"?`)) return;
    deleteTier.mutate(tier.id);
  };

  // Suppress unused variable warning
  void programId;

  return (
    <div className="border border-slate-200 rounded-lg p-4 bg-white">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <span
            className={`inline-flex items-center justify-center h-6 w-6 rounded text-xs font-bold ${
              tier.is_active
                ? "bg-blue-100 text-blue-700"
                : "bg-slate-100 text-slate-500"
            }`}
          >
            {tier.rank}
          </span>
          <span className="text-sm font-semibold text-slate-900">
            {tier.name}
          </span>
          {!tier.is_active && (
            <span className="text-xs text-slate-400">(inactive)</span>
          )}
        </div>
        <div className="flex items-center gap-1">
          <button
            type="button"
            onClick={() => setEditing(!editing)}
            className="p-1.5 rounded text-slate-400 hover:text-blue-600 hover:bg-blue-50 transition-colors"
            title="Edit criteria"
          >
            <Pencil className="h-3.5 w-3.5" />
          </button>
          <button
            type="button"
            onClick={handleDelete}
            disabled={deleteTier.isPending}
            className="p-1.5 rounded text-slate-400 hover:text-red-600 hover:bg-red-50 transition-colors disabled:opacity-50"
            title="Delete tier"
          >
            <Trash2 className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>

      {editing ? (
        <CriteriaEditor
          criteria={tier.criteria}
          onSave={handleSaveCriteria}
          onCancel={() => setEditing(false)}
        />
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-x-4 gap-y-1.5">
          {activeCriteria.map(([key, val]) => (
            <div key={key} className="text-xs">
              <span className="text-slate-500">
                {key.replace(/_/g, " ")}:
              </span>{" "}
              <span className="text-slate-800 font-medium">
                {typeof val === "object" ? JSON.stringify(val) : String(val)}
              </span>
            </div>
          ))}
          {activeCriteria.length === 0 && (
            <span className="text-xs text-slate-400 col-span-full">
              No criteria defined
            </span>
          )}
        </div>
      )}

      {tier.rate_info &&
        Object.keys(tier.rate_info).length > 0 && (
          <div className="mt-2 pt-2 border-t border-slate-100">
            <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">
              Rate Info
            </span>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-x-4 gap-y-1 mt-1">
              {Object.entries(tier.rate_info).map(([key, val]) => (
                <div key={key} className="text-xs">
                  <span className="text-slate-500">
                    {key.replace(/_/g, " ")}:
                  </span>{" "}
                  <span className="text-slate-800 font-medium">
                    {String(val)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
    </div>
  );
}

// ─── Add Tier Form ───

function AddTierForm({
  programId,
  onClose,
}: {
  programId: string;
  onClose: () => void;
}) {
  const [name, setName] = useState("");
  const [rank, setRank] = useState(1);
  const [criteriaText, setCriteriaText] = useState("{}");
  const [parseError, setParseError] = useState<string | null>(null);
  const createTier = useCreateTier();

  const handleSubmit = () => {
    try {
      const criteria = JSON.parse(criteriaText);
      setParseError(null);
      createTier.mutate(
        { programId, data: { name, rank, criteria } },
        { onSuccess: () => onClose() },
      );
    } catch {
      setParseError("Invalid JSON");
    }
  };

  return (
    <div className="border border-blue-200 bg-blue-50/30 rounded-lg p-4 space-y-3">
      <h4 className="text-sm font-semibold text-slate-800">Add New Tier</h4>
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">
            Name
          </label>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-2.5 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Tier A"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">
            Rank
          </label>
          <input
            type="number"
            value={rank}
            onChange={(e) => setRank(Number(e.target.value))}
            min={1}
            className="w-full rounded-md border border-slate-300 px-2.5 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>
      <div>
        <label className="block text-xs font-medium text-slate-600 mb-1">
          Criteria (JSON)
        </label>
        <textarea
          value={criteriaText}
          onChange={(e) => {
            setCriteriaText(e.target.value);
            setParseError(null);
          }}
          rows={4}
          className="w-full rounded-md border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-mono focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        {parseError && (
          <p className="text-xs text-red-600 mt-1">{parseError}</p>
        )}
      </div>
      <div className="flex gap-2">
        <button
          type="button"
          onClick={handleSubmit}
          disabled={!name || createTier.isPending}
          className="inline-flex items-center gap-1 px-3 py-1.5 rounded-md text-xs font-medium bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50 transition-colors"
        >
          {createTier.isPending ? (
            <Loader2 className="h-3 w-3 animate-spin" />
          ) : (
            <Check className="h-3 w-3" />
          )}
          Create Tier
        </button>
        <button
          type="button"
          onClick={onClose}
          className="px-3 py-1.5 rounded-md text-xs font-medium text-slate-600 bg-slate-100 hover:bg-slate-200 transition-colors"
        >
          Cancel
        </button>
      </div>
    </div>
  );
}

// ─── Program Accordion ───

function ProgramAccordion({ program }: { program: Program }) {
  const [expanded, setExpanded] = useState(false);
  const [addingTier, setAddingTier] = useState(false);
  const updateProgram = useUpdateProgram();

  const sortedTiers = [...program.tiers].sort((a, b) => a.rank - b.rank);

  const toggleActive = () => {
    updateProgram.mutate({
      id: program.id,
      data: { is_active: !program.is_active },
    });
  };

  return (
    <div className="border border-slate-200 rounded-lg overflow-hidden">
      <button
        type="button"
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between px-4 py-3 bg-slate-50 hover:bg-slate-100 transition-colors text-left"
      >
        <div className="flex items-center gap-2">
          {expanded ? (
            <ChevronDown className="h-4 w-4 text-slate-400" />
          ) : (
            <ChevronRight className="h-4 w-4 text-slate-400" />
          )}
          <span className="text-sm font-semibold text-slate-900">
            {program.name}
          </span>
          <span className="text-xs text-slate-500">
            ({program.program_type})
          </span>
          {!program.is_active && (
            <span className="text-xs bg-slate-200 text-slate-600 px-1.5 py-0.5 rounded">
              inactive
            </span>
          )}
          <span className="text-xs text-slate-400">
            {sortedTiers.length} tier{sortedTiers.length !== 1 ? "s" : ""}
          </span>
        </div>
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            toggleActive();
          }}
          className={`text-xs px-2.5 py-1 rounded-full font-medium transition-colors ${
            program.is_active
              ? "bg-emerald-100 text-emerald-700 hover:bg-emerald-200"
              : "bg-slate-200 text-slate-600 hover:bg-slate-300"
          }`}
        >
          {program.is_active ? "Active" : "Inactive"}
        </button>
      </button>

      {expanded && (
        <div className="p-4 space-y-3">
          {program.description && (
            <p className="text-sm text-slate-600">{program.description}</p>
          )}

          {program.eligibility_criteria &&
            Object.keys(program.eligibility_criteria).length > 0 && (
              <div className="bg-slate-50 rounded-md p-3">
                <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                  Eligibility Criteria
                </span>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-x-4 gap-y-1 mt-2">
                  {Object.entries(program.eligibility_criteria).map(
                    ([key, val]) => (
                      <div key={key} className="text-xs">
                        <span className="text-slate-500">
                          {key.replace(/_/g, " ")}:
                        </span>{" "}
                        <span className="text-slate-800 font-medium">
                          {typeof val === "object"
                            ? JSON.stringify(val)
                            : String(val)}
                        </span>
                      </div>
                    ),
                  )}
                </div>
              </div>
            )}

          <div className="space-y-2">
            {sortedTiers.map((tier) => (
              <TierRow key={tier.id} tier={tier} programId={program.id} />
            ))}
          </div>

          {addingTier ? (
            <AddTierForm
              programId={program.id}
              onClose={() => setAddingTier(false)}
            />
          ) : (
            <button
              type="button"
              onClick={() => setAddingTier(true)}
              className="inline-flex items-center gap-1.5 text-xs font-medium text-blue-600 hover:text-blue-800 transition-colors"
            >
              <Plus className="h-3.5 w-3.5" />
              Add Tier
            </button>
          )}
        </div>
      )}
    </div>
  );
}

// ─── Add Program Form ───

function AddProgramForm({
  lenderId,
  onClose,
}: {
  lenderId: string;
  onClose: () => void;
}) {
  const [name, setName] = useState("");
  const [slug, setSlug] = useState("");
  const [description, setDescription] = useState("");
  const [programType, setProgramType] = useState("standard");
  const createProgram = useCreateProgram();

  const handleSubmit = () => {
    createProgram.mutate(
      {
        lenderId,
        data: {
          name,
          slug: slug || name.toLowerCase().replace(/\s+/g, "-"),
          description: description || undefined,
          program_type: programType,
        },
      },
      { onSuccess: () => onClose() },
    );
  };

  return (
    <div className="border border-blue-200 bg-blue-50/30 rounded-lg p-4 space-y-3">
      <h4 className="text-sm font-semibold text-slate-800">Add New Program</h4>
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">
            Name
          </label>
          <input
            value={name}
            onChange={(e) => {
              setName(e.target.value);
              if (!slug) {
                setSlug(
                  e.target.value.toLowerCase().replace(/\s+/g, "-"),
                );
              }
            }}
            className="w-full rounded-md border border-slate-300 px-2.5 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Program Name"
          />
        </div>
        <div>
          <label className="block text-xs font-medium text-slate-600 mb-1">
            Slug
          </label>
          <input
            value={slug}
            onChange={(e) => setSlug(e.target.value)}
            className="w-full rounded-md border border-slate-300 px-2.5 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="program-name"
          />
        </div>
      </div>
      <div>
        <label className="block text-xs font-medium text-slate-600 mb-1">
          Type
        </label>
        <select
          value={programType}
          onChange={(e) => setProgramType(e.target.value)}
          className="w-full rounded-md border border-slate-300 px-2.5 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="standard">Standard</option>
          <option value="startup">Startup</option>
          <option value="medical">Medical</option>
          <option value="trucking">Trucking</option>
          <option value="construction">Construction</option>
        </select>
      </div>
      <div>
        <label className="block text-xs font-medium text-slate-600 mb-1">
          Description
        </label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          rows={2}
          className="w-full rounded-md border border-slate-300 px-2.5 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Optional description..."
        />
      </div>
      <div className="flex gap-2">
        <button
          type="button"
          onClick={handleSubmit}
          disabled={!name || createProgram.isPending}
          className="inline-flex items-center gap-1 px-3 py-1.5 rounded-md text-xs font-medium bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50 transition-colors"
        >
          {createProgram.isPending ? (
            <Loader2 className="h-3 w-3 animate-spin" />
          ) : (
            <Check className="h-3 w-3" />
          )}
          Create Program
        </button>
        <button
          type="button"
          onClick={onClose}
          className="px-3 py-1.5 rounded-md text-xs font-medium text-slate-600 bg-slate-100 hover:bg-slate-200 transition-colors"
        >
          Cancel
        </button>
      </div>
    </div>
  );
}

// ─── Lender Detail Panel ───

function LenderDetail({ lender }: { lender: Lender }) {
  const [addingProgram, setAddingProgram] = useState(false);
  const updateLender = useUpdateLender();

  const toggleActive = () => {
    updateLender.mutate({
      id: lender.id,
      data: { is_active: !lender.is_active },
    });
  };

  const sortedPrograms = [...lender.programs].sort(
    (a, b) => a.priority - b.priority,
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
        <div className="flex items-start justify-between">
          <div>
            <h2 className="text-xl font-bold text-slate-900">{lender.name}</h2>
            {lender.description && (
              <p className="text-sm text-slate-500 mt-1">
                {lender.description}
              </p>
            )}
          </div>
          <button
            type="button"
            onClick={toggleActive}
            disabled={updateLender.isPending}
            className={`px-3 py-1.5 rounded-full text-xs font-semibold transition-colors ${
              lender.is_active
                ? "bg-emerald-100 text-emerald-700 hover:bg-emerald-200"
                : "bg-slate-200 text-slate-600 hover:bg-slate-300"
            }`}
          >
            {lender.is_active ? "Active" : "Inactive"}
          </button>
        </div>
      </div>

      {/* Global Restrictions */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
        <div className="flex items-center gap-2 mb-4">
          <Shield className="h-5 w-5 text-slate-500" />
          <h3 className="text-base font-semibold text-slate-900">
            Global Restrictions
          </h3>
        </div>

        <div className="space-y-3">
          <div>
            <span className="text-xs font-medium text-slate-500 uppercase tracking-wide">
              Excluded States
            </span>
            <div className="mt-1">
              <TagList items={lender.excluded_states ?? []} color="red" />
            </div>
          </div>
          <div>
            <span className="text-xs font-medium text-slate-500 uppercase tracking-wide">
              Excluded Industries
            </span>
            <div className="mt-1">
              <TagList items={lender.excluded_industries ?? []} color="amber" />
            </div>
          </div>
          <div>
            <span className="text-xs font-medium text-slate-500 uppercase tracking-wide">
              Excluded Equipment
            </span>
            <div className="mt-1">
              <TagList items={lender.excluded_equipment ?? []} color="amber" />
            </div>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <span className="text-slate-500">Requires US Citizen:</span>
            <span
              className={`font-medium ${lender.requires_us_citizen ? "text-amber-700" : "text-slate-700"}`}
            >
              {lender.requires_us_citizen ? "Yes" : "No"}
            </span>
          </div>
        </div>
      </div>

      {/* Programs */}
      <div>
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-base font-semibold text-slate-900">
            Programs ({sortedPrograms.length})
          </h3>
          {!addingProgram && (
            <button
              type="button"
              onClick={() => setAddingProgram(true)}
              className="inline-flex items-center gap-1.5 text-sm font-medium text-blue-600 hover:text-blue-800 transition-colors"
            >
              <Plus className="h-4 w-4" />
              Add Program
            </button>
          )}
        </div>

        <div className="space-y-3">
          {addingProgram && (
            <AddProgramForm
              lenderId={lender.id}
              onClose={() => setAddingProgram(false)}
            />
          )}
          {sortedPrograms.map((program) => (
            <ProgramAccordion key={program.id} program={program} />
          ))}
          {sortedPrograms.length === 0 && !addingProgram && (
            <div className="text-center py-8 text-sm text-slate-400">
              No programs configured for this lender.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ─── Main Page ───

export default function LenderPoliciesPage() {
  const { data: lenders, isLoading, error } = useLenders();
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const selectedLender = lenders?.find((l) => l.id === selectedId);

  // Auto-select first lender if none selected
  if (!selectedId && lenders && lenders.length > 0) {
    setSelectedId(lenders[0].id);
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
        <span className="ml-2 text-sm text-slate-500">
          Loading lenders...
        </span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex items-center gap-3 bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg">
        <AlertCircle className="h-5 w-5 flex-shrink-0" />
        <p className="text-sm">
          Failed to load lenders. Make sure the backend is running.
        </p>
      </div>
    );
  }

  if (!lenders || lenders.length === 0) {
    return (
      <div className="text-center py-20">
        <Building2 className="h-12 w-12 text-slate-300 mx-auto mb-4" />
        <h3 className="text-lg font-medium text-slate-900 mb-1">
          No lenders configured
        </h3>
        <p className="text-sm text-slate-500">
          Run the seed script to populate lender data.
        </p>
      </div>
    );
  }

  return (
    <div>
      <h1 className="text-2xl font-bold text-slate-900 mb-6">
        Lender Policies
      </h1>

      <div className="flex gap-6">
        {/* Sidebar */}
        <div className="w-64 flex-shrink-0">
          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-sm sticky top-24">
            <div className="px-4 py-3 bg-slate-50 border-b border-slate-200">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Lenders ({lenders.length})
              </span>
            </div>
            <nav className="max-h-[calc(100vh-12rem)] overflow-y-auto">
              {lenders.map((lender) => (
                <button
                  key={lender.id}
                  type="button"
                  onClick={() => setSelectedId(lender.id)}
                  className={`w-full text-left px-4 py-3 border-b border-slate-100 last:border-b-0 transition-colors ${
                    lender.id === selectedId
                      ? "bg-blue-50 border-l-2 border-l-blue-600"
                      : "hover:bg-slate-50"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span
                      className={`text-sm font-medium ${
                        lender.id === selectedId
                          ? "text-blue-700"
                          : "text-slate-900"
                      }`}
                    >
                      {lender.name}
                    </span>
                    {lender.is_active ? (
                      <span className="h-2 w-2 rounded-full bg-emerald-500" />
                    ) : (
                      <span className="h-2 w-2 rounded-full bg-slate-300" />
                    )}
                  </div>
                  <span className="text-xs text-slate-500">
                    {lender.programs.length} program
                    {lender.programs.length !== 1 ? "s" : ""}
                  </span>
                </button>
              ))}
            </nav>
          </div>
        </div>

        {/* Detail Panel */}
        <div className="flex-1 min-w-0">
          {selectedLender ? (
            <LenderDetail lender={selectedLender} />
          ) : (
            <div className="text-center py-20 text-sm text-slate-500">
              Select a lender from the sidebar.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
