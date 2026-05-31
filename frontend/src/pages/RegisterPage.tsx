import React from 'react';
import AuthLayout from '../components/layout/AuthLayout';
import RegisterForm from '../components/auth/RegisterForm';

const RegisterPage: React.FC = () => (
  <AuthLayout title="Create your account" subtitle="Start turning photos and video into 3D models.">
    <RegisterForm />
  </AuthLayout>
);

export default RegisterPage;
