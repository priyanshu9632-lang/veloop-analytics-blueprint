'use strict';

const profile = window.profile;
const pages = {
  overview: ['Overview','◈','Executive overview','Explore the supplied simulation and see what VELOOP needs for production reporting.'],
  users: ['Users','◎','User analytics','Review simulated account-state distribution and proposed lifecycle metrics.'],
  engagement: ['Engagement','▥','Engagement','Review simulated feature events and task attempts.'],
  rewards: ['Rewards','✦','Rewards','Track entitlement issuance, credits, reversals and corrections once settlement data is available.'],
  wallet: ['Wallet','▤','Wallet','Reconcile immutable wallet movements by asset, operation and posting date.'],
  withdrawals: ['Withdrawals','⇅','Withdrawals','Follow requests through review, processing, settlement and reversal.'],
  referrals: ['Referrals','↗','Referrals','Review the proposed invitation, attribution, activation and conversion funnel.'],
  deliverables: ['Deliverables','▧','Project library','Download and review all 21 assignment deliverables.'],
};
const future = {
  users: ['Registrations','Daily active users','Returning users','Inactive users','Onboarding completion rate'],
  engagement: ['Feature adoption','Repeat usage','Task starts','Validated completion rate','Task failures'],
  rewards: ['Confirmed reward credits','Pending entitlements','Reversal and correction counts','Credited amount by feature and asset'],
  wallet: ['Ledger movements','Posted credit volume by asset','Redemption activity','Compensating reversals'],
  withdrawals: ['Request volume and method','Pending queue at selected cutoff','Processing time and completion rate','Rejections and reversals'],
  referrals: ['Invitations created','Attributed registrations','Qualifying activations','Verified conversions'],
};
const inputs = {
  rewards: 'Authoritative entitlement records and posted ledger movements are required.',
  wallet: 'A movement export with amount, direction, unit and posting time is required.',
  withdrawals: 'A request export and authoritative transition timeline are required.',
  referrals: 'Attribution claims and verified activation and conversion timestamps are required.',
};
const reports = [
  ['Executive summary','01-executive-summary.pdf'],
  ['Product data audit','02-product-data-audit.md'],
  ['Data coverage matrix','03-data-coverage-matrix.xlsx'],
  ['User analytics specification','04-user-analytics.md','04-user-analytics-spec.xlsx'],
  ['Earning and reward analytics','05-earning-and-rewards.md'],
  ['Wallet and withdrawal analytics','06-wallet-and-withdrawals.md'],
  ['Referral and engagement analytics','07-referral-engagement.md'],
  ['Event tracking plan','08-event-tracking-plan.xlsx'],
  ['Data dictionary','09-data-dictionary.xlsx'],
  ['Logical data model','10-logical-model.md','10-entity-relationship.svg'],
  ['KPI catalogue','11-kpi-catalogue.xlsx'],
  ['Simulated data profiling','12-simulated-data-profiling.xlsx','12-13-data-findings.md'],
  ['Data quality audit','13-data-quality-audit.xlsx','12-13-data-findings.md'],
  ['Dashboard blueprint','14-dashboard-blueprint.md','14-dashboard-specifications.xlsx'],
  ['Developer analytics handoff','15-engineering-handoff.md','15-developer-handoff.xlsx'],
  ['Data pipeline proposal','16-pipeline.md','16-pipeline.svg'],
  ['Privacy and governance','17-governance.md','metric-event-change-log.xlsx'],
  ['Analytics readiness scorecard','18-readiness-scorecard.xlsx'],
  ['Source and assumption register','19-assumption-verification-register.xlsx'],
  ['Implementation backlog','20-implementation-backlog.xlsx'],
  ['Final consolidated report','21-final-report.md'],
];
const byId = id => document.getElementById(id);
const number = new Intl.NumberFormat('en');
const datasetRows = Object.fromEntries(profile.datasets.map(([name, rows]) => [name, rows]));

function element(tag, value, className) {
  const node = document.createElement(tag);
  if (value) node.textContent = value;
  if (className) node.className = className;
  return node;
}

for (const [route, [label, icon]] of Object.entries(pages)) {
  const link = element('a');
  link.href = '#' + route;
  const symbol = element('span', icon);
  symbol.setAttribute('aria-hidden', 'true');
  link.append(symbol, label);
  byId('navigation').append(link);
}

function tile(label, value, note) {
  const section = element('article', '', 'tile');
  section.append(element('p', label), element('strong', number.format(value)), element('small', note));
  return section;
}

function panel(title, detail) {
  const section = element('article', '', 'panel');
  section.append(element('h2', title), element('p', detail));
  return section;
}

function chart(title, detail, values) {
  const section = panel(title, detail);
  const list = element('ul', '', 'chart');
  const maximum = Math.max(...values.map(([, count]) => count));
  for (const [label, count] of values) {
    const row = element('li');
    const heading = element('div');
    heading.append(element('span', label), element('strong', number.format(count)));
    const meter = element('meter');
    meter.max = maximum;
    meter.value = count;
    meter.setAttribute('aria-label', label);
    row.append(heading, meter);
    list.append(row);
  }
  section.append(list);
  return section;
}

function metrics(title, detail, names) {
  const section = panel(title, detail);
  const list = element('ul', '', 'metrics');
  for (const name of names) list.append(element('li', name));
  section.append(list);
  return section;
}

function renderReports() {
  const query = byId('search').value.trim().toLowerCase();
  const matches = reports.filter(report => report.some(value => value.toLowerCase().includes(query)));
  byId('report-list').replaceChildren();
  if (!matches.length) byId('report-list').append(element('p', 'No matching deliverables.'));
  for (const [title, ...files] of matches) {
    const card = element('article', '', 'report');
    card.append(element('h2', title));
    for (const file of files) {
      const name = file.replace(/^(?:\d+-)+/, '').replace(/\.[^.]+$/, '').replaceAll('-', ' ');
      const link = element('a', name + ' · ' + file.split('.').at(-1).toUpperCase());
      link.href = 'reports/' + file;
      if (file.endsWith('.md')) link.download = file;
      card.append(link);
    }
    byId('report-list').append(card);
  }
}

function render(focusTitle = false) {
  const hash = location.hash.slice(1);
  const page = Object.hasOwn(pages, hash) ? hash : 'overview';
  const [, , title, description] = pages[page];
  byId('title').textContent = title;
  byId('description').textContent = description;
  for (const link of byId('navigation').querySelectorAll('a')) {
    if (link.hash === '#' + page) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  byId('summary').replaceChildren();
  byId('panels').replaceChildren();
  byId('deliverables').hidden = page !== 'deliverables';
  if (page === 'overview') {
    byId('summary').append(
      tile('User rows', datasetRows['01_Users_1000'], 'Behavior workbook'),
      tile('Feature event rows', datasetRows['03_Feature_Events'], 'Base event sheet'),
      tile('Task attempt rows', datasetRows['05_Task_Activity'], 'Task activity sheet'),
      tile('Flagged checks', profile.issues, 'Across both workbooks')
    );
    byId('panels').append(
      chart('Feature events by month', 'Counts of supplied rows with valid Excel timestamps.', profile.charts.Overview),
      metrics('Production reporting coverage', 'Verify authoritative data feeds before publishing product metrics.', [
        'Users and engagement · simulated observations available',
        'Rewards and wallet · entitlement and ledger feeds required',
        'Withdrawals · request and settlement history required',
        'Referrals · attribution and conversion history required',
      ])
    );
  } else if (page === 'users') {
    byId('panels').append(
      chart('Account status', 'Simulated user rows in the behavior workbook.', profile.charts.Users),
      metrics('Lifecycle measures', 'Proposed dashboard cards and trends.', future.users)
    );
  } else if (page === 'engagement') {
    byId('panels').append(
      chart('Most-recorded features', 'Top eight features by simulated event row count.', profile.charts.Engagement),
      chart('Task attempt status', 'Observed simulated outcomes. Validation data is required for eligibility.', profile.charts.Tasks),
      metrics('Engagement measures', 'Proposed dashboard cards and trends.', future.engagement)
    );
  } else if (page === 'deliverables') {
    renderReports();
  } else {
    byId('panels').append(
      metrics('Proposed metrics', 'Production dashboard specification.', future[page]),
      panel('Data required', inputs[page])
    );
  }
  if (focusTitle) byId('title').focus({ preventScroll: true });
}

byId('search').addEventListener('input', renderReports);
window.addEventListener('hashchange', () => {
  render(true);
  window.scrollTo(0, 0);
});
render();
