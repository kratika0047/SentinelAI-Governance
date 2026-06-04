import React from 'react';
import { RouteObject } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import AuditTrail from './pages/AuditTrail';
import PolicyEditor from './pages/PolicyEditor';

const routes: RouteObject[] = [
  { path: '/', element: <Dashboard /> },
  { path: '/audit', element: <AuditTrail /> },
  { path: '/policy', element: <PolicyEditor /> },
];

export default routes;
