# OfficeSpace - Detailed Requirements: Authentication

**Version:** 1.0
**Status:** Draft
**Last Updated:** 2026-01-13
**Module:** Authentication & User Account

---

## AUTH-001: Sign Up

**Description:** New users can create an account using email and password.

**User Flow:**
1. User navigates to sign-up page
2. User enters email address and password (with confirmation)
3. User submits form
4. System creates account and sends verification email
5. User sees "Check your email" confirmation screen

**Acceptance Criteria:**
- [ ] Sign-up page accessible at `/signup`
- [ ] Form fields: email, password, confirm password
- [ ] Email field validates format (standard email regex)
- [ ] Password requirements enforced:
  - Minimum 8 characters
  - At least 1 number
  - At least 1 special character
  - No maximum length
- [ ] Password and confirm password must match
- [ ] Inline validation errors shown below each field
- [ ] Submit button disabled until all validations pass
- [ ] On successful submission, Supabase `signUp()` called
- [ ] User redirected to email verification pending screen
- [ ] Verification email sent via Supabase
- [ ] If email already registered, show error: "An account with this email already exists"
- [ ] Page styled per brand guidelines (Pixel Caps headers, wooden button style, office background elements)

---

## AUTH-002: Email Verification

**Description:** Users must verify their email before accessing the application.

**User Flow:**
1. User receives verification email with link
2. User clicks link
3. System verifies token and activates account
4. User redirected to sign-in page with success message

**Acceptance Criteria:**
- [ ] Verification email contains branded template with OfficeSpace logo
- [ ] Email link includes Supabase verification token
- [ ] Clicking valid link marks email as verified in Supabase
- [ ] User redirected to `/login` with message: "Email verified. You can now sign in."
- [ ] Expired/invalid tokens show error page with option to resend verification
- [ ] Resend verification option available from pending screen
- [ ] Rate limit on resend: max 3 per hour
- [ ] Unverified users cannot access any authenticated routes (redirect to pending screen)

---

## AUTH-003: Sign In

**Description:** Existing users can sign in with email and password.

**User Flow:**
1. User navigates to sign-in page
2. User enters email and password
3. User submits form
4. System authenticates and creates session
5. User redirected to office dashboard

**Acceptance Criteria:**
- [ ] Sign-in page accessible at `/login`
- [ ] Form fields: email, password
- [ ] "Forgot password?" link below password field
- [ ] "Don't have an account? Sign up" link below form
- [ ] On successful auth, Supabase session created
- [ ] User redirected to `/office` (empty office dashboard)
- [ ] Invalid credentials show error: "Invalid email or password"
- [ ] Unverified email shows error: "Please verify your email first" with resend option
- [ ] Page styled per brand guidelines
- [ ] "Remember me" checkbox to extend session duration (optional for MVP)

---

## AUTH-004: Password Reset

**Description:** Users can reset their password via email.

**User Flow:**
1. User clicks "Forgot password?" on sign-in page
2. User enters email address
3. System sends reset email (regardless of whether account exists - security)
4. User clicks link in email
5. User enters new password
6. User redirected to sign-in with success message

**Acceptance Criteria:**
- [ ] Forgot password page accessible at `/forgot-password`
- [ ] Form field: email
- [ ] On submit, always show: "If an account exists, a reset link has been sent"
- [ ] Reset email contains branded template
- [ ] Reset link valid for 1 hour
- [ ] Reset page at `/reset-password` accepts token from URL
- [ ] New password form enforces same requirements as sign-up
- [ ] On successful reset, user redirected to `/login` with message: "Password updated. You can now sign in."
- [ ] Expired tokens show error with option to request new reset

---

## AUTH-005: Sign Out

**Description:** Users can sign out from any authenticated page.

**Acceptance Criteria:**
- [ ] Sign out option accessible from user menu/avatar in header
- [ ] On sign out, Supabase session destroyed
- [ ] User redirected to `/login`
- [ ] All authenticated routes return 401 after sign out
- [ ] Local storage/cookies cleared

---

## AUTH-006: Session Management

**Description:** User sessions persist appropriately and handle expiry gracefully.

**Acceptance Criteria:**
- [ ] Session persists across browser tabs
- [ ] Session persists across page refreshes
- [ ] Session expires after 7 days of inactivity (Supabase default, configurable)
- [ ] Expired session redirects to `/login` with message: "Session expired. Please sign in again."
- [ ] API calls with expired session return 401
- [ ] Frontend handles 401 by redirecting to login

---

## AUTH-007: Protected Routes

**Description:** All application routes except auth pages require authentication.

**Acceptance Criteria:**
- [ ] Public routes: `/login`, `/signup`, `/forgot-password`, `/reset-password`, `/verify-email`
- [ ] All other routes require valid session
- [ ] Unauthenticated access to protected routes redirects to `/login`
- [ ] After login, user redirected to originally requested URL (or `/office` if none)
- [ ] Supabase RLS policies enforce data isolation at database level

---

## AUTH-008: Account Settings

**Description:** Users can manage their account settings.

**User Flow:**
1. User accesses settings from user menu
2. User can update email, change password, or delete account

**Acceptance Criteria:**
- [ ] Settings page accessible at `/settings/account`
- [ ] Change email:
  - New email requires verification before switch
  - Old email remains active until new verified
- [ ] Change password:
  - Requires current password
  - New password follows same validation rules
- [ ] Delete account:
  - Requires password confirmation
  - Shows warning: "This will permanently delete your office and all data"
  - On confirm, soft-delete account (retain data for 30 days, then hard delete)
- [ ] Page styled per brand guidelines

---

## UI/Brand Requirements (Authentication Pages)

| Element | Specification |
|---------|---------------|
| **Background** | Light cream (#FFFFCC) with subtle pixel office elements |
| **Logo** | OfficeSpace logo centred above form |
| **Headers** | Pixel Caps font, Deep Blue (#000000) |
| **Body text** | Pixel Sans font, Dark Grey (#999030) |
| **Input fields** | Wooden frame style, light background |
| **Primary button** | Wooden texture with orange highlight (#FAB67A) |
| **Secondary links** | Deep Blue, underlined on hover |
| **Error messages** | Red (#D00903), Pixel Sans |
| **Success messages** | Green accent, Pixel Sans |

---

## Future Scope (Not MVP)

- Social authentication (Google, Microsoft, GitHub)
- Multi-factor authentication
- SSO for team/enterprise accounts
