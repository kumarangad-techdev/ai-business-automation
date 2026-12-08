export default function WorkflowSteps({ request }) {
  const { status, needs_approval: needsApproval } = request;
  let validation = 'done';
  let approval = 'skip';
  let execution = 'done';

  if (status === 'invalid') {
    validation = 'fail';
    execution = 'skip';
  } else if (status === 'awaiting_approval') {
    approval = 'now';
    execution = 'skip';
  } else if (status === 'rejected') {
    approval = 'fail';
    execution = 'skip';
  } else if (needsApproval) {
    approval = 'done';
  }

  const steps = [
    ['Extract', 'done'],
    ['Validate', validation],
    ['Approve', approval],
    ['Execute', execution],
  ];

  return (
    <div className="steps" aria-label="Request workflow">
      {steps.map(([label, state]) => (
        <div className={`step ${state}`} key={label}>{label}</div>
      ))}
    </div>
  );
}
