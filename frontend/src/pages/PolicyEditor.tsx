import { useState } from 'react';
import { Button, Card, Form, Input, Typography } from 'antd';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useMutation } from '@tanstack/react-query';
import MonacoEditor from '@monaco-editor/react';
import { updatePolicy } from '../api/client';

const { Title } = Typography;

const policySchema = z.object({
  agent_id: z.string().min(3),
  policy_body: z.string().min(20),
});

type PolicyForm = z.infer<typeof policySchema>;

function PolicyEditor() {
  const [policyBody, setPolicyBody] = useState(`{
  "allowed_tools": ["web_search", "read_file"],
  "max_calls_per_min": 60,
  "rule_set": [
    {"tool_name": "execute_code", "action": "deny"}
  ]
}`);

  const { register, handleSubmit } = useForm<PolicyForm>({
    resolver: zodResolver(policySchema),
    defaultValues: { agent_id: 'agent-007', policy_body: policyBody },
  });

  const mutation = useMutation(updatePolicy);

  const onSubmit = async (values: PolicyForm) => {
    let policyPayload = {};
    try {
      policyPayload = JSON.parse(policyBody);
    } catch (error) {
      return;
    }
    await mutation.mutateAsync({ agent_id: values.agent_id, policy_body: policyPayload });
  };

  return (
    <div>
      <Title level={2}>Policy Editor</Title>
      <Card>
        <Form layout="vertical" onFinish={handleSubmit(onSubmit)}>
          <Form.Item label="Agent ID">
            <Input {...register('agent_id')} />
          </Form.Item>
          <Form.Item label="Policy Payload">
            <MonacoEditor
              height="360"
              defaultLanguage="json"
              value={policyBody}
              onChange={(value) => setPolicyBody(value ?? '')}
              theme="vs-dark"
            />
            <Input.TextArea
              style={{ marginTop: 12, minHeight: 160 }}
              value={policyBody}
              onChange={(event) => setPolicyBody(event.target.value)}
            />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={mutation.isLoading}>
            Save Policy
          </Button>
        </Form>
      </Card>
    </div>
  );
}

export default PolicyEditor;
