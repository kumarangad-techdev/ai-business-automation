import { requestJson } from '../../../shared/api/httpClient.js';

export const getHealth = () => requestJson('/api/v1/health');
export const getRequests = () => requestJson('/api/v1/requests');

export const createRequest = (text) => requestJson('/api/v1/requests', {
  method: 'POST',
  body: JSON.stringify({ text }),
});

export const submitDecision = (requestId, decision) => requestJson(
  `/api/v1/requests/${requestId}/decision`,
  { method: 'POST', body: JSON.stringify(decision) },
);
