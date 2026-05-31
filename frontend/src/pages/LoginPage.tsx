import React from 'react';
import AuthLayout from '../components/layout/AuthLayout';
import LoginForm from '../components/auth/LoginForm';

const LoginPage: React.FC = () => (
  <AuthLayout title="Welcome back" subtitle="Sign in to continue to your projects.">
    <LoginForm />
  </AuthLayout>
);

export default LoginPage;
