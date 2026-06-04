import { Card, Progress, Statistic, Typography } from 'antd';

interface Props {
  summary: {
    blocked: number;
    allowed: number;
    flagged: number;
  };
}

function RiskSummaryCard({ summary }: Props) {
  const total = summary.blocked + summary.allowed + summary.flagged;

  return (
    <Card title="Risk Summary">
      <Statistic title="Blocked" value={summary.blocked} />
      <Statistic title="Allowed" value={summary.allowed} style={{ marginTop: 16 }} />
      <Statistic title="Flagged" value={summary.flagged} style={{ marginTop: 16 }} />
      <div style={{ marginTop: 24 }}>
        <Progress percent={Math.round((summary.blocked / Math.max(1, total)) * 100)} status="exception" />
      </div>
    </Card>
  );
}

export default RiskSummaryCard;
