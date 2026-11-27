import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { Card, CardContent } from '@/components/ui/Card';
import { Modal } from '@/components/ui/Modal';
import {
  validateEmail,
  validatePassword,
  validateFullName,
  validatePasswordConfirmation,
} from '@/utils/validators';
import { useAuth } from '@/context/AuthContext';
import { warmUpBackend } from '@/services/api';
import {
  Flame,
  Eye,
  EyeOff,
  Mail,
  Lock,
  User,
  ArrowRight,
  AlertCircle,
  Info,
  FileText,
} from 'lucide-react';

export function SignupPage() {
  const navigate = useNavigate();
  const { signup, isAuthenticated } = useAuth();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [agreeTerms, setAgreeTerms] = useState(false);

  // Show/hide password toggles
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  // Validation errors
  const [nameError, setNameError] = useState<string | undefined>();
  const [emailError, setEmailError] = useState<string | undefined>();
  const [passwordError, setPasswordError] = useState<string | undefined>();
  const [confirmError, setConfirmError] = useState<string | undefined>();
  const [termsError, setTermsError] = useState<string | undefined>();

  // Submission & service feedback
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isWakingUp, setIsWakingUp] = useState(false);
  const [serviceMessage, setServiceMessage] = useState<{
    type: 'error' | 'info';
    text: string;
  } | null>(null);

  // Terms and conditions modal
  const [isTermsModalOpen, setIsTermsModalOpen] = useState(false);

  useEffect(() => {
    void warmUpBackend();
  }, []);

  useEffect(() => {
    if (!isSubmitting) {
      setIsWakingUp(false);
      return;
    }
    const timer = window.setTimeout(() => setIsWakingUp(true), 3500);
    return () => window.clearTimeout(timer);
  }, [isSubmitting]);

  useEffect(() => {
    if (isAuthenticated) {
      navigate('/dashboard', { replace: true });
    }
  }, [isAuthenticated, navigate]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setServiceMessage(null);

    // Validate all fields
    const nameVal = validateFullName(fullName);
    const emailVal = validateEmail(email);
    const passVal = validatePassword(password);
    const confVal = validatePasswordConfirmation(password, confirmPassword);
    const termsValid = agreeTerms;

    setNameError(nameVal.error);
    setEmailError(emailVal.error);
    setPasswordError(passVal.error);
    setConfirmError(confVal.error);
    setTermsError(termsValid ? undefined : 'You must accept the campus terms to register.');

    if (!nameVal.isValid || !emailVal.isValid || !passVal.isValid || !confVal.isValid || !termsValid) {
      return;
    }

    setIsSubmitting(true);

    try {
      const result = await signup({
        fullName,
        email,
        password,
      });

      if (result.success) {
        navigate('/dashboard', { replace: true });
      } else {
        setServiceMessage({
          type: result.statusCode === 503 ? 'info' : 'error',
          text: result.message || 'Registration failed. Please verify your details.',
        });
      }
    } catch {
      setServiceMessage({
        type: 'error',
        text: 'An unexpected network error occurred while contacting the registration service.',
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-canvas flex flex-col justify-center py-12 px-4 sm:px-6 lg:px-8 selection:bg-brand-100 selection:text-brand-900">
      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        {/* Logo and Brand Title */}
        <div className="flex flex-col items-center text-center">
          <Link to="/" className="flex items-center gap-2 mb-4 group">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-500 text-white shadow-sm ring-2 ring-brand-500/20 group-hover:bg-brand-600 transition-colors">
              <Flame className="w-5 h-5 fill-current" />
            </div>
            <span className="text-xl font-bold tracking-tight text-slate-900">
              Canteen<span className="text-brand-500">AI</span>
            </span>
          </Link>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Create an account
          </h1>
          <p className="mt-1 text-xs text-slate-500">
            Register your campus canteen administrator profile
          </p>
        </div>

        {/* Card Form */}
        <div className="mt-6">
          <Card className="shadow-lg border-slate-200/90">
            <CardContent className="p-6 sm:p-8">
              {/* Cold-start wake-up feedback while request is in flight */}
              {isWakingUp && (
                <div
                  className="mb-5 p-3.5 rounded-lg border text-xs flex items-start gap-2.5 bg-amber-50/80 border-amber-200/80 text-amber-900"
                  role="status"
                >
                  <Info className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                  <div>
                    <p className="font-semibold">Waking up backend server...</p>
                    <p className="mt-0.5 leading-relaxed">
                      The server was asleep due to inactivity. Cold starts can take 30–50 seconds—please keep this tab open.
                    </p>
                  </div>
                </div>
              )}

              {/* Service Feedback Notice */}
              {serviceMessage && (
                <div
                  className={`mb-5 p-3.5 rounded-lg border text-xs flex items-start gap-2.5 ${
                    serviceMessage.type === 'info'
                      ? 'bg-amber-50/80 border-amber-200/80 text-amber-900'
                      : 'bg-red-50/80 border-red-200/80 text-red-900'
                  }`}
                  role="alert"
                >
                  {serviceMessage.type === 'info' ? (
                    <Info className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                  ) : (
                    <AlertCircle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
                  )}
                  <div>
                    <p className="font-semibold">Backend Connection Notice</p>
                    <p className="mt-0.5 leading-relaxed">{serviceMessage.text}</p>
                  </div>
                </div>
              )}

              <form onSubmit={handleSubmit} className="space-y-4" noValidate>
                {/* Full Name */}
                <Input
                  label="Full Name"
                  type="text"
                  required
                  placeholder="Prof. Rajesh Sharma"
                  value={fullName}
                  onChange={(e) => {
                    setFullName(e.target.value);
                    if (nameError) setNameError(undefined);
                  }}
                  error={nameError}
                  leftElement={<User className="w-4 h-4 text-slate-400" />}
                  autoComplete="name"
                />

                {/* Email Address */}
                <Input
                  label="Campus Email"
                  type="email"
                  required
                  placeholder="r.sharma@anurag.edu.in"
                  value={email}
                  onChange={(e) => {
                    setEmail(e.target.value);
                    if (emailError) setEmailError(undefined);
                  }}
                  error={emailError}
                  leftElement={<Mail className="w-4 h-4 text-slate-400" />}
                  autoComplete="email"
                />

                {/* Password */}
                <Input
                  label="Password"
                  type={showPassword ? 'text' : 'password'}
                  required
                  placeholder="Minimum 8 characters"
                  value={password}
                  onChange={(e) => {
                    setPassword(e.target.value);
                    if (passwordError) setPasswordError(undefined);
                  }}
                  error={passwordError}
                  leftElement={<Lock className="w-4 h-4 text-slate-400" />}
                  rightElement={
                    <button
                      type="button"
                      onClick={() => setShowPassword(!showPassword)}
                      className="text-slate-400 hover:text-slate-600 focus:outline-none"
                      aria-label={showPassword ? 'Hide password' : 'Show password'}
                    >
                      {showPassword ? (
                        <EyeOff className="w-4 h-4" />
                      ) : (
                        <Eye className="w-4 h-4" />
                      )}
                    </button>
                  }
                  autoComplete="new-password"
                />

                {/* Confirm Password */}
                <Input
                  label="Confirm Password"
                  type={showConfirmPassword ? 'text' : 'password'}
                  required
                  placeholder="Re-enter password"
                  value={confirmPassword}
                  onChange={(e) => {
                    setConfirmPassword(e.target.value);
                    if (confirmError) setConfirmError(undefined);
                  }}
                  error={confirmError}
                  leftElement={<Lock className="w-4 h-4 text-slate-400" />}
                  rightElement={
                    <button
                      type="button"
                      onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                      className="text-slate-400 hover:text-slate-600 focus:outline-none"
                      aria-label={showConfirmPassword ? 'Hide password' : 'Show password'}
                    >
                      {showConfirmPassword ? (
                        <EyeOff className="w-4 h-4" />
                      ) : (
                        <Eye className="w-4 h-4" />
                      )}
                    </button>
                  }
                  autoComplete="new-password"
                />

                {/* Terms and Conditions Checkbox */}
                <div className="pt-1">
                  <label className="flex items-start gap-2.5 cursor-pointer text-xs select-none">
                    <input
                      type="checkbox"
                      checked={agreeTerms}
                      onChange={(e) => {
                        setAgreeTerms(e.target.checked);
                        if (termsError) setTermsError(undefined);
                      }}
                      className="w-4 h-4 mt-0.5 rounded text-brand-600 border-slate-300 focus:ring-brand-500 cursor-pointer shrink-0"
                    />
                    <span className="text-slate-600 leading-normal">
                      I agree to the{' '}
                      <button
                        type="button"
                        onClick={(e) => {
                          e.preventDefault();
                          setIsTermsModalOpen(true);
                        }}
                        className="text-brand-600 hover:text-brand-700 underline font-medium"
                      >
                        Campus Canteen Terms & Usage Policy
                      </button>
                    </span>
                  </label>
                  {termsError && (
                    <p className="mt-1 text-xs text-red-600 font-medium">{termsError}</p>
                  )}
                </div>

                {/* Submit Button */}
                <div className="pt-2">
                  <Button
                    type="submit"
                    variant="primary"
                    className="w-full"
                    isLoading={isSubmitting}
                    rightIcon={<ArrowRight className="w-4 h-4" />}
                  >
                    Create Account
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>

          {/* Navigation to Login */}
          <div className="mt-6 text-center text-xs text-slate-500">
            <span>Already have an account? </span>
            <Link
              to="/login"
              className="font-semibold text-brand-600 hover:text-brand-700 hover:underline"
            >
              Sign in
            </Link>
          </div>
        </div>
      </div>

      {/* Terms and Conditions Modal */}
      <Modal
        isOpen={isTermsModalOpen}
        onClose={() => setIsTermsModalOpen(false)}
        title="Campus Canteen Terms & Usage Policy"
        description="Guidelines for canteen managers and administrative operators."
        footer={
          <Button
            variant="primary"
            size="sm"
            onClick={() => {
              setAgreeTerms(true);
              setTermsError(undefined);
              setIsTermsModalOpen(false);
            }}
          >
            Accept & Close
          </Button>
        }
      >
        <div className="space-y-3 text-xs text-slate-600 leading-relaxed max-h-72 overflow-y-auto pr-1">
          <div className="flex items-center gap-2 text-slate-900 font-semibold">
            <FileText className="w-4 h-4 text-brand-600" />
            <span>Academic Capstone Usage Terms</span>
          </div>
          <p>
            1. <strong>Authorized Personnel:</strong> CanteenAI accounts are intended exclusively for verified cafeteria contractors, canteen management teams, and authorized campus dining supervisors at Anurag University.
          </p>
          <p>
            2. <strong>Operational Data Confidentiality:</strong> Daily sales logs, raw ingredient procurement prices, and food wastage records uploaded into this system remain strictly within internal campus management boundaries.
          </p>
          <p>
            3. <strong>Predictive Variance:</strong> Demand forecasts provided by machine learning models represent statistical estimates based on historical attendance and sales indicators. Actual serving decisions should incorporate unexpected events (e.g., unplanned campus closures).
          </p>
          <p>
            4. <strong>Security Standards:</strong> Account holders must maintain credential confidentiality. Multi-factor verification and role-based permissions will be enforced upon Phase 5 backend deployment.
          </p>
        </div>
      </Modal>
    </div>
  );
}

