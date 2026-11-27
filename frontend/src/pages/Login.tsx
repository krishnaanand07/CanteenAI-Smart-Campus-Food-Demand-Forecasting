import React, { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { Card, CardContent } from '@/components/ui/Card';
import { Modal } from '@/components/ui/Modal';
import { validateEmail, validatePassword } from '@/utils/validators';
import { useAuth } from '@/context/AuthContext';
import { warmUpBackend } from '@/services/api';
import {
  Flame,
  Eye,
  EyeOff,
  Mail,
  Lock,
  ArrowRight,
  AlertCircle,
  Info,
  CheckCircle2,
} from 'lucide-react';

export function LoginPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const { login, isAuthenticated, authNotice, clearAuthNotice } = useAuth();
  const redirectTarget = (location.state as { from?: { pathname?: string } } | null)?.from?.pathname || '/dashboard';

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);
  const [showPassword, setShowPassword] = useState(false);

  // Validation errors
  const [emailError, setEmailError] = useState<string | undefined>();
  const [passwordError, setPasswordError] = useState<string | undefined>();

  // Submission & service states
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isWakingUp, setIsWakingUp] = useState(false);
  const [serviceMessage, setServiceMessage] = useState<{
    type: 'error' | 'info';
    text: string;
  } | null>(null);

  // Forgot password modal state
  const [isForgotPasswordOpen, setIsForgotPasswordOpen] = useState(false);
  const [resetEmail, setResetEmail] = useState('');
  const [resetSubmitted, setResetSubmitted] = useState(false);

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
      navigate(redirectTarget, { replace: true });
    }
  }, [isAuthenticated, navigate, redirectTarget]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setServiceMessage(null);
    clearAuthNotice();

    // Validate fields
    const emailValidation = validateEmail(email);
    const passwordValidation = validatePassword(password);

    setEmailError(emailValidation.error);
    setPasswordError(passwordValidation.error);

    if (!emailValidation.isValid || !passwordValidation.isValid) {
      return;
    }

    setIsSubmitting(true);

    try {
      const result = await login({
        email,
        password,
        rememberMe,
      });

      if (result.success) {
        navigate(redirectTarget, { replace: true });
      } else {
        setServiceMessage({
          type: result.statusCode === 503 ? 'info' : 'error',
          text: result.message || 'Authentication failed. Please check your credentials.',
        });
      }
    } catch {
      setServiceMessage({
        type: 'error',
        text: 'An unexpected error occurred while communicating with the authentication service.',
      });
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleForgotPassword = (e: React.FormEvent) => {
    e.preventDefault();
    const val = validateEmail(resetEmail);
    if (!val.isValid) {
      return;
    }
    setResetSubmitted(true);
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
            Welcome back
          </h1>
          <p className="mt-1 text-xs text-slate-500">
            Sign in to access campus demand intelligence & forecasts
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

              {/* Session Expiration or Service Feedback Notice */}
              {(serviceMessage || authNotice) && (
                <div
                  className={`mb-5 p-3.5 rounded-lg border text-xs flex items-start gap-2.5 ${
                    serviceMessage?.type === 'info' || (!serviceMessage && authNotice)
                      ? 'bg-amber-50/80 border-amber-200/80 text-amber-900'
                      : 'bg-red-50/80 border-red-200/80 text-red-900'
                  }`}
                  role="alert"
                >
                  {serviceMessage?.type === 'info' || (!serviceMessage && authNotice) ? (
                    <Info className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                  ) : (
                    <AlertCircle className="w-4 h-4 text-red-600 shrink-0 mt-0.5" />
                  )}
                  <div>
                    <p className="font-semibold">
                      {serviceMessage?.type === 'error' ? 'Sign In Failed' : 'Authentication Notice'}
                    </p>
                    <p className="mt-0.5 leading-relaxed">{serviceMessage?.text || authNotice}</p>
                  </div>
                </div>
              )}

              <form onSubmit={handleSubmit} className="space-y-4" noValidate>
                {/* Email Address */}
                <Input
                  label="Campus Email"
                  type="email"
                  required
                  placeholder="manager@anurag.edu.in"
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
                  placeholder="••••••••••••"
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
                  autoComplete="current-password"
                />

                {/* Remember Me and Forgot Password */}
                <div className="flex items-center justify-between text-xs pt-1">
                  <label className="flex items-center gap-2 cursor-pointer select-none text-slate-600">
                    <input
                      type="checkbox"
                      checked={rememberMe}
                      onChange={(e) => setRememberMe(e.target.checked)}
                      className="w-4 h-4 rounded text-brand-600 border-slate-300 focus:ring-brand-500 focus:ring-offset-0 cursor-pointer"
                    />
                    <span>Remember me</span>
                  </label>

                  <button
                    type="button"
                    onClick={() => {
                      setResetSubmitted(false);
                      setResetEmail(email);
                      setIsForgotPasswordOpen(true);
                    }}
                    className="text-brand-600 hover:text-brand-700 font-medium focus:outline-none"
                  >
                    Forgot password?
                  </button>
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
                    Sign In
                  </Button>
                </div>
              </form>
            </CardContent>
          </Card>

          {/* Navigation to Signup */}
          <div className="mt-6 text-center text-xs text-slate-500 space-y-2">
            <div>
              <span>Don&apos;t have an account? </span>
              <Link
                to="/signup"
                className="font-semibold text-brand-600 hover:text-brand-700 hover:underline"
              >
                Create an account
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* Forgot Password Modal */}
      <Modal
        isOpen={isForgotPasswordOpen}
        onClose={() => setIsForgotPasswordOpen(false)}
        title="Reset Password"
        description="Enter your registered campus email to receive password reset instructions."
        footer={
          !resetSubmitted ? (
            <>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setIsForgotPasswordOpen(false)}
              >
                Cancel
              </Button>
              <Button
                variant="primary"
                size="sm"
                onClick={handleForgotPassword}
              >
                Send Reset Link
              </Button>
            </>
          ) : (
            <Button
              variant="primary"
              size="sm"
              onClick={() => setIsForgotPasswordOpen(false)}
            >
              Done
            </Button>
          )
        }
      >
        {!resetSubmitted ? (
          <div className="space-y-4">
            <Input
              label="Campus Email Address"
              type="email"
              required
              placeholder="admin@anurag.edu.in"
              value={resetEmail}
              onChange={(e) => setResetEmail(e.target.value)}
              leftElement={<Mail className="w-4 h-4" />}
            />
            <p className="text-[11px] text-slate-500">
              Note: Password recovery mailers will be dispatched once the production SMTP service is configured in Phase 5.
            </p>
          </div>
        ) : (
          <div className="py-2 text-center space-y-2">
            <div className="w-10 h-10 rounded-full bg-emerald-100 text-emerald-600 flex items-center justify-center mx-auto">
              <CheckCircle2 className="w-6 h-6" />
            </div>
            <h4 className="text-sm font-semibold text-slate-900">Request Registered</h4>
            <p className="text-xs text-slate-600 leading-relaxed">
              If an account is associated with <span className="font-semibold">{resetEmail}</span>, a reset link will be sent upon backend service activation.
            </p>
          </div>
        )}
      </Modal>
    </div>
  );
}

