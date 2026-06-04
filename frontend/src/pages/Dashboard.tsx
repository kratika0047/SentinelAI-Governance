import { useMemo } from 'react';
import { Card, Col, Row, Statistic, Typography } from 'antd';
import { useQuery } from '@tanstack/react-query';
import { AreaChart, Area, ResponsiveContainer, Tooltip, CartesianGrid, XAxis, YAxis } from 'recharts';
import { fetchDashboardMetrics } from '../api/client';
import LiveThreatFeed from '../components/LiveThreatFeed';
import RiskSummaryCard from '../components/RiskSummaryCard';

const { Title } = Typography;

function Dashboard() {
  const { data } = useQuery(['dashboard-metrics'], fetchDashboardMetrics, { staleTime: 60_000 });

  const chartData = useMemo(
    () => data?.trends ?? [],
    [data]
  );

  return (
    <div>
      <Title level={2}>Dashboard</Title>
      <Row gutter={[24, 24]}>
        <Col span={8}>
          <Card>
            <Statistic title="Current Risk Score" value={data?.currentRisk ?? 24} suffix="/100" />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic title="Blocked Events" value={data?.blockedEvents ?? 12} />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic title="Injection Alerts" value={data?.injectionAlerts ?? 7} />
          </Card>
        </Col>
      </Row>

      <Row gutter={[24, 24]} style={{ marginTop: 24 }}>
        <Col span={16}>
          <Card title="Risk Trend">
            <ResponsiveContainer width="100%" height={320}>
              <AreaChart data={chartData} margin={{ top: 16, right: 24, left: 0, bottom: 0 }}>
                <defs>
                  <linearGradient id="riskGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ff4d4f" stopOpacity={0.8} />
                    <stop offset="95%" stopColor="#ff4d4f" stopOpacity={0.1} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" />
                <XAxis dataKey="timestamp" stroke="#8a8a8a" />
                <YAxis stroke="#8a8a8a" />
                <Tooltip contentStyle={{ backgroundColor: '#1f1f1f', borderColor: '#333' }} />
                <Area type="monotone" dataKey="riskScore" stroke="#ff4d4f" fillOpacity={1} fill="url(#riskGradient)" />
              </AreaChart>
            </ResponsiveContainer>
          </Card>
        </Col>
        <Col span={8}>
          <RiskSummaryCard summary={data?.summary ?? { blocked: 12, allowed: 58, flagged: 5 }} />
        </Col>
      </Row>

      <Row gutter={[24, 24]} style={{ marginTop: 24 }}>
        <Col span={24}>
          <LiveThreatFeed />
        </Col>
      </Row>
    </div>
  );
}

export default Dashboard;
