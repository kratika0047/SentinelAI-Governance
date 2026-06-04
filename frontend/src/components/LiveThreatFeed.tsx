import { useEffect, useState } from 'react';
import useWebSocket from 'react-use-websocket';
import { Card, List, Typography, Tag } from 'antd';

const { Title } = Typography;

interface ThreatEvent {
  event_id: string;
  agent_id: string;
  tool_name: string;
  decision: string;
  risk_score: number;
  reason: string;
  timestamp: string;
}

function LiveThreatFeed() {
  const [events, setEvents] = useState<ThreatEvent[]>([]);
  const { lastMessage } = useWebSocket('ws://localhost:8000/ws/threats', {
    share: true,
    onOpen: () => console.log('Live threat feed connected'),
    onMessage: () => {},
    shouldReconnect: () => true,
  });

  useEffect(() => {
    if (!lastMessage?.data) return;
    try {
      const payload = JSON.parse(lastMessage.data) as ThreatEvent;
      setEvents((prev) => [payload, ...prev].slice(0, 6));
    } catch {
      // ignore malformed feed events
    }
  }, [lastMessage]);

  return (
    <Card title={<Title level={4}>Live Threat Feed</Title>}>
      <List
        dataSource={events}
        renderItem={(item) => (
          <List.Item>
            <List.Item.Meta
              title={
                <div>
                  <strong>{item.agent_id}</strong> <Tag color={item.decision === 'block' ? 'error' : 'warning'}>{item.decision}</Tag>
                </div>
              }
              description={
                <div>
                  <div>{item.tool_name} · {item.risk_score}/100</div>
                  <div>{item.reason}</div>
                  <div style={{ marginTop: 4, color: '#8a8a8a' }}>{item.timestamp}</div>
                </div>
              }
            />
          </List.Item>
        )}
      />
    </Card>
  );
}

export default LiveThreatFeed;
