import { useCallback, useEffect, useState } from 'react';
import {
  createRequest,
  getHealth,
  getRequests,
  submitDecision,
} from '../api/requestsApi.js';
import RequestCard from '../components/RequestCard.jsx';

const SAMPLE_REQUESTS = [
  "I'm Rahul from Sales. Please raise an invoice of Rs 4,500 for Acme Traders for the October consulting work.",
  'Urgent: I\'m Priya from IT, need to buy 10 laptops for the new team, total budget Rs 650,000.',
  'Refund the customer for the duplicate payment.',
];

export default function RequestDeskPage() {
  const [text, setText] = useState('');
  const [requests, setRequests] = useState([]);
  const [comments, setComments] = useState({});
  const [mode, setMode] = useState('Connecting to backend…');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [pendingDecision, setPendingDecision] = useState(null);

  const refreshRequests = useCallback(async () => {
    setRefreshing(true);
    try {
      setRequests(await getRequests());
      setError('');
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    getHealth()
      .then((health) => {
        if (!active) return;
        const model = health.mock_mode ? 'Mock mode (no Gemini key)' : `Gemini · ${health.model}`;
        setMode(`${model} · approval threshold ${health.approval_threshold.toLocaleString()}`);
      })
      .catch(() => {
        if (active) setMode('Backend not reachable');
      });
    refreshRequests();
    return () => { active = false; };
  }, [refreshRequests]);

  async function handleSubmit(event) {
    event.preventDefault();
    const requestText = text.trim();
    setError('');
    if (requestText.length < 5) {
      setError('Write at least a short sentence.');
      return;
    }

    setSubmitting(true);
    try {
      await createRequest(requestText);
      setText('');
      await refreshRequests();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleDecision(request, approved) {
    setError('');
    setPendingDecision(request.id);
    try {
      await submitDecision(request.id, {
        approved,
        comment: comments[request.id] || '',
      });
      setComments((current) => ({ ...current, [request.id]: '' }));
      await refreshRequests();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setPendingDecision(null);
    }
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div>
          <p className="eyebrow">AI BUSINESS AUTOMATION</p>
          <h1>Request Desk</h1>
        </div>
        <span className="connection-status" aria-live="polite">{mode}</span>
      </header>

      <main className="workspace">
        <section className="panel request-form-panel" aria-labelledby="new-request-heading">
          <div className="section-heading">
            <span className="section-index">01</span>
            <div>
              <h2 id="new-request-heading">New request</h2>
              <p>Describe the business task in plain words.</p>
            </div>
          </div>

          <form onSubmit={handleSubmit}>
            <label className="visually-hidden" htmlFor="request-text">Business request</label>
            <textarea
              id="request-text"
              value={text}
              onChange={(event) => setText(event.target.value)}
              placeholder="Describe a request in English or Hinglish…"
              rows={6}
            />
            <div className="samples" aria-label="Example requests">
              <span className="field-label">TRY AN EXAMPLE</span>
              {SAMPLE_REQUESTS.map((sample) => (
                <button className="sample-button" type="button" key={sample} onClick={() => setText(sample)}>
                  {sample}
                </button>
              ))}
            </div>
            <div className="form-actions">
              <button className="button primary-button" type="submit" disabled={submitting}>
                {submitting ? 'Processing…' : 'Submit request'}
                {!submitting && <span aria-hidden="true">↗</span>}
              </button>
              <button className="button secondary-button" type="button" onClick={refreshRequests} disabled={refreshing}>
                {refreshing ? 'Refreshing…' : 'Refresh'}
              </button>
            </div>
          </form>
          {error && <p className="error-message" role="alert">{error}</p>}
          <div className="privacy-note">Policy checks are deterministic. Requests above the approval threshold wait for a decision.</div>
        </section>

        <section className="requests-section" aria-labelledby="requests-heading">
          <div className="requests-heading-row">
            <div className="section-heading">
              <span className="section-index">02</span>
              <div>
                <h2 id="requests-heading">Requests</h2>
                <p>Track workflow progress and review pending approvals.</p>
              </div>
            </div>
            <span className="request-count">{requests.length} {requests.length === 1 ? 'request' : 'requests'}</span>
          </div>
          <div className="request-list" aria-live="polite">
            {requests.length > 0 ? requests.map((request) => (
              <RequestCard
                key={request.id}
                request={request}
                comment={comments[request.id] || ''}
                onCommentChange={(id, value) => setComments((current) => ({ ...current, [id]: value }))}
                onDecision={handleDecision}
                pending={pendingDecision === request.id}
              />
            )) : (
              <div className="empty-state">
                <span className="empty-icon" aria-hidden="true">↗</span>
                <h3>No requests yet</h3>
                <p>Submit a business request to see the agent workflow here.</p>
              </div>
            )}
          </div>
        </section>
      </main>
    </div>
  );
}