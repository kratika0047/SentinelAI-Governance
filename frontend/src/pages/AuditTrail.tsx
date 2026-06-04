import { useMemo } from 'react';
import { Table, Card, Typography } from 'antd';
import { useQuery } from '@tanstack/react-query';
import { fetchAuditTrail } from '../api/client';
import type { AuditEvent } from '../types';

const { Title } = Typography;

function AuditTrail() {
  const { data, isLoading } = useQuery(['audit-trail'], fetchAuditTrail, { staleTime: 30_000 });

  const columns = useMemo(
    () => [
      { title: 'Timestamp', dataIndex: 'timestamp', key: 'timestamp', width: 200 },
      { title: 'Agent ID', dataIndex: 'agent_id', key: 'agent_id', width: 150 },
      { title: 'Tool', dataIndex: 'tool_name', key: 'tool_name', width: 150 },
      { title: 'Decision', dataIndex: 'decision', key: 'decision', width: 120 },
      { title: 'Risk Score', dataIndex: 'risk_score', key: 'risk_score', width: 120 },
      { title: 'Reason', dataIndex: 'reason', key: 'reason' },
    ],
    []
  );

  return (
    <div>
      <Title level={2}>Audit Trail</Title>
      <Card>
        <Table<AuditEvent>
          dataSource={data?.events ?? []}
          columns={columns}
          loading={isLoading}
          rowKey="event_id"
          pagination={{ pageSize: 10 }}
        />
      </Card>
    </div>
  );
}

export default AuditTrail;
