import { Routes, Route, Navigate, Link } from 'react-router-dom';
import { Layout, Menu, theme } from 'antd';
import { ShieldAlert, Database, FileText, Terminal } from 'lucide-react';
import Dashboard from './pages/Dashboard';
import AuditTrail from './pages/AuditTrail';
import PolicyEditor from './pages/PolicyEditor';
import './App.css';

const { Header, Content, Sider } = Layout;

const items = [
  { key: 'dashboard', icon: <ShieldAlert size={18} />, label: <Link to="/">Dashboard</Link> },
  { key: 'audit', icon: <Database size={18} />, label: <Link to="/audit">Audit Trail</Link> },
  { key: 'policy', icon: <FileText size={18} />, label: <Link to="/policy">Policy Editor</Link> },
];

function App() {
  const { token } = theme.useToken();

  return (
    <Layout style={{ minHeight: '100vh', background: token.colorBgBase }}>
      <Sider theme="dark" width={240}>
        <div className="logo">AgentShield</div>
        <Menu theme="dark" mode="inline" defaultSelectedKeys={['dashboard']} items={items} />
      </Sider>
      <Layout>
        <Header style={{ padding: '0 24px', background: token.colorBgElevated }}>
          <div className="header-title">Security in the Agentic Future</div>
        </Header>
        <Content style={{ margin: '24px 24px 0' }}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/audit" element={<AuditTrail />} />
            <Route path="/policy" element={<PolicyEditor />} />
            <Route path="*" element={<Navigate replace to="/" />} />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  );
}

export default App;
