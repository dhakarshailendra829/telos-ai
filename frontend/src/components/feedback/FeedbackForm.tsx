import { useState } from "react";
import { submitFeedback } from "../../lib/api";

interface Props {
  incidentId: number;
  onSubmitted?: () => void;
}

export default function FeedbackForm({ incidentId, onSubmitted }: Props) {
  const [correct, setCorrect] = useState<boolean | null>(null);
  const [correction, setCorrection] = useState("");
  const [comment, setComment] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async () => {
    if (correct === null) return;
    setSubmitting(true);
    try {
      await submitFeedback(incidentId, {
        was_diagnosis_correct: correct,
        corrected_root_cause: correct ? undefined : correction || undefined,
        comment: comment || undefined,
      });
      onSubmitted?.();
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="rounded-lg border border-slate-800 p-4 space-y-3">
      <h3 className="text-sm font-medium text-slate-300">Was this diagnosis correct?</h3>
      <div className="flex gap-2">
        <button
          onClick={() => setCorrect(true)}
          className={`text-xs px-3 py-1.5 rounded border ${correct === true ? "border-emerald-500 text-emerald-400" : "border-slate-700"}`}
        >
          Yes
        </button>
        <button
          onClick={() => setCorrect(false)}
          className={`text-xs px-3 py-1.5 rounded border ${correct === false ? "border-red-500 text-red-400" : "border-slate-700"}`}
        >
          No
        </button>
      </div>

      {correct === false && (
        <input
          value={correction}
          onChange={(e) => setCorrection(e.target.value)}
          placeholder="What was the actual root cause?"
          className="w-full text-sm bg-slate-900 border border-slate-700 rounded px-3 py-2"
        />
      )}

      <textarea
        value={comment}
        onChange={(e) => setComment(e.target.value)}
        placeholder="Additional notes (optional)"
        className="w-full text-sm bg-slate-900 border border-slate-700 rounded px-3 py-2"
        rows={2}
      />

      <button
        onClick={handleSubmit}
        disabled={correct === null || submitting}
        className="text-xs px-3 py-1.5 rounded bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50"
      >
        {submitting ? "Submitting..." : "Submit feedback"}
      </button>
    </div>
  );
}
