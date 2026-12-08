import WorkflowSteps from './WorkflowSteps.jsx';

const STATUS_LABELS = {
  awaiting_approval: 'Waiting for approval',
  completed: 'Completed',
  rejected: 'Rejected',
  invalid: 'Needs more details',
};

export default function RequestCard({ request, comment, onCommentChange, onDecision, pending }) {
  const extracted = request.extracted || {};
  const errors = request.errors || [];
  const amount = extracted.amount;
  const money = amount == null
    ? null
    : `${extracted.currency || ''} ${Number(amount).toLocaleString()}`.trim();

  return (
    <article className="request-card" data-status={request.status}>
      <div className="request-top">
        <div className="request-heading">
          <div className="request-title">{extracted.summary || request.raw_text}</div>
          <div className="request-meta">
            {extracted.request_type || 'Request'} · {extracted.requester || 'unknown requester'} ·{' '}
            {extracted.priority || 'normal'} priority{money ? ` · ${money}` : ''}
          </div>
        </div>
        <div className="status-badge">{STATUS_LABELS[request.status] || request.status}</div>
      </div>

      <WorkflowSteps request={request} />

      {errors.length > 0 && (
        <ul className="validation-errors">
          {errors.map((error, index) => <li key={`${error}-${index}`}>{error}</li>)}
        </ul>
      )}

      {request.result && (
        <div className="result-note">
          <strong>{request.result.ref}</strong>
          {request.result.notification ? ` — ${request.result.notification}` : ''}
        </div>
      )}

      {request.status === 'awaiting_approval' && (
        <div className="approval-controls">
          <input
            value={comment}
            onChange={(event) => onCommentChange(request.id, event.target.value)}
            placeholder="Comment (optional)"
            aria-label={`Approval comment for request ${request.id}`}
          />
          <button className="button approve-button" disabled={pending} onClick={() => onDecision(request, true)}>
            Approve
          </button>
          <button className="button reject-button" disabled={pending} onClick={() => onDecision(request, false)}>
            Reject
          </button>
        </div>
      )}

      <details className="activity">
        <summary>Activity (#{request.id})</summary>
        <ul>{(request.log || []).map((entry, index) => <li key={`${entry}-${index}`}>{entry}</li>)}</ul>
      </details>
    </article>
  );
}
